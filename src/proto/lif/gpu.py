"""The motifs on an NVIDIA GPU: a simulator of the circuits of `proto.lif.motifs`, written for them alone.

Brian2 stays the reference. This simulator runs the same circuits, step for step as Brian2 runs them, so that
experiments too long on the CPU (L25, L26) can run on a GPU. It covers what the motifs use and nothing else:

- one neuron, `circuit.MOTIF` with current synapses: fast (`ga`), slow with the magnesium block (`gn`) and
  inhibitory (`gi`) inputs, a drive, Gaussian membrane noise, a threshold, a reset and a refractory period;
- four synapses: plain (`excite`, `inhibit`), depressing (`excite(..., depress=...)`) and plastic (`plastic`,
  the minimal triplet rule), recognised from the code their projections give Brian2;
- `GpuBench`, with the methods of `motifs.Bench` that the experiments call.

What it does as Brian2 does (`method="euler"`, the default schedule): each step of `dt`, the state update
(Euler, every variable from its value at the start of the step; the noise as sqrt(dt) times a normal; the
potential frozen while refractory), then the threshold (and the spike recorded), then the synapses (every
presynaptic pathway, then every postsynaptic one), then the reset. Synaptic traces decay exactly between the
events that update them. The synapses are drawn as `motifs.build_merged` draws them, from the same generator in
the same order, so that a circuit on both simulators has the same synapses; only the noise differs.

What it does differently:
- single precision, where Brian2 computes in double;
- its own noise: Philox4x32-10 counters (seed, neuron, step) and Box-Muller, so that a seed gives the same
  noise whatever the launch configuration;
- inputs to a neuron within a step are summed in fixed point (1e-6 mV), so that the order in which the GPU's
  threads add them changes nothing: a run is reproducible to the bit.

Requires CuPy (`pip install -e .[gpu]`).
"""

import re

import cupy as cp
import numpy as np

from .circuit import Circuit
from .config import LIFConfig
from .motifs import INPUT_DRIVE

SCALE = 1e6  # fixed-point units per mV, for the inputs summed within a step
WARPS = 2048  # warps of the synaptic kernels: each takes spikes in turn (a grid-stride loop)
RECORD = 8_000_000  # spikes the device keeps before they are copied to the host
FLUSH = 500  # steps between two checks of the spikes recorded

_NUMBER = r"([0-9.eE+-]+)"
_FIXED = re.compile(r"(g[ani])_post \+= w")
_DEPRESS_MODEL = re.compile(r"w : volt\ndx/dt = \(1 - x\) / \(" + _NUMBER + r"\*ms\) : 1 \(event-driven\)")
_DEPRESS_PRE = re.compile(r"(g[an])_post \+= w \* " + _NUMBER + r" \* x\nx -= " + _NUMBER + r" \* x")
_PLASTIC_PRE = re.compile(r"ga_post \+= w\nr1 \+= 1\nw = clip\(w - learning \* " + _NUMBER + r"\*mV \* o1, 0\*mV, "
                          + _NUMBER + r"\*mV\)")
_PLASTIC_POST = re.compile(r"w = clip\(w \+ learning \* " + _NUMBER + r"\*mV \* r1 \* o2, 0\*mV, " + _NUMBER
                           + r"\*mV\)\no1 \+= 1\no2 \+= 1")
TARGET = {"ga": 0, "gn": 1, "gi": 2}

_CODE = r"""
#define M0 0xD2511F53u
#define M1 0xCD9E8D57u
#define W0 0x9E3779B9u
#define W1 0xBB67AE85u

// Philox4x32-10 (Salmon et al. 2011): four random words from a counter and a key
__device__ __forceinline__ uint4 philox(uint4 c, uint2 k) {
    #pragma unroll
    for (int r = 0; r < 10; r++) {
        unsigned int hi0 = __umulhi(M0, c.x), lo0 = M0 * c.x, hi1 = __umulhi(M1, c.z), lo1 = M1 * c.z;
        c = make_uint4(hi1 ^ c.y ^ k.x, lo1, hi0 ^ c.w ^ k.y, lo0);
        k.x += W0; k.y += W1;
    }
    return c;
}

__device__ __forceinline__ float normal(unsigned int seed, unsigned int neuron, unsigned int step) {
    uint4 r = philox(make_uint4(neuron, step, 0x6d6f7469u, 0u), make_uint2(seed, 0x50524f54u));
    float u1 = (r.x + 1.0f) * 2.3283064365386963e-10f;  // (0, 1]
    float u2 = r.y * 2.3283064365386963e-10f;            // [0, 1)
    return sqrtf(-2.0f * logf(u1)) * cospif(2.0f * u2);
}

// one step of the neurons: the inputs of the last step's synapses, the state update, the threshold, the reset
extern "C" __global__ void neurons(
        int n, unsigned int step, unsigned int seed, float* v, float* ga, float* gn, float* gi,
        const float* drive, int* last, long long* inputs, int* spikes, int* counts,
        int recording, int* record, int* recorded, int capacity) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i == 0) counts[(step + 1) & 1] = 0;  // the next step's spikes; this buffer was read last step
    if (i >= n) return;
    float a = ga[i] + inputs[i] * (1.0f / SCALE_F);
    float s = gn[i] + inputs[n + i] * (1.0f / SCALE_F);
    float h = gi[i] + inputs[2 * n + i] * (1.0f / SCALE_F);
    inputs[i] = 0; inputs[n + i] = 0; inputs[2 * n + i] = 0;
    bool free = (long long)step - (long long)last[i] >= REFRACTORY_STEPS;
    float x = v[i];
    if (free) {
        float block = BLOCK_TOP / (1.0f + MG / 3.57f * expf(-0.062f * x));
        x = x + DT * (REST - x + a + s * block - h + drive[i]) / TAU_M + NOISE_STEP * normal(seed, i, step);
    }
    ga[i] = a - DT * a / TAU_AMPA;
    gn[i] = s - DT * s / TAU_NMDA;
    gi[i] = h - DT * h / TAU_INH;
    if (free && x > THRESHOLD) {
        last[i] = step;
        spikes[atomicAdd(&counts[step & 1], 1)] = i;
        if (recording) {
            int k = atomicAdd(recorded, 1);
            if (k < capacity) { record[2 * k] = step; record[2 * k + 1] = i; }
        }
        x = RESET;
    }
    v[i] = x;
}

__device__ __forceinline__ void add(long long* inputs, int n, int target, int post, float value) {
    atomicAdd((unsigned long long*)&inputs[target * n + post], (unsigned long long)llrintf(value * SCALE_F));
}

// the presynaptic pathways of every synapse of the neurons that spiked this step, a warp per spike
extern "C" __global__ void pre(
        int n, unsigned int step, const int* spikes, const int* counts, long long* inputs,
        const int* f_start, const int* f_post, const float* f_w, const unsigned char* f_target,
        const int* d_start, const int* d_post, const float* d_w, const unsigned char* d_target,
        const float* d_use, const float* d_recovery, float* d_x, int* d_last,
        const int* p_start, const int* p_post, float* p_w, float* p_r1, float* p_o1, float* p_o2, int* p_last,
        const unsigned char* p_kind, const float* minus, const float* wmax, float learning) {
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps) {
        int i = spikes[k];
        for (int s = f_start[i] + lane; s < f_start[i + 1]; s += 32)
            add(inputs, n, f_target[s], f_post[s], f_w[s]);
        for (int s = d_start[i] + lane; s < d_start[i + 1]; s += 32) {
            float x = 1.0f + (d_x[s] - 1.0f) * expf(-(float)(step - d_last[s]) * DT / d_recovery[s]);
            add(inputs, n, d_target[s], d_post[s], d_w[s] * d_use[s] * x);
            d_x[s] = x - d_use[s] * x;
            d_last[s] = step;
        }
        for (int s = p_start[i] + lane; s < p_start[i + 1]; s += 32) {
            float d = (float)(step - p_last[s]) * DT;
            float r1 = p_r1[s] * expf(-d / 16.8f), o1 = p_o1[s] * expf(-d / 33.7f), o2 = p_o2[s] * expf(-d / 114.0f);
            add(inputs, n, 0, p_post[s], p_w[s]);
            int q = p_kind[s];
            p_w[s] = fminf(fmaxf(p_w[s] - learning * minus[q] * o1, 0.0f), wmax[q]);
            p_r1[s] = r1 + 1.0f; p_o1[s] = o1; p_o2[s] = o2; p_last[s] = step;
        }
    }
}

// the postsynaptic pathway of the plastic synapses onto the neurons that spiked this step, a warp per spike
extern "C" __global__ void post(
        unsigned int step, const int* spikes, const int* counts, const int* c_start, const int* c_synapse,
        float* p_w, float* p_r1, float* p_o1, float* p_o2, int* p_last, const unsigned char* p_kind,
        const float* plus, const float* wmax, float learning) {
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps) {
        int j = spikes[k];
        for (int c = c_start[j] + lane; c < c_start[j + 1]; c += 32) {
            int s = c_synapse[c];
            float d = (float)(step - p_last[s]) * DT;
            float r1 = p_r1[s] * expf(-d / 16.8f), o1 = p_o1[s] * expf(-d / 33.7f), o2 = p_o2[s] * expf(-d / 114.0f);
            int q = p_kind[s];
            p_w[s] = fminf(fmaxf(p_w[s] + learning * plus[q] * r1 * o2, 0.0f), wmax[q]);
            p_r1[s] = r1; p_o1[s] = o1 + 1.0f; p_o2[s] = o2 + 1.0f; p_last[s] = step;
        }
    }
}
"""


def _f(value: float) -> str:
    """A constant for the kernels' code: a single-precision literal."""
    return f"{float(value)!r}f"


def _kind(projection) -> tuple:
    """What a projection's synapses do, from the code it gives Brian2: ("fixed", target), ("depress", target,
    use, recovery) or ("plastic", a_minus, a_plus, w_max)."""
    model, on_pre, on_post = projection.model.strip(), projection.on_pre.strip(), projection.on_post.strip()
    if model == "w : volt" and not on_post and (m := _FIXED.fullmatch(on_pre)):
        return ("fixed", TARGET[m.group(1)])
    if (m := _DEPRESS_MODEL.fullmatch(model)) and (q := _DEPRESS_PRE.fullmatch(on_pre)) and not on_post:
        if q.group(2) != q.group(3):
            raise ValueError(f"{projection.name}: two different uses")
        return ("depress", TARGET[q.group(1)], float(q.group(2)), float(m.group(1)))
    if "dr1/dt" in model and (m := _PLASTIC_PRE.fullmatch(on_pre)) and (q := _PLASTIC_POST.fullmatch(on_post)):
        if float(m.group(2)) != float(q.group(2)):
            raise ValueError(f"{projection.name}: two different maxima")
        return ("plastic", float(m.group(1)), float(q.group(1)), float(m.group(2)))
    raise ValueError(f"{projection.name} is not a synapse of motifs the GPU simulator knows")


def _by_source(pre: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """The order that sorts synapses by their source (stable), and where each source's synapses start."""
    order = np.argsort(pre, kind="stable")
    start = np.zeros(n + 1, np.int64)
    np.add.at(start, pre + 1, 1)
    return order, np.cumsum(start).astype(np.int32)


class GpuBench:
    """A circuit of motifs on the GPU, with the methods of `motifs.Bench` that the experiments call: `set`,
    `run`, `play`, `learning`, `recording`, `rate`, `spike_times`, `weights`, `plastic_state`, `load_plastic`,
    `set_weights` and `t`. The synapses are those `motifs.build_merged` draws for the same seed."""

    def __init__(self, circuit: Circuit, config: LIFConfig, seed: int = 0, merged: bool = True):
        if not merged:
            raise ValueError("the GPU simulator builds the circuit as one network, as Bench(merged=True) does")
        c = self.config = config
        if c.synapses != "current":
            raise ValueError("the GPU simulator has current synapses only, as the motifs use")
        equation = circuit.populations[0].equations
        self.slices, start = {}, 0
        drive = []
        for p in circuit.populations:
            if p.equations != equation or p.per != "shared" or not p.spiking or p.on_spike:
                raise ValueError(f"{p.name} is not a population of motifs")
            if set(p.initial) - {"drive"}:
                raise ValueError(f"{p.name}: only a drive can be given at the start")
            self.slices[p.name] = slice(start, start + p.size)
            start += p.size
            value = p.initial.get("drive", 0.0)
            drive.append(np.full(p.size, float(str(value).replace("*mV", "")), np.float32))
        n = self.n = start
        self.sizes = {p.name: p.size for p in circuit.populations}
        self.seed, self.step = seed, 0
        rng = np.random.default_rng((seed, 1))  # as build_merged: the same synapses for the same seed
        groups = {"fixed": [], "depress": [], "plastic": []}
        kinds: dict[tuple, int] = {}  # the Brian2 objects build_merged would make, in its order
        plastic_kinds: list[tuple] = []
        for p in circuit.projections:
            if p.connect not in ("random", "all"):
                raise ValueError(f"{p.name} is not a projection of motifs")
            source, target = self.slices[p.source], self.slices[p.target]
            n_pre, n_post = source.stop - source.start, target.stop - target.start
            keep = rng.random((n_pre, n_post)) < p.p if p.connect == "random" else np.ones((n_pre, n_post), bool)
            pre, post = np.nonzero(keep)
            kind = _kind(p)
            key = (p.model, p.on_pre, p.on_post, p.switches)
            kinds.setdefault(key, len(kinds))
            if kind[0] == "plastic" and kind[1:] not in plastic_kinds:
                plastic_kinds.append(kind[1:])
            groups[kind[0]].append((pre + source.start, post + target.start,
                                    p.weight if p.weight is not None else 0.0, kind, kinds[key]))
        self.plastic_params = plastic_kinds
        self._build(groups, plastic_kinds)
        self.v = cp.full(n, c.rest, cp.float32)
        self.ga, self.gn, self.gi = (cp.zeros(n, cp.float32) for _ in range(3))
        self.drive = cp.asarray(np.concatenate(drive)) if drive else cp.zeros(0, cp.float32)
        self.last = cp.full(n, -(2 ** 30), cp.int32)
        self.inputs = cp.zeros(3 * n, cp.int64)
        self.spikes = cp.zeros(max(n, 1), cp.int32)
        self.counts = cp.zeros(2, cp.int32)
        self.record = cp.zeros(2 * RECORD, cp.int32)
        self.recorded = cp.zeros(1, cp.int32)
        self.is_recording, self.learning_on, self.post_active = True, 1.0, True  # as build_merged: learning on
        self._recorded_host: list[np.ndarray] = []
        self._times: dict[str, np.ndarray] | None = None
        block = 1.0 + c.mg / 3.57 * np.exp(-0.062 * c.threshold)
        defines = {"SCALE_F": f"{SCALE:.1f}f", "REFRACTORY_STEPS": str(int((c.refractory + 1e-3 * c.dt) / c.dt)),
                   "MG": _f(c.mg), "BLOCK_TOP": _f(block), "DT": _f(c.dt), "REST": _f(c.rest),
                   "TAU_M": _f(c.tau_m), "NOISE_STEP": _f(c.noise * np.sqrt(2 * c.dt / c.tau_m)),
                   "TAU_AMPA": _f(c.tau_ampa), "TAU_NMDA": _f(c.tau_nmda), "TAU_INH": _f(c.tau_inh),
                   "THRESHOLD": _f(c.threshold), "RESET": _f(c.reset)}
        code = "".join(f"#define {k} ({v})\n" for k, v in defines.items()) + _CODE
        module = cp.RawModule(code=code, options=("--std=c++14",))
        self._neurons, self._pre, self._post = (module.get_function(f) for f in ("neurons", "pre", "post"))

    def _build(self, groups: dict, plastic_kinds: list[tuple]) -> None:
        n = self.n
        empty_i, empty_f = np.zeros(0, np.int32), np.zeros(0, np.float32)
        self.host = {}  # per group: source, target, the Brian2 object (kind) of each synapse, in CSR order

        def gather(name, code, dtype):
            """Source, target, weight, Brian2 object and `code(kind)` of each synapse of a group, in build order."""
            parts = groups[name]
            if not parts:
                return empty_i, empty_i, empty_f, np.zeros(0, np.int32), np.zeros((0, 1), dtype)
            pre = np.concatenate([q[0] for q in parts]).astype(np.int32)
            post = np.concatenate([q[1] for q in parts]).astype(np.int32)
            w = np.concatenate([np.full(len(q[0]), q[2], np.float32) for q in parts])
            obj = np.concatenate([np.full(len(q[0]), q[4], np.int32) for q in parts])
            codes = np.concatenate([np.tile(np.asarray(code(q[3]), dtype), (len(q[0]), 1)) for q in parts])
            return pre, post, w, obj, codes

        # plain: the target variable of each synapse
        pre, post, w, obj, codes = gather("fixed", lambda k: [k[1]], np.uint8)
        order, start = _by_source(pre, n)
        self.f = dict(start=cp.asarray(start), post=cp.asarray(post[order]), w=cp.asarray(w[order]),
                      target=cp.asarray(codes.reshape(-1)[order] if len(codes) else codes.reshape(-1)))
        self.host["fixed"] = (pre[order], post[order], obj[order])
        # depressing: target, use, recovery, and the resource x of each synapse (1 to start, as build_merged)
        pre, post, w, obj, codes = gather("depress", lambda k: list(k[1:]), np.float32)
        order, start = _by_source(pre, n)
        params = codes.reshape(-1, 3)[order]
        self.d = dict(start=cp.asarray(start), post=cp.asarray(post[order]), w=cp.asarray(w[order]),
                      target=cp.asarray(params[:, 0].astype(np.uint8)), use=cp.asarray(params[:, 1].copy()),
                      recovery=cp.asarray(params[:, 2].copy()), x=cp.ones(len(pre), cp.float32),
                      last=cp.zeros(len(pre), cp.int32))
        self.host["depress"] = (pre[order], post[order], obj[order])
        # plastic: the rule's traces, its parameters by kind, and each target's synapses (for the post pathway)
        pre, post, w, obj, codes = gather("plastic", lambda k: [plastic_kinds.index(k[1:])], np.uint8)
        order, start = _by_source(pre, n)
        kind = codes.reshape(-1)[order]
        incoming, c_start = _by_source(post[order], n)
        m = len(pre)
        self.p = dict(start=cp.asarray(start), post=cp.asarray(post[order]), w=cp.asarray(w[order]),
                      r1=cp.zeros(m, cp.float32), o1=cp.zeros(m, cp.float32), o2=cp.zeros(m, cp.float32),
                      last=cp.zeros(m, cp.int32), kind=cp.asarray(kind), c_start=cp.asarray(c_start),
                      c_synapse=cp.asarray(incoming.astype(np.int32)),
                      minus=cp.asarray(np.array([k[0] for k in plastic_kinds] or [0], np.float32)),
                      plus=cp.asarray(np.array([k[1] for k in plastic_kinds] or [0], np.float32)),
                      wmax=cp.asarray(np.array([k[2] for k in plastic_kinds] or [0], np.float32)))
        self.host["plastic"] = (pre[order], post[order], obj[order])
        # plastic_state's arrays: one per Brian2 object with plastic synapses, each in build_merged's order
        positions = np.empty(m, np.int64)
        positions[order] = np.arange(m)  # where each synapse, in build order, sits in CSR order
        build_obj = obj
        self._plastic_objects = [positions[build_obj == k] for k in sorted(set(build_obj.tolist()))]

    # --- the methods of motifs.Bench ---

    @property
    def t(self) -> float:
        return self.step * self.config.dt

    def set(self, name: str, on: bool, strength: float = INPUT_DRIVE) -> None:
        self.drive[self.slices[name]] = strength if on else 0.0

    def learning(self, on: bool, pathway: bool = True) -> None:
        """Turn the rule of every plastic synapse on or off; with `pathway`, the postsynaptic pathway too, as
        `Bench.learning` does (off, the postsynaptic traces aren't bumped)."""
        self.learning_on = 1.0 if on else 0.0
        if pathway:
            self.post_active = on

    def recording(self, on: bool) -> None:
        self.is_recording = on

    def run(self, duration: float) -> None:
        steps = int(round(duration / self.config.dt))
        n, f, d, p = self.n, self.f, self.d, self.p
        grid_n, threads = (n + 255) // 256, 256
        grid_s = WARPS * 32 // threads
        plastic = len(p["w"]) > 0
        for k in range(steps):
            step = np.uint32(self.step)
            self._neurons((grid_n,), (threads,), (
                np.int32(n), step, np.uint32(self.seed), self.v, self.ga, self.gn, self.gi, self.drive, self.last,
                self.inputs, self.spikes, self.counts, np.int32(self.is_recording), self.record, self.recorded,
                np.int32(RECORD)))
            self._pre((grid_s,), (threads,), (
                np.int32(n), step, self.spikes, self.counts, self.inputs,
                f["start"], f["post"], f["w"], f["target"],
                d["start"], d["post"], d["w"], d["target"], d["use"], d["recovery"], d["x"], d["last"],
                p["start"], p["post"], p["w"], p["r1"], p["o1"], p["o2"], p["last"], p["kind"], p["minus"],
                p["wmax"], np.float32(self.learning_on)))
            if plastic and self.post_active:
                self._post((grid_s,), (threads,), (
                    step, self.spikes, self.counts, p["c_start"], p["c_synapse"], p["w"], p["r1"], p["o1"], p["o2"],
                    p["last"], p["kind"], p["plus"], p["wmax"], np.float32(self.learning_on)))
            self.step += 1
            if (k + 1) % FLUSH == 0:
                self._flush(only_if_full=True)
        self._flush(only_if_full=False)

    def _flush(self, only_if_full: bool) -> None:
        count = int(self.recorded.get()[0])
        if count > RECORD:
            raise RuntimeError("more spikes in one stretch than the GPU's record holds; lower FLUSH")
        if count == 0 or (only_if_full and count < RECORD // 2):
            return
        self._recorded_host.append(self.record[:2 * count].get().reshape(-1, 2))
        self.recorded.fill(0)
        self._times = None

    def play(self, events: list[tuple[float, str, bool]], duration: float, every: float = 50.0) -> None:
        """As `Bench.play`: the inputs (and "learning") set on and off at times (ms from now), applied at the
        start of every `every` ms, with the postsynaptic pathway on throughout if learning turns on at all."""
        pending = sorted(events, key=lambda e: e[0])
        if any(name == "learning" and on for _, name, on in events):
            self.learning(False)
            self.post_active = True
        done = 0.0  # ms from the start, always on a tick (a multiple of `every`) or at the end
        while done < duration - 1e-9:
            while pending and pending[0][0] <= done + 1e-6:
                _, name, on = pending.pop(0)
                self.learning(on, pathway=False) if name == "learning" else self.set(name, on)
            # the next tick at which an event is applied, or the end
            ahead = np.ceil((pending[0][0] - 1e-6) / every) * every if pending else duration
            ahead = min(ahead, duration)
            self.run(ahead - done)
            done = ahead

    def _all_spikes(self) -> np.ndarray:
        if not self._recorded_host:
            return np.zeros((0, 2), np.int32)
        if len(self._recorded_host) > 1:
            self._recorded_host = [np.concatenate(self._recorded_host)]
        return self._recorded_host[0]

    def spike_times(self, name: str) -> np.ndarray:
        """The times (ms) of the spikes of a population, in order."""
        where, spikes = self.slices[name], self._all_spikes()
        mine = spikes[(spikes[:, 1] >= where.start) & (spikes[:, 1] < where.stop), 0]
        return np.sort(mine) * self.config.dt

    def rate(self, name: str, start: float, end: float) -> float:
        times = self.spike_times(name)
        count = np.count_nonzero((times >= start - 1e-9) & (times < end - 1e-9))
        return count / self.sizes[name] / ((end - start) / 1000.0)

    def _groups(self, plastic: bool):
        for name, arrays in (("fixed", self.f), ("depress", self.d), ("plastic", self.p)):
            if plastic and name != "plastic":
                continue
            pre, post, _ = self.host[name]
            yield arrays, pre, post

    def weights(self, sources: list[str], targets: list[str], plastic: bool = False) -> np.ndarray:
        """As `Bench.weights`: the mean weight (mV) from each source population to each target."""
        source_of = np.full(self.n, -1)
        for k, name in enumerate(sources):
            source_of[self.slices[name]] = k
        target_of = np.full(self.n, -1)
        for k, name in enumerate(targets):
            target_of[self.slices[name]] = k
        total = np.zeros((len(sources), len(targets)))
        count = np.zeros((len(sources), len(targets)))
        for arrays, pre, post in self._groups(plastic):
            a, b = source_of[pre], target_of[post]
            keep = (a >= 0) & (b >= 0)
            if keep.any():
                np.add.at(total, (a[keep], b[keep]), arrays["w"].get()[keep])
                np.add.at(count, (a[keep], b[keep]), 1)
        return np.divide(total, count, out=np.zeros_like(total), where=count > 0)

    def plastic_state(self) -> list[np.ndarray]:
        """As `Bench.plastic_state`: the plastic weights (mV), one array per Brian2 object build_merged would make,
        in its order."""
        w = self.p["w"].get()
        return [w[where].astype(np.float64) for where in self._plastic_objects]

    def load_plastic(self, state: list[np.ndarray]) -> None:
        w = self.p["w"].get()
        for where, values in zip(self._plastic_objects, state, strict=True):
            w[where] = values
        self.p["w"] = cp.asarray(w)

    def set_weights(self, links: list[tuple[str, str, float]]) -> None:
        """As `Bench.set_weights`: every synapse from a population to another set to a weight (mV)."""
        index = {name: k for k, name in enumerate(self.slices)}
        population = np.empty(self.n, np.int64)
        for name, where in self.slices.items():
            population[where] = index[name]
        lookup = {index[s] * len(index) + index[t]: w for s, t, w in links}
        codes = np.array(list(lookup))
        for arrays, pre, post in self._groups(False):
            key = population[pre] * len(index) + population[post]
            hit = np.isin(key, codes)
            if hit.any():
                w = arrays["w"].get()
                w[hit] = [lookup[k] for k in key[hit].tolist()]
                arrays["w"] = cp.asarray(w)
