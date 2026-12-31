"""The motifs on an NVIDIA GPU: a simulator of the circuits of `proto.lif.motifs`, written for them alone.

Brian2 stays the reference. This simulator runs the same circuits, step for step as Brian2 runs them, so that
experiments too long on the CPU (L25, L26) can run on a GPU. It covers what the motifs use and nothing else:

- one neuron, `circuit.MOTIF` with current synapses: fast (`ga`), slow with the magnesium block (`gn`) and
  inhibitory (`gi`) inputs, a drive, Gaussian membrane noise, a threshold, a reset and a refractory period;
- seven synapses: plain (`excite`, `inhibit`), depressing (`excite(..., depress=...)`), facilitating
  (`excite(..., facilitate=...)`, depressing too), plastic (`plastic`, the minimal triplet rule; `balance`, inhibitory plasticity) and bound
  (`bind`: written in one go while a third population fires, erased by another), recognised from the code their
  projections give Brian2;
- `GpuBench`, with the methods of `sim.brian.Bench` that the experiments call.

What it does as Brian2 does (`method="euler"`, the default schedule): each step of `dt`, the state update
(Euler, every variable from its value at the start of the step; the noise as sqrt(dt) times a normal; the
potential frozen while refractory), then the threshold (and the spike recorded), then the synapses (every
presynaptic pathway, then every postsynaptic one), then the reset. Synaptic traces decay exactly between the
events that update them. The synapses are drawn as `sim.brian.build_merged` draws them (`synapses.draw`, each
projection from its own generator), so that a circuit on both simulators has the same synapses; only the noise
differs.

What it does differently:
- single precision, where Brian2 computes in double;
- its own noise: Philox4x32-10 counters (seed, population, neuron, step) and Box-Muller, so that a seed gives
  the same noise whatever the launch configuration, and a neuron the same noise whatever other populations the
  circuit has (from L46; before, the neuron's place in the whole circuit);
- inputs to a neuron within a step are summed in fixed point (1e-6 mV), so that the order in which the GPU's
  threads add them changes nothing: a run is reproducible to the bit.

A step is four kernels (the neurons, the presynaptic and postsynaptic pathways, the step's number advanced on the
device); whole stretches of `FLUSH` steps are replayed from a CUDA graph of them (`GRAPHS`), which saves the
launches from Python and gives the same run to the bit.

Requires CuPy (`pip install -e .[gpu]`).
"""

import os
import re
import warnings

# CuPy looks for a CUDA toolkit under CUDA_PATH and warns when there is none; the toolkit installed with it by pip
# (cupy-cuda12x[ctk]) needs none, so the warning says nothing here
warnings.filterwarnings("ignore", message="CUDA path could not be detected")
import cupy as cp  # noqa: E402
import numpy as np  # noqa: E402

from ..circuit import BURST, SCALED, Circuit
from ..config import LIFConfig
from ..synapses import draw, ender, scaler, third, weights_of
from ..synapses import key as key_of
from . import INPUT_DRIVE, REST, _on

SCALE = 1e6  # fixed-point units per mV, for the inputs summed within a step
WARPS = 2048  # warps of the synaptic kernels: each takes spikes in turn (a grid-stride loop)
RECORD = 8_000_000  # spikes the device keeps before they are copied to the host
FLUSH = 500  # steps between two checks of the spikes recorded, and the steps of a CUDA graph
GRAPHS = True  # replay whole stretches of FLUSH steps from a CUDA graph (the same run to the bit, fewer launches)

NEVER = -(2 ** 30)  # a step no spike was at: a neuron's last spike, a bound synapse's last use, before any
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

__device__ __forceinline__ float normal(unsigned int seed, unsigned int population, unsigned int neuron,
                                       unsigned int step) {
    uint4 r = philox(make_uint4(neuron, step, 0x6d6f7469u, population), make_uint2(seed, 0x50524f54u));
    float u1 = (r.x + 1.0f) * 2.3283064365386963e-10f;  // (0, 1]
    float u2 = r.y * 2.3283064365386963e-10f;            // [0, 1)
    return sqrtf(-2.0f * logf(u1)) * cospif(2.0f * u2);
}

// one step of the neurons: the inputs of the last step's synapses, the state update, the threshold, the reset
extern "C" __global__ void neurons(
        int n, const unsigned int* step_p, const pop_t* pop, const unsigned int* pop_seed, const unsigned int* pop_key,
        const int* pop_start, const float* drive, const unsigned char* frozen, const int* copy_of,
        float* v, float* ga, float* gn, float* gi, int* last, long long* inputs, unsigned char* touched, int* spikes,
        int* counts, const int* recording, const unsigned char* watched, int* record, int* recorded, int capacity) {
    unsigned int step = *step_p;
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i == 0) counts[(step + 1) & 1] = 0;  // the next step's spikes; this buffer was read last step
    if (i >= n) return;
    unsigned int g = pop[i];  // the neuron's population in its copy: its drive and its noise's keys
    if (frozen[g]) return;    // a copy whose run has ended (`_Copy.freeze`): nothing of it is read or written again
    // the inputs of the last step's synapses, read only for the neurons a synapse reached (`touched`): most get
    // none in a step, and the kernel is bound by the device's memory, so this halves what it reads and writes
    long long in_a = 0, in_s = 0, in_h = 0;
    if (touched[i]) {
        in_a = inputs[i]; in_s = inputs[n + i]; in_h = inputs[2 * n + i];
        inputs[i] = 0; inputs[n + i] = 0; inputs[2 * n + i] = 0;
        touched[i] = 0;
    }
    float a0 = ga[i], s0 = gn[i], h0 = gi[i];
    // fused as the compiler fused `ga[i] + inputs[i] * (1 / SCALE)` before the inputs were read only when touched
    // (one rounding, not two): the same values to the bit
    float a = __fmaf_rn((float)in_a, 1.0f / SCALE_F, a0);
    float s = __fmaf_rn((float)in_s, 1.0f / SCALE_F, s0);
    float h = __fmaf_rn((float)in_h, 1.0f / SCALE_F, h0);
    bool free = (long long)step - (long long)last[i] >= REFRACTORY_STEPS;
    float x = v[i];
    if (free) {
        // the magnesium block weighs the slow input alone: without any (most neurons, most steps) its value changes
        // nothing (0 times a finite number), and its exponential is not computed
        float block = s != 0.0f ? BLOCK_TOP / (1.0f + MG / 3.57f * expf(-0.062f * x)) : 1.0f;
        x = x + DT * (REST - x + a + s * block - h + drive[g]) / TAU_M + NOISE_STEP * normal(pop_seed[g], pop_key[g], i - pop_start[g], step);
    }
    // written only when they change: a silent neuron's inputs decay to a value that a step leaves as it is
    float a1 = a - DT * a / TAU_AMPA, s1 = s - DT * s / TAU_NMDA, h1 = h - DT * h / TAU_INH;
    if (__float_as_int(a1) != __float_as_int(a0)) ga[i] = a1;
    if (__float_as_int(s1) != __float_as_int(s0)) gn[i] = s1;
    if (__float_as_int(h1) != __float_as_int(h0)) gi[i] = h1;
    if (free && x > THRESHOLD) {
        last[i] = step;
        spikes[atomicAdd(&counts[step & 1], 1)] = i;
        if (recording[copy_of[i]] && watched[i]) {
            int k = atomicAdd(recorded, 1);
            if (k < capacity) { record[2 * k] = step; record[2 * k + 1] = i; }
        }
        x = RESET;
    }
    v[i] = x;
}

__device__ __forceinline__ void add(long long* inputs, unsigned char* touched, int n, int target, int post,
                                    float value) {
    atomicAdd((unsigned long long*)&inputs[target * n + post], (unsigned long long)llrintf(value * SCALE_F));
    touched[post] = 1;  // every thread writes the same byte: no atomic needed
}

// the presynaptic pathways of every synapse of the neurons that spiked this step, a warp per spike
extern "C" __global__ void pre(
        int n, const unsigned int* step_p, const int* spikes, const int* counts, long long* inputs,
        unsigned char* touched, const int* f_start, const int* f_post, const float* f_w, const unsigned char* f_target,
        const int* d_start, const int* d_post, const float* d_w, const unsigned char* d_target,
        const float* d_use, const float* d_recovery, const float* d_decay, float* d_x, float* d_z, int* d_last,
        const int* p_start, const int* p_post, float* p_w, float* p_r1, float* p_o1, float* p_o2, int* p_last,
        const unsigned short* p_kind, const float* minus, const float* wmax, const unsigned char* p_target,
        const float* learning,
        const unsigned short* p_copy, const float* p_tau, const float* p_alpha, const float* plus_b,
        const int* last, const int* b_start, const int* b_post, float* b_w, int* b_seen, int* b_heard, int* b_set,
        const int* b_gate, const int* b_clear, const unsigned char* b_kind, const unsigned char* b_target,
        const float* b_wmax, const int* b_window, const int* b_after,
        const int* b_scaler, const float* b_scale, const unsigned char* b_veto) {
    unsigned int step = *step_p;
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps) {
        int i = spikes[k];
        for (int s = f_start[i] + lane; s < f_start[i + 1]; s += 32)
            add(inputs, touched, n, f_target[s], f_post[s], f_w[s]);
        for (int s = d_start[i] + lane; s < d_start[i + 1]; s += 32) {
            float x = 1.0f + (d_x[s] - 1.0f) * expf(-(float)(step - d_last[s]) * DT / d_recovery[s]);
            float u = d_use[s];
            if (d_decay[s] > 0.0f) {  // facilitating: the share used grows at each spike, decays back to use
                float z = d_z[s] * expf(-(float)(step - d_last[s]) * DT / d_decay[s]);
                z = z + u * (1.0f - u - z);
                d_z[s] = z;
                u = u + z;
            }
            add(inputs, touched, n, d_target[s], d_post[s], d_w[s] * u * x);
            d_x[s] = x - u * x;
            d_last[s] = step;
        }
        for (int s = p_start[i] + lane; s < p_start[i + 1]; s += 32) {
            float d = (float)(step - p_last[s]) * DT;
            float r1 = p_r1[s] * expf(-d / 16.8f), o1 = p_o1[s] * expf(-d / 33.7f), o2 = p_o2[s] * expf(-d / 114.0f);
            int q = p_kind[s];
            add(inputs, touched, n, p_target[q], p_post[s], p_w[s]);
#if BALANCE
            // inhibitory plasticity (`motifs.balance`): up with the target's recent spikes, down by alpha
            if (p_alpha[q] >= 0.0f) {
                float r = p_r1[s] * expf(-d / p_tau[q]), o = p_o1[s] * expf(-d / p_tau[q]);
                p_w[s] = fminf(fmaxf(p_w[s] + learning[p_copy[s]] * plus_b[q] * (o - p_alpha[q]), 0.0f), wmax[q]);
                p_r1[s] = r + 1.0f; p_o1[s] = o; p_last[s] = step;
                continue;
            }
#endif
            p_w[s] = fminf(fmaxf(p_w[s] - learning[p_copy[s]] * minus[q] * o1, 0.0f), wmax[q]);
            p_r1[s] = r1 + 1.0f; p_o1[s] = o1; p_o2[s] = o2; p_last[s] = step;
        }
#if BIND
        // bound synapses (`motifs.bind`): erased if its clear neuron spiked since it was written; transmitted; then
        // written whole if this neuron (its spike before this one), its target (its last spike and the one heard at
        // this neuron's spike before) and its gate neuron all spiked within the window. `last` holds this step's
        // spikes already (the neurons' kernel ran), as Brian2's lastspike does
        for (int s = b_start[i] + lane; s < b_start[i + 1]; s += 32) {
            int q = b_kind[s], now = (int)step, window = b_window[q], c = b_clear[s], heard = last[b_post[s]];
            float w = b_w[s];
            if (c >= 0 && last[c] >= b_set[s]) w = 0.0f;
            // (scaled while its scaler's neuron fires: a modulator)
            float sent = b_veto[q] ? b_wmax[q] - w : w;  // (or the reverse: it inhibits until it is written)
            if (b_scaler[s] >= 0 && now - last[b_scaler[s]] <= SCALED) sent = sent * b_scale[q];
            if (sent != 0.0f) add(inputs, touched, n, b_target[q], b_post[s], sent);
            // (or, with `after`, at this neuron's first spike after that long a silence, if the target fired before it)
            int after = b_after[q];
            if (now - heard <= window && now - last[b_gate[s]] <= window
                    && (after ? now - b_seen[s] >= after
                              : now - b_seen[s] <= window && heard > b_heard[s] && now - b_heard[s] <= window)) {
                w = b_wmax[q];
                b_set[s] = now;
            }
            b_w[s] = w; b_seen[s] = now; b_heard[s] = heard;
        }
#endif
    }
}

// the postsynaptic pathway of the plastic synapses onto the neurons that spiked this step, a warp per spike
extern "C" __global__ void post(
        const unsigned int* step_p, const int* spikes, const int* counts, const int* c_start, const int* c_synapse,
        float* p_w, float* p_r1, float* p_o1, float* p_o2, int* p_last, const unsigned short* p_kind,
        const float* plus, const float* wmax, const float* learning, const unsigned short* p_copy,
        const int* copy_of, const int* post_active, const float* p_tau, const float* p_alpha) {
    unsigned int step = *step_p;
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps) {
        int j = spikes[k];
        if (!post_active[copy_of[j]]) continue;
        for (int c = c_start[j] + lane; c < c_start[j + 1]; c += 32) {
            int s = c_synapse[c];
            float d = (float)(step - p_last[s]) * DT;
            float r1 = p_r1[s] * expf(-d / 16.8f), o1 = p_o1[s] * expf(-d / 33.7f), o2 = p_o2[s] * expf(-d / 114.0f);
            int q = p_kind[s];
#if BALANCE
            if (p_alpha[q] >= 0.0f) {
                float r = p_r1[s] * expf(-d / p_tau[q]), o = p_o1[s] * expf(-d / p_tau[q]);
                p_w[s] = fminf(fmaxf(p_w[s] + learning[p_copy[s]] * plus[q] * r, 0.0f), wmax[q]);
                p_r1[s] = r; p_o1[s] = o + 1.0f; p_last[s] = step;
                continue;
            }
#endif
            p_w[s] = fminf(fmaxf(p_w[s] + learning[p_copy[s]] * plus[q] * r1 * o2, 0.0f), wmax[q]);
            p_r1[s] = r1; p_o1[s] = o1 + 1.0f; p_o2[s] = o2 + 1.0f; p_last[s] = step;
        }
    }
}

#if REWARD
// synapses that learn from a late reward (`motifs.reward`), in three passes a step: the reward's spikes pay the traces
// of the synapses that listen to them, the presynaptic spikes transmit and count, the postsynaptic ones mark
extern "C" __global__ void pay(
        const unsigned int* step_p, const int* spikes, const int* counts, const int* g_start, const int* g_synapse,
        float* r_w, const float* r_e, const int* r_marked, const unsigned short* r_kind, const float* r_eta,
        const float* r_wmax, const float* r_trace, const float* learning, const unsigned short* r_copy,
        const float* r_green, const float* r_ripen) {
    unsigned int step = *step_p;
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps)
        for (int c = g_start[spikes[k]] + lane; c < g_start[spikes[k] + 1]; c += 32) {
            int s = g_synapse[c], q = r_kind[s];  // each synapse listens to one neuron: no two threads on one
            float e = r_e[s] * expf(-(float)(step - r_marked[s]) * DT / r_trace[q]);
            if (r_ripen[q] > 0) e -= r_green[s] * expf(-(float)(step - r_marked[s]) * DT / r_ripen[q]);  // too fresh
            r_w[s] = fminf(fmaxf(r_w[s] + learning[r_copy[s]] * r_eta[q] * e, 0.0f), r_wmax[q]);
        }
}

// what punishes (`x += y punished by p`): a spike takes off, per unit of the marks left
extern "C" __global__ void punish(
        const unsigned int* step_p, const int* spikes, const int* counts, const int* p_start, const int* p_synapse,
        float* r_w, const float* r_e, const int* r_marked, const unsigned short* r_kind, const float* r_dip,
        const float* r_wmax, const float* r_trace, const float* learning, const unsigned short* r_copy,
        const float* r_green, const float* r_ripen) {
    unsigned int step = *step_p;
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps)
        for (int c = p_start[spikes[k]] + lane; c < p_start[spikes[k] + 1]; c += 32) {
            int s = p_synapse[c], q = r_kind[s];
            float e = r_e[s] * expf(-(float)(step - r_marked[s]) * DT / r_trace[q]);
            if (r_ripen[q] > 0) e -= r_green[s] * expf(-(float)(step - r_marked[s]) * DT / r_ripen[q]);  // too fresh
            r_w[s] = fminf(fmaxf(r_w[s] - learning[r_copy[s]] * r_dip[q] * e, 0.0f), r_wmax[q]);
        }
}

// what ends the marks (`x += y unmarked by e`): a spike puts them to zero
extern "C" __global__ void unmark(
        const unsigned int* step_p, const int* spikes, const int* counts, const int* u_start, const int* u_synapse,
        float* r_e, float* r_green) {
    unsigned int step = *step_p;
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps)
        for (int c = u_start[spikes[k]] + lane; c < u_start[spikes[k] + 1]; c += 32) {
            r_e[u_synapse[c]] = 0.0f;
            r_green[u_synapse[c]] = 0.0f;
        }
}

extern "C" __global__ void paid_pre(
        int n, const unsigned int* step_p, const int* spikes, const int* counts, long long* inputs,
        unsigned char* touched, const int* r_start, const int* r_post, const float* r_w, float* r_r1, int* r_seen,
        const unsigned short* r_kind, const float* r_tau) {
    unsigned int step = *step_p;
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps)
        for (int s = r_start[spikes[k]] + lane; s < r_start[spikes[k] + 1]; s += 32) {
            add(inputs, touched, n, 0, r_post[s], r_w[s]);
            r_r1[s] = r_r1[s] * expf(-(float)(step - r_seen[s]) * DT / r_tau[r_kind[s]]) + 1.0f;
            r_seen[s] = step;
        }
}

extern "C" __global__ void mark(
        const unsigned int* step_p, const int* spikes, const int* counts, const int* c_start, const int* c_synapse,
        float* r_w, const float* r_r1, const int* r_seen, float* r_e, int* r_marked, const unsigned short* r_kind,
        const float* r_tau, const float* r_trace, const float* r_cost, const float* r_wmax, const float* learning,
        const unsigned short* r_copy, const int* copy_of, const int* post_active, float* r_green, const float* r_ripen,
        float* r_fired, const float* r_burst) {
    unsigned int step = *step_p;
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    int warps = gridDim.x * blockDim.x / 32, count = counts[step & 1];
    for (int k = warp; k < count; k += warps) {
        int j = spikes[k];
        if (!post_active[copy_of[j]]) continue;
        for (int c = c_start[j] + lane; c < c_start[j + 1]; c += 32) {
            int s = c_synapse[c], q = r_kind[s];
            float r = r_r1[s] * expf(-(float)(step - r_seen[s]) * DT / r_tau[q]);
            if (r_burst[q] > 0) {  // a spike alone, or the first few, leaves no mark
                r_fired[s] = r_fired[s] * expf(-(float)(step - r_marked[s]) * DT / BURST) + 1.0f;
                if (r_fired[s] <= r_burst[q]) r = 0.0f;
            }
            r_e[s] = r_e[s] * expf(-(float)(step - r_marked[s]) * DT / r_trace[q]) + r;
            if (r_ripen[q] > 0)
                r_green[s] = r_green[s] * expf(-(float)(step - r_marked[s]) * DT / r_ripen[q]) + r;
            r_marked[s] = step;
            r_w[s] = fminf(fmaxf(r_w[s] - learning[r_copy[s]] * r_cost[q] * r, 0.0f), r_wmax[q]);
        }
    }
}
#endif

// the step's number, kept on the device so that a CUDA graph can replay steps
extern "C" __global__ void advance(unsigned int* step_p) { *step_p += 1; }
"""


def _f(value: float) -> str:
    """A constant for the kernels' code: a single-precision literal."""
    return f"{float(value)!r}f"


def _kind(projection) -> tuple:
    """What a projection's synapses do, from what it says of them (`Projection.synapse`): ("fixed", target),
    ("depress", target, use, recovery, decay) (decay 0 for synapses that depress only, else the facilitation's),
    ("plastic", a_minus, a_plus, w_max, target, tau, alpha) (alpha -1 for the triplet rule; from 0 on, inhibitory
    plasticity of time constant tau), ("reward", eta, cost, w_max, tau, trace, dip, ripen, burst) or ("bind", target, w, window in ms, after in ms, scale, veto)."""
    s = projection.synapse
    if s is None:
        raise ValueError(f"{projection.name} is not a synapse of motifs the GPU simulator knows")
    target = TARGET[s.onto]
    if bool(projection.gate) != (s.rule in ("bind", "reward")):
        raise ValueError(f"{projection.name} has a gate and is not a synapse of `motifs.bind` or `reward`, or the reverse")
    if s.rule == "reward":
        return ("reward", float(s.a_plus), float(s.a_minus), float(s.w_max), float(s.tau), float(s.window),
                float(s.dip), float(s.ripen), float(s.burst))
    if s.rule == "bind":
        return ("bind", target, float(s.w), float(s.window), float(s.after), float(s.scale), bool(s.veto))
    if s.rule == "fixed":
        return ("fixed", target)
    if s.rule == "depress":
        return ("depress", target, float(s.use), float(s.recovery), 0.0 if s.decay is None else float(s.decay))
    if s.rule == "plastic":
        return ("plastic", float(s.a_minus), float(s.a_plus), float(s.w_max), target, 1.0, -1.0)
    if s.rule == "balance":
        return ("plastic", 0.0, float(s.a_plus), float(s.w_max), target, float(s.tau), s.alpha)
    raise ValueError(f"{projection.name} is not a synapse of motifs the GPU simulator knows")


def _by_source(pre: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """The order that sorts synapses by their source (stable), and where each source's synapses start."""
    order = np.argsort(pre, kind="stable")
    start = np.zeros(n + 1, np.int64)
    np.add.at(start, pre + 1, 1)
    return order, np.cumsum(start).astype(np.int32)


def _copy_of_circuit(circuit: Circuit, seed: int, offset: int) -> dict:
    """One copy's neurons and synapses, drawn as `sim.brian.build_merged` draws them for its seed, its neurons
    numbered from `offset` in the network."""
    equation = circuit.populations[0].equations
    slices, start, drive = {}, 0, []
    for p in circuit.populations:
        if p.equations != equation or p.per != "shared" or not p.spiking or p.on_spike:
            raise ValueError(f"{p.name} is not a population of motifs")
        if set(p.initial) - {"drive"}:
            raise ValueError(f"{p.name}: only a drive can be given at the start")
        slices[p.name] = slice(start, start + p.size)
        start += p.size
        drive.append(np.full(p.size, float(str(p.initial.get("drive", 0.0)).replace("*mV", "")), np.float32))
    groups = {"fixed": [], "depress": [], "plastic": [], "bind": [], "reward": []}
    kinds: dict[tuple, int] = {}  # the Brian2 objects build_merged would make, in its order
    for p in circuit.projections:
        if p.connect not in ("random", "even", "all", "matrix"):
            raise ValueError(f"{p.name} is not a projection of motifs")
        source, target = slices[p.source], slices[p.target]
        n_pre, n_post = source.stop - source.start, target.stop - target.start
        pre, post = draw(p, seed, n_pre, n_post)  # as build_merged: the same synapses for the same seed
        kind = _kind(p)
        key = (p.model, p.on_pre, p.on_post, p.switches)
        kinds.setdefault(key, len(kinds))
        part = (pre + source.start + offset, post + target.start + offset,
                weights_of(p, pre, post), kind, kinds[key])
        if kind[0] == "bind":  # the neuron of the gate and of the clear each synapse listens to (-1: no clear)
            gate, clear = third(p, pre, post, slices)
            scales = scaler(p, pre, post, slices)
            part += (gate + offset, np.where(clear >= 0, clear + offset, -1), np.where(scales >= 0, scales + offset, -1))
        if kind[0] == "reward":  # the neuron of the reward each synapse listens to, and of what punishes (-1: none)
            gate, clear = third(p, pre, post, slices)
            ends = ender(p, pre, post, slices)
            part += (gate + offset, np.where(clear >= 0, clear + offset, -1), np.where(ends >= 0, ends + offset, -1))
        groups[kind[0]].append(part)
    return {"n": start, "slices": slices, "sizes": {p.name: p.size for p in circuit.populations},
            "drive": np.concatenate(drive) if drive else np.zeros(0, np.float32), "groups": groups}


class _Network:
    """Copies of circuits of motifs, each with its own seed, simulated together as one network on the GPU; they
    share nothing but the clock. A copy's synapses and noise depend on its seed alone, so that a copy run with
    others gives the run it gives alone, to the bit."""

    def __init__(self, copies: list[tuple[Circuit, int]], config: LIFConfig):
        c = self.config = config
        if c.synapses != "current":
            raise ValueError("the GPU simulator has current synapses only, as the motifs use")
        if len(copies) > 65535:
            raise ValueError("at most 65 535 copies")
        self.step = 0
        built, offset = [], 0
        for circuit, seed in copies:
            built.append(_copy_of_circuit(circuit, seed, offset))
            offset += built[-1]["n"]
        n = self.n = offset
        sizes = [b["n"] for b in built]
        offsets = np.cumsum([0] + sizes)[:-1]
        self.copies = [{"slices": b["slices"], "sizes": b["sizes"], "offset": int(o), "n": b["n"]}
                       for b, o in zip(built, offsets)]
        self.copy_of = cp.asarray(np.repeat(np.arange(len(built), dtype=np.int32), sizes))
        # per population of each copy (not per neuron, which the neurons' kernel reads every step from the L2
        # cache, or past it from the device's memory: 2 bytes a neuron instead of 16): its drive, its copy's seed,
        # and its key and first neuron, by which each neuron's noise is keyed by its population and its place in
        # it, so that adding other populations leaves it as it was
        names = [name for b in built for name in b["slices"]]
        pops = len(names)
        starts = np.concatenate([[o + where.start for where in b["slices"].values()] for b, o in zip(built, offsets)])
        counts = np.concatenate([[where.stop - where.start for where in b["slices"].values()] for b in built])
        first = np.cumsum([0] + [len(b["slices"]) for b in built])
        for entry, f in zip(self.copies, first):
            entry["pops"] = {name: int(f) + j for j, name in enumerate(entry["slices"])}
        self.pop = cp.asarray(np.repeat(np.arange(pops), counts.astype(np.int64)).astype(np.uint16 if pops < 65536
                                                                                           else np.uint32))
        self.pop_start = cp.asarray(starts.astype(np.int32))
        self.pop_key = cp.asarray(np.array([key_of(name) for name in names], np.uint32))
        self.pop_seed = cp.asarray(np.repeat(np.array([s for _, s in copies], np.uint32), np.diff(first)))
        self.drive = cp.asarray(np.array([b["drive"][where.start] if where.stop > where.start else 0.0
                                          for b in built for where in b["slices"].values()], np.float32))
        plastic_kinds: list[tuple] = []
        for b in built:
            for part in b["groups"]["plastic"]:
                if part[3][1:] not in plastic_kinds:
                    plastic_kinds.append(part[3][1:])
        bind_kinds: list[tuple] = []
        for b in built:
            for part in b["groups"]["bind"]:
                if part[3][1:] not in bind_kinds:
                    bind_kinds.append(part[3][1:])
        if len(bind_kinds) > 255:
            raise ValueError("at most 255 kinds of bound synapses (target, weight, window)")
        if len(plastic_kinds) > 65535:
            raise ValueError("at most 65 535 kinds of plastic synapses (rates, bound, target, time constant)")
        self._build(built, plastic_kinds)
        self._build_bound(built, bind_kinds)
        self._build_rewarded(built)
        self.v = cp.full(n, c.rest, cp.float32)
        self.ga, self.gn, self.gi = (cp.zeros(n, cp.float32) for _ in range(3))
        self.last = cp.full(n, NEVER, cp.int32)
        self.inputs = cp.zeros(3 * n, cp.int64)
        self.touched = cp.zeros(max(n, 1), cp.uint8)  # the neurons that some synapse reached this step
        self.spikes = cp.zeros(max(n, 1), cp.int32)
        self.counts = cp.zeros(2, cp.int32)
        self.record = cp.zeros(2 * RECORD, cp.int32)
        self.recorded = cp.zeros(1, cp.int32)
        k = len(built)  # per copy, as build_merged leaves a bench: recording, learning on, its pathway on
        self.recording_on, self.learning_on = cp.ones(k, cp.int32), cp.ones(k, cp.float32)
        self.post_active = cp.ones(k, cp.int32)
        self.frozen = cp.zeros(max(pops, 1), cp.uint8)  # per population: its copy's run has ended (`_Copy.freeze`)
        self.watched = cp.ones(n, cp.uint8)  # the neurons whose spikes are recorded (`_Copy.watch`)
        # the spikes copied to the host, one stretch at a time: each stretch's steps sorted by neuron (on the
        # device), and where each neuron's start in it (n + 1 bounds); the neurons themselves are not kept
        self._steps_host: list[np.ndarray] = []
        self._bounds_host: list[np.ndarray] = []
        self._bounds = np.zeros((0, n + 1), np.int32)
        self._every = cp.arange(n + 1, dtype=cp.int32)  # every neuron, and the end
        # `bin_spikes`: every spike recorded counted per population and bin as it is copied, and kept whole only for
        # the neurons in `_keep` (a page of a whole run: L113's every spike took 36 GB, its counts a few hundred MB)
        self._bin_steps, self._keep, self._pops_n, self._counted = 0, None, int(pops), 0
        self._pending, self._pending_n = [], 0  # the spikes kept, gathered until there are enough for a stretch
        self._bins = np.zeros((0, max(int(pops), 1)), np.uint16)
        block = 1.0 + c.mg / 3.57 * np.exp(-0.062 * c.threshold)
        defines = {"SCALE_F": f"{SCALE:.1f}f", "REFRACTORY_STEPS": str(int((c.refractory + 1e-3 * c.dt) / c.dt)),
                   "MG": _f(c.mg), "BLOCK_TOP": _f(block), "DT": _f(c.dt), "BURST": _f(BURST), "SCALED": int(round(SCALED / c.dt)), "REST": _f(c.rest),
                   "TAU_M": _f(c.tau_m), "NOISE_STEP": _f(c.noise * np.sqrt(2 * c.dt / c.tau_m)),
                   "TAU_AMPA": _f(c.tau_ampa), "TAU_NMDA": _f(c.tau_nmda), "TAU_INH": _f(c.tau_inh),
                   "THRESHOLD": _f(c.threshold), "RESET": _f(c.reset),
                   "BIND": str(int(len(self.b["w"]) > 0))}  # the bound synapses' loop, compiled only with some
        defines["BALANCE"] = str(int(any(k[5] >= 0 for k in plastic_kinds)))  # and inhibitory plasticity's branch
        defines["REWARD"] = str(int(len(self.r["w"]) > 0))
        pop_t = "unsigned short" if self.pop.dtype == np.uint16 else "unsigned int"
        code = "".join(f"#define {k} ({v})\n" for k, v in defines.items()) + f"typedef {pop_t} pop_t;\n" + _CODE
        module = cp.RawModule(code=code, options=("--std=c++14",))
        self._neurons, self._pre, self._post, self._advance = (module.get_function(f)
                                                              for f in ("neurons", "pre", "post", "advance"))
        self._rewarded = [module.get_function(f) for f in ("pay", "paid_pre", "mark")] if len(self.r["w"]) else None
        self._punish = module.get_function("punish") if len(self.r["p_synapse"]) else None
        self._unmark = module.get_function("unmark") if len(self.r["u_synapse"]) else None
        self.step_d = cp.zeros(1, cp.uint32)  # the step's number, as the kernels read it
        self._graph, self._stream = None, None
        # a tap on the spikes recorded, for a run that reads some populations as it goes (`proto.lif.live`):
        # `tap(steps, neurons)` gets those of the neurons tagged (`tag`), as they come, before a flush drops them
        self.tap = None
        self.tag = None
        self._tapped = 0

    def _build(self, built: list[dict], plastic_kinds: list[tuple]) -> None:
        n = self.n
        self.host = {}  # per group, in CSR order: source, target, copy, Brian2 object (within its copy), and
        # where each neuron's synapses start: a copy's synapses are a contiguous range, its neurons being one

        def gather(name, code, dtype):
            parts = [(k, part) for k, b in enumerate(built) for part in b["groups"][name]]
            if not parts:
                z = np.zeros(0, np.int32)
                return z, z, np.zeros(0, np.float32), z, z, np.zeros((0, 1), dtype)
            pre = np.concatenate([q[0] for _, q in parts]).astype(np.int32)
            post = np.concatenate([q[1] for _, q in parts]).astype(np.int32)
            w = np.concatenate([np.full(len(q[0]), q[2], np.float32) for _, q in parts])
            obj = np.concatenate([np.full(len(q[0]), q[4], np.int32) for _, q in parts])
            copy = np.concatenate([np.full(len(q[0]), k, np.int32) for k, q in parts])
            codes = np.concatenate([np.tile(np.asarray(code(q[3]), dtype), (len(q[0]), 1)) for _, q in parts])
            return pre, post, w, obj, copy, codes

        pre, post, w, obj, copy, codes = gather("fixed", lambda k: [k[1]], np.uint8)
        order, start = _by_source(pre, n)
        self.f = dict(start=cp.asarray(start), post=cp.asarray(post[order]), w=cp.asarray(w[order]),
                      target=cp.asarray(codes.reshape(-1)[order]))
        self.host["fixed"] = (pre[order], post[order], copy[order], obj[order], start)
        pre, post, w, obj, copy, codes = gather("depress", lambda k: list(k[1:]), np.float32)
        order, start = _by_source(pre, n)
        params = codes.reshape(-1, 4)[order]
        self.d = dict(start=cp.asarray(start), post=cp.asarray(post[order]), w=cp.asarray(w[order]),
                      target=cp.asarray(params[:, 0].astype(np.uint8)), use=cp.asarray(params[:, 1].copy()),
                      recovery=cp.asarray(params[:, 2].copy()), decay=cp.asarray(params[:, 3].copy()),
                      x=cp.ones(len(pre), cp.float32), z=cp.zeros(len(pre), cp.float32),
                      last=cp.zeros(len(pre), cp.int32))
        self.host["depress"] = (pre[order], post[order], copy[order], obj[order], start)
        pre, post, w, obj, copy, codes = gather("plastic", lambda k: [plastic_kinds.index(k[1:])], np.uint16)
        order, start = _by_source(pre, n)
        incoming, c_start = _by_source(post[order], n)
        m = len(pre)
        self.p = dict(start=cp.asarray(start), post=cp.asarray(post[order]), w=cp.asarray(w[order]),
                      r1=cp.zeros(m, cp.float32), o1=cp.zeros(m, cp.float32), o2=cp.zeros(m, cp.float32),
                      last=cp.zeros(m, cp.int32), kind=cp.asarray(codes.reshape(-1)[order]),
                      copy=cp.asarray(copy[order].astype(np.uint16)), c_start=cp.asarray(c_start),
                      c_synapse=cp.asarray(incoming.astype(np.int32)),
                      minus=cp.asarray(np.array([k[0] for k in plastic_kinds] or [0], np.float32)),
                      target=cp.asarray(np.array([k[3] for k in plastic_kinds] or [0], np.uint8)),
                      plus=cp.asarray(np.array([k[1] for k in plastic_kinds] or [0], np.float32)),
                      wmax=cp.asarray(np.array([k[2] for k in plastic_kinds] or [0], np.float32)),
                      tau=cp.asarray(np.array([k[4] for k in plastic_kinds] or [1], np.float32)),
                      alpha=cp.asarray(np.array([k[5] for k in plastic_kinds] or [-1], np.float32)))
        self.host["plastic"] = (pre[order], post[order], copy[order], obj[order], start)
        # for plastic_state: per copy, one array per Brian2 object with plastic synapses, in build_merged's order
        positions = np.empty(m, np.int64)
        positions[order] = np.arange(m)  # where each synapse, in build order, sits in CSR order
        for k, entry in enumerate(self.copies):  # relative to the start of the copy's plastic synapses
            first = start[entry["offset"]]
            mine = copy == k
            entry["plastic_objects"] = [positions[mine & (obj == q)] - first for q in sorted(set(obj[mine].tolist()))]

    def _build_bound(self, built: list[dict], kinds: list[tuple]) -> None:
        """The bound synapses (`motifs.bind`), sorted by source as the others: each one's weight (0 at first), the
        steps it was last used and last written at, its target's last spike as heard then, the neurons of its gate and its clear, its kind (target, weight
        once written, window in steps)."""
        n, dt = self.n, self.config.dt
        parts = [(k, part) for k, b in enumerate(built) for part in b["groups"]["bind"]]
        empty = np.zeros(0, np.int64)
        pre = np.concatenate([q[0] for _, q in parts] or [empty]).astype(np.int32)
        post = np.concatenate([q[1] for _, q in parts] or [empty]).astype(np.int32)
        gate = np.concatenate([q[5] for _, q in parts] or [empty]).astype(np.int32)
        clear = np.concatenate([q[6] for _, q in parts] or [empty]).astype(np.int32)
        scales = np.concatenate([q[7] for _, q in parts] or [empty]).astype(np.int32)
        obj = np.concatenate([np.full(len(q[0]), q[4], np.int32) for _, q in parts] or [empty]).astype(np.int32)
        copy = np.concatenate([np.full(len(q[0]), k, np.int32) for k, q in parts] or [empty]).astype(np.int32)
        kind = np.concatenate([np.full(len(q[0]), kinds.index(q[3][1:]), np.uint8) for _, q in parts]
                              or [np.zeros(0, np.uint8)])
        order, start = _by_source(pre, n)
        m = len(pre)
        self.b = dict(start=cp.asarray(start), post=cp.asarray(post[order]), w=cp.zeros(m, cp.float32),
                      seen=cp.full(m, NEVER, cp.int32), heard=cp.full(m, NEVER, cp.int32),
                      set=cp.full(m, NEVER, cp.int32),
                      gate=cp.asarray(gate[order]), clear=cp.asarray(clear[order]), kind=cp.asarray(kind[order]),
                      target=cp.asarray(np.array([k[0] for k in kinds] or [0], np.uint8)),
                      wmax=cp.asarray(np.array([k[1] for k in kinds] or [0], np.float32)),
                      window=cp.asarray(np.array([int(round(k[2] / dt)) for k in kinds] or [0], np.int32)),
                      after=cp.asarray(np.array([int(round(k[3] / dt)) for k in kinds] or [0], np.int32)),
                      scaler=cp.asarray(scales[order]),
                      scale=cp.asarray(np.array([k[4] for k in kinds] or [1], np.float32)),
                      veto=cp.asarray(np.array([k[5] for k in kinds] or [0], np.uint8)))
        self.host["bind"] = (pre[order], post[order], copy[order], obj[order], start)

    def _build_rewarded(self, built: list[dict]) -> None:
        """The synapses that learn from a late reward (`motifs.reward`), sorted by source, and their order by target
        and by the neuron of the reward they listen to."""
        n = self.n
        parts = [(k, part) for k, b in enumerate(built) for part in b["groups"]["reward"]]
        kinds = list(dict.fromkeys(q[3][1:] for _, q in parts))
        empty = np.zeros(0, np.int64)

        def all_of(values, dtype):
            return np.concatenate([values(k, q) for k, q in parts] or [empty]).astype(dtype)

        pre, post = all_of(lambda k, q: q[0], np.int32), all_of(lambda k, q: q[1], np.int32)
        order, start = _by_source(pre, n)
        m = len(pre)
        w = all_of(lambda k, q: np.full(len(q[0]), q[2]), np.float32)[order]
        obj, copy, kind = (all_of(value, np.int32)[order] for value in (
            lambda k, q: np.full(len(q[0]), q[4]), lambda k, q: np.full(len(q[0]), k),
            lambda k, q: np.full(len(q[0]), kinds.index(q[3][1:]))))
        by_post, c_start = _by_source(post[order], n)
        by_gate, g_start = _by_source(all_of(lambda k, q: q[5], np.int32)[order], n)
        punisher = all_of(lambda k, q: q[6], np.int32)[order]
        heard = np.flatnonzero(punisher >= 0)
        by_punisher, p_start = _by_source(punisher[heard], n)
        ending = all_of(lambda k, q: q[7], np.int32)[order]
        ended = np.flatnonzero(ending >= 0)
        by_ender, u_start = _by_source(ending[ended], n)
        values = np.array(kinds or [(0, 0, 0, 1, 1, 0, 0, 0)], np.float32)
        self.r = dict(start=cp.asarray(start), post=cp.asarray(post[order]), w=cp.asarray(w),
                      r1=cp.zeros(m, cp.float32), seen=cp.zeros(m, cp.int32), e=cp.zeros(m, cp.float32),
                      green=cp.zeros(m, cp.float32), fired=cp.zeros(m, cp.float32),
                      marked=cp.zeros(m, cp.int32), kind=cp.asarray(kind.astype(np.uint16)),
                      copy=cp.asarray(copy.astype(np.uint16)), c_start=cp.asarray(c_start),
                      c_synapse=cp.asarray(by_post.astype(np.int32)), g_start=cp.asarray(g_start),
                      g_synapse=cp.asarray(by_gate.astype(np.int32)), p_start=cp.asarray(p_start),
                      p_synapse=cp.asarray(heard[by_punisher].astype(np.int32)), u_start=cp.asarray(u_start),
                      u_synapse=cp.asarray(ended[by_ender].astype(np.int32)),
                      **{name: cp.asarray(values[:, k].copy()) for k, name in enumerate(("eta", "cost", "wmax", "tau",
                                                                                       "trace", "dip", "ripen",
                                                                                       "burst"))})
        self.host["reward"] = (pre[order], post[order], copy, obj, start)

    def bound_weights(self, first: int = 0, last: int | None = None):
        """The bound synapses' weights (mV) as they stand, on the device: a synapse whose clear neuron spiked since
        it was written is 0, though its array says so only once it is used again."""
        b = self.b
        w, clear, written = b["w"][first:last], b["clear"][first:last], b["set"][first:last]
        erased = (clear >= 0) & (self.last[cp.maximum(clear, 0)] >= written)
        return cp.where(erased, cp.float32(0), w)

    @property
    def t(self) -> float:
        return self.step * self.config.dt

    def _launch(self) -> None:
        """One step's kernels (on the current stream): the neurons, the presynaptic and postsynaptic pathways, and
        the step's number advanced."""
        n, f, d, p, b = self.n, self.f, self.d, self.p, self.b
        threads = 256
        grid_n, grid_s = (n + threads - 1) // threads, WARPS * 32 // threads
        self._neurons((grid_n,), (threads,), (
            np.int32(n), self.step_d, self.pop, self.pop_seed, self.pop_key, self.pop_start, self.drive, self.frozen,
            self.copy_of, self.v, self.ga, self.gn, self.gi, self.last, self.inputs, self.touched, self.spikes, self.counts, self.recording_on, self.watched,
            self.record, self.recorded, np.int32(RECORD)))
        self._pre((grid_s,), (threads,), (
            np.int32(n), self.step_d, self.spikes, self.counts, self.inputs, self.touched,
            f["start"], f["post"], f["w"], f["target"],
            d["start"], d["post"], d["w"], d["target"], d["use"], d["recovery"], d["decay"], d["x"], d["z"],
            d["last"],
            p["start"], p["post"], p["w"], p["r1"], p["o1"], p["o2"], p["last"], p["kind"], p["minus"],
            p["wmax"], p["target"], self.learning_on, p["copy"],
            p["tau"], p["alpha"], p["plus"],
            self.last, b["start"], b["post"], b["w"], b["seen"], b["heard"], b["set"], b["gate"], b["clear"], b["kind"],
            b["target"], b["wmax"], b["window"], b["after"], b["scaler"], b["scale"], b["veto"]))
        if len(p["w"]) > 0:
            self._post((grid_s,), (threads,), (
                self.step_d, self.spikes, self.counts, p["c_start"], p["c_synapse"], p["w"], p["r1"], p["o1"],
                p["o2"], p["last"], p["kind"], p["plus"], p["wmax"], self.learning_on, p["copy"], self.copy_of,
                self.post_active, p["tau"], p["alpha"]))
        if self._rewarded:
            r, (pay, paid_pre, mark) = self.r, self._rewarded
            pay((grid_s,), (threads,), (self.step_d, self.spikes, self.counts, r["g_start"], r["g_synapse"], r["w"],
                                        r["e"], r["marked"], r["kind"], r["eta"], r["wmax"], r["trace"],
                                        self.learning_on, r["copy"], r["green"], r["ripen"]))
            if self._punish:
                self._punish((grid_s,), (threads,), (
                    self.step_d, self.spikes, self.counts, r["p_start"], r["p_synapse"], r["w"], r["e"], r["marked"],
                    r["kind"], r["dip"], r["wmax"], r["trace"], self.learning_on, r["copy"], r["green"],
                    r["ripen"]))
            if self._unmark:
                self._unmark((grid_s,), (threads,), (self.step_d, self.spikes, self.counts, r["u_start"],
                                                     r["u_synapse"], r["e"], r["green"]))
            paid_pre((grid_s,), (threads,), (np.int32(n), self.step_d, self.spikes, self.counts, self.inputs,
                                             self.touched, r["start"], r["post"], r["w"], r["r1"], r["seen"],
                                             r["kind"], r["tau"]))
            mark((grid_s,), (threads,), (self.step_d, self.spikes, self.counts, r["c_start"], r["c_synapse"], r["w"],
                                         r["r1"], r["seen"], r["e"], r["marked"], r["kind"], r["tau"], r["trace"],
                                         r["cost"], r["wmax"], self.learning_on, r["copy"], self.copy_of,
                                         self.post_active, r["green"], r["ripen"], r["fired"], r["burst"]))
        self._advance((1,), (1,), (self.step_d,))

    def run(self, duration: float, flush: bool = True) -> None:
        """`duration` ms of steps (the spikes recorded copied to the host at the end, unless not `flush`). With `GRAPHS`, each whole stretch of FLUSH steps is replayed from a CUDA graph
        of them, captured once (the kernels' arguments are the network's arrays, which change only in place); the
        rest are launched one by one. Both give the same run to the bit: the same kernels in the same order."""
        steps = int(round(duration / self.config.dt))
        self.step_d.fill(self.step)
        done = 0
        if GRAPHS and steps >= FLUSH:
            if self._graph is None:
                self._stream = cp.cuda.Stream(non_blocking=True)
                with self._stream:
                    self._stream.begin_capture()
                    for _ in range(FLUSH):
                        self._launch()
                    self._graph = self._stream.end_capture()
            cp.cuda.Device().synchronize()  # what the default stream set (inputs, learning) before the graph runs
            while steps - done >= FLUSH:
                self._graph.launch(self._stream)
                self._stream.synchronize()
                done += FLUSH
                self.step += FLUSH
                self._flush(only_if_full=True)
        for k in range(steps - done):
            self._launch()
            self.step += 1
            if (k + 1) % FLUSH == 0:
                self._flush(only_if_full=True)
        if flush:
            self._flush(only_if_full=False)

    def peek(self) -> None:
        """Pass the spikes recorded since the last peek to `tap`: those of the neurons tagged."""
        count = int(self.recorded.get()[0])
        if self.tap is not None and count > self._tapped:
            pairs = self.record[2 * self._tapped:2 * count].reshape(-1, 2)
            tags = self.tag[pairs[:, 1]]
            mine = tags >= 0
            if bool(mine.any()):
                self.tap(pairs[mine, 0].get(), tags[mine].get())
        self._tapped = count

    def _flush(self, only_if_full: bool) -> None:
        count = int(self.recorded.get()[0])
        if count > RECORD:
            raise RuntimeError("more spikes in one stretch than the GPU's record holds; lower FLUSH")
        if count == 0 and not only_if_full and self._pending_n:  # the spikes kept and gathered, as one stretch
            self.recorded.fill(0)
            recorded = cp.concatenate(self._pending)
            self._pending, self._pending_n = [], 0
            order = cp.argsort(recorded[:, 1])
            self._steps_host.append(recorded[order, 0].get())
            self._bounds_host.append(cp.searchsorted(recorded[order, 1], self._every).astype(cp.int32).get())
            return
        if count == 0 or (only_if_full and count < RECORD // 2):
            return
        if self.tap is not None:
            self.peek()
        self._tapped = 0
        recorded = self.record[:2 * count].reshape(-1, 2)
        if self._keep is not None:  # counted per population and bin, then only the neurons kept go on, gathered
            # over many copies into one stretch: a stretch costs n + 1 bounds (0.7 MB on L113) however few it holds
            self._count(recorded)
            self._pending.append(recorded[self._keep[recorded[:, 1]]].copy())
            self._pending_n += len(self._pending[-1])
            self.recorded.fill(0)
            if only_if_full and self._pending_n < RECORD // 2:
                return
            recorded = cp.concatenate(self._pending)
            self._pending, self._pending_n = [], 0
            if not len(recorded):
                return
        # sorted by neuron here, a stretch at a time: on the host, sorting a batch's every spike at once (about a
        # billion on L52b) took 105 of its 370 s, once a copy, or over 26 GB of memory, once for all
        order = cp.argsort(recorded[:, 1])
        neurons = recorded[order, 1]
        self._steps_host.append(recorded[order, 0].get())
        self._bounds_host.append(cp.searchsorted(neurons, self._every).astype(cp.int32).get())
        self.recorded.fill(0)

    def bin_spikes(self, ms: float, keep: np.ndarray) -> None:
        """From now on, count every spike recorded per population in bins of `ms` (from the run's start) as the
        spikes are copied, and keep them whole only for the neurons where `keep` is set (a bool per neuron)."""
        self._flush(only_if_full=False)
        self._bin_steps = max(1, int(round(ms / self.config.dt)))
        self._keep = cp.asarray(keep.astype(bool))

    def _count(self, recorded) -> None:
        steps, pops = recorded[:, 0].astype(cp.int64) // self._bin_steps, self.pop[recorded[:, 1]].astype(cp.int64)
        first, last = int(steps.min()), int(steps.max())
        if last >= len(self._bins):
            grown = np.zeros((max(last + 1, 2 * len(self._bins)), self._bins.shape[1]), np.uint16)
            grown[:len(self._bins)] = self._bins
            self._bins = grown
        width = last - first + 1
        counts = cp.bincount((steps - first) * self._pops_n + pops, minlength=width * self._pops_n)
        block = self._bins[first:last + 1].astype(np.int64) + counts.reshape(width, self._pops_n).get()
        self._bins[first:last + 1] = np.minimum(block, 65535).astype(np.uint16)
        self._counted += 1

    STATE = ("v", "ga", "gn", "gi", "last", "inputs", "touched", "spikes", "counts", "drive", "recording_on",
             "learning_on", "post_active", "watched")
    SYNAPSES = {"d": ("x", "z", "last"), "p": ("w", "r1", "o1", "o2", "last"), "b": ("w", "seen", "heard", "set"),
                "r": ("w", "r1", "seen", "e", "marked", "green", "fired")}

    def state(self, spikes: bool = True) -> dict[str, np.ndarray]:
        """Everything a run goes on from, as host arrays: the clock, each neuron's and synapse's variables, the
        inputs on, and (with `spikes`) the spikes recorded so far, which may be most of it (L65's first 38 s: 223
        million, 0.9 GB). `load_state` on the same network (the same circuits and seeds) goes on to the bit as the
        run would have: the noise is keyed by the step, not drawn from a generator."""
        self._flush(only_if_full=False)
        out = {"step": np.array(self.step, np.int64)}
        out |= {name: getattr(self, name).get() for name in self.STATE}
        out |= {f"{group}_{name}": getattr(self, group)[name].get() for group, names in self.SYNAPSES.items()
                for name in names}
        if not spikes:
            return out
        out["spike_steps"] = np.concatenate(self._steps_host) if self._steps_host else np.zeros(0, np.int32)
        out["spike_lengths"] = np.array([len(x) for x in self._steps_host], np.int64)
        out["spike_bounds"] = np.stack(self._bounds_host) if self._bounds_host else np.zeros((0, self.n + 1), np.int32)
        return out

    def load_state(self, state: dict) -> None:
        """The run as `state` left it (`state`); without its spikes, none recorded before it."""
        if state["v"].shape != self.v.shape:
            raise ValueError(f"a state of {state['v'].shape[0]} neurons, not {self.n}: another network")
        self.step = int(state["step"])
        for name in self.STATE:
            getattr(self, name)[...] = cp.asarray(state[name])
        for group, names in self.SYNAPSES.items():
            for name in names:
                if f"{group}_{name}" not in state and not len(getattr(self, group)[name]):
                    continue  # a state saved before this group of synapses was, of a network without any
                getattr(self, group)[name][...] = cp.asarray(state[f"{group}_{name}"])
        self.recorded.fill(0)
        self._tapped = 0
        lengths = state.get("spike_lengths", np.zeros(0, np.int64))
        self._steps_host = list(np.split(state["spike_steps"], np.cumsum(lengths)[:-1])) if len(lengths) else []
        self._bounds_host = list(state["spike_bounds"]) if len(lengths) else []
        self._bounds = np.zeros((0, self.n + 1), np.int32)

    def stretches(self) -> tuple[list[np.ndarray], np.ndarray]:
        """The spikes recorded, per stretch copied: its steps sorted by neuron, and (stretches, n + 1) the bounds
        of each neuron's in each stretch. A population's spikes are, in each stretch, one slice."""
        if len(self._bounds) != len(self._bounds_host):
            self._bounds = np.stack(self._bounds_host) if self._bounds_host else self._bounds
        return self._steps_host, self._bounds


class _Copy:
    """One copy of a network, with the methods of `sim.brian.Bench` that act on a circuit: `set`, `learning`,
    `recording`, `rate`, `spike_times`, `weights`, `plastic_state`, `load_plastic`, `set_weights` and `t`."""

    def __init__(self, net: _Network, k: int):
        self.net, self.k = net, k
        entry = net.copies[k]
        self.slices, self.sizes, self.offset, self.config = entry["slices"], entry["sizes"], entry["offset"], net.config
        self._seen = -1
        self._watched: set[str] | None = None  # None: every population recorded
        self._times: dict[str, np.ndarray] = {}
        self._found: dict[tuple, list] = {}  # where the synapses `weights` was asked for lie, per question

    @property
    def t(self) -> float:
        return self.net.t

    def _global(self, name: str) -> slice:
        where = self.slices[name]
        return slice(where.start + self.offset, where.stop + self.offset)

    def set(self, name: str, on: bool | float, strength: float = INPUT_DRIVE) -> None:
        if name.startswith(REST):
            return self.rest(name[len(REST):], bool(on))
        on, strength = _on(on, strength)
        self.net.drive[self.net.copies[self.k]["pops"][name]] = strength if on else 0.0

    def rest(self, prefix: str, on: bool) -> None:
        """Put at rest, or rouse, the populations of this copy whose names start with `prefix` (an agent of a run of
        several, while it only waits for the other): at rest its neurons are not updated, so that they cost next to
        nothing; roused, they go on from the state they were left in (a latch held is still held), as if no time had passed
        for them. It is not
        the run without the rest: what would have gone on in them meanwhile (a decay, the noise) did not, and
        what the others sent them meanwhile is dropped. Only for a stretch in which they are sent nothing that
        matters and nothing reads them. PROTO_NO_REST=1 in the environment turns it off."""
        if os.environ.get("PROTO_NO_REST"):  # every agent computed throughout: the run to compare with
            return
        entry = self.net.copies[self.k]
        mine = [name for name in entry["pops"] if name.startswith(prefix)]
        if not mine:
            raise KeyError(f"no population starts with {prefix!r}")
        self.net.frozen[cp.asarray([entry["pops"][name] for name in mine])] = int(on)
        n = self.net.n
        spans = [(target * n + where.start, target * n + where.stop)
                 for where in map(self._global, mine) for target in range(3)]
        if on:  # the inputs of their own last spikes, not read yet: kept aside, or a latch held would drop
            self.net.__dict__.setdefault("rested", {})[(self.k, prefix)] = [self.net.inputs[a:b].copy() for a, b in spans]
        else:  # what reached them while at rest was never read: dropped, not delivered late in one step
            kept = self.net.__dict__.get("rested", {}).pop((self.k, prefix), None)
            for k, (a, b) in enumerate(spans):
                self.net.inputs[a:b] = 0 if kept is None else kept[k]
            for where in map(self._global, mine):
                self.net.touched[where] = 1 if kept is not None else 0

    def learning(self, on: bool, pathway: bool = True) -> None:
        """Turn the rule of this copy's plastic synapses on or off; with `pathway`, their postsynaptic pathway
        too, as `Bench.learning` does (off, the postsynaptic traces aren't bumped)."""
        self.net.learning_on[self.k] = 1.0 if on else 0.0
        if pathway:
            self.net.post_active[self.k] = int(on)

    def recording(self, on: bool) -> None:
        self.net.recording_on[self.k] = int(on)

    def freeze(self) -> None:
        """Stop this copy for good: its neurons are no longer updated, so that a batch whose other copies run on
        (schedules that wait on the network end at different times) does not pay for it. What it recorded stays; the
        other copies run as they would have, to the bit."""
        pops = self.net.copies[self.k]["pops"].values()
        self.net.frozen[min(pops):max(pops) + 1] = 1

    def watch(self, names) -> None:
        """Record only these populations' spikes while recording is on (all of them by default): a long
        recording of a few populations, without the memory of every spike."""
        n = self.net.copies[self.k]["n"]
        self.net.watched[self.offset:self.offset + n] = 0
        for name in names:
            self.net.watched[self._global(name)] = 1
        self._watched = set(names)

    def keep_only(self, names, ms: float) -> None:
        """Keep every spike of these populations only; of the others, their count in bins of `ms` (`rate`,
        `counts`): a long run's page without the memory of every spike (`_Network.bin_spikes`; one copy only)."""
        keep = np.zeros(self.net.n, bool)
        for name in names:
            keep[self._global(name)] = True
        self.net.bin_spikes(ms, keep)
        self._kept = set(names)

    def counts(self, name: str, edges: np.ndarray) -> np.ndarray:
        """The spikes of a population in each bin of `edges` (ms): from its spikes when kept, else from the bins
        counted (edges on their grid; a bin cut by an edge is shared in proportion)."""
        if getattr(self, "_kept", None) is None or name in self._kept:
            from ..view.motifs.common import counted

            return counted(self.spike_times(name), edges)
        cum, ms = self._cum(name)
        at = np.interp(np.asarray(edges, float) / ms, np.arange(len(cum)), cum)  # spikes up to each edge
        return np.diff(at)

    def _cum(self, name: str) -> tuple[np.ndarray, float]:
        """A population's running sum of its counted spikes, and the bin (ms). The record is flushed once per time
        of the network, not per call: a page asks for hundreds of thousands of windows, and each flush waits on the
        device (31 us)."""
        cache = self.__dict__.setdefault("_cums", {})
        if cache.get("t") != self.net.t:
            self.net._flush(only_if_full=False)
            cache["t"] = self.net.t
        if cache.get("version") != self.net._counted:  # spikes counted since: the sums again
            cache.clear()
            cache["version"], cache["t"] = self.net._counted, self.net.t
        g = self.net.copies[self.k]["pops"][name]
        if g not in cache:  # each population's running sum once
            cache[g] = np.concatenate([[0], np.cumsum(self.net._bins[:, g], dtype=np.int64)])
        return cache[g], self.net._bin_steps * self.config.dt

    def spike_times(self, name: str) -> np.ndarray:
        """The times (ms) of the spikes of a population, in order."""
        if getattr(self, "_kept", None) is not None and name not in self._kept:
            raise KeyError(f"{name}: only its counts were kept (`keep_only`); read it with `counts` or `rate`")
        if self._watched is not None and name not in self._watched:
            raise KeyError(f"{name} is not watched: its spikes were not recorded (add it to the experiment's watch; "
                           "a protocol that builds this name in a way its text does not show: run with --record-all)")
        steps, bounds = self.net.stretches()
        if self._seen != len(steps):  # new spikes came in
            self._times, self._seen = {}, len(steps)
        if name not in self._times:
            where = self._global(name)
            mine = [s[a:b] for s, a, b in zip(steps, bounds[:, where.start], bounds[:, where.stop]) if b > a]
            self._times[name] = np.sort(np.concatenate(mine) if mine else np.zeros(0, np.int32)) * self.config.dt
        return self._times[name]

    def rate(self, name: str, start: float, end: float) -> float:
        """Mean rate of a population between two times (ms), in Hz."""
        if getattr(self, "_kept", None) is not None and name not in self._kept:
            cum, ms = self._cum(name)  # as `counts` over [start, end], without numpy's cost on two points

            def upto(t: float) -> float:
                x = min(max(t / ms, 0.0), len(cum) - 1.0)
                i = min(int(x), len(cum) - 2)
                return cum[i] + (x - i) * (cum[i + 1] - cum[i]) if len(cum) > 1 else float(cum[0])
            return float(upto(end) - upto(start)) / self.sizes[name] / ((end - start) / 1000.0)
        times = self.spike_times(name)
        count = np.count_nonzero((times >= start - 1e-9) & (times < end - 1e-9))
        return count / self.sizes[name] / ((end - start) / 1000.0)

    def _range(self, name: str) -> tuple[int, int]:
        """Where this copy's synapses of a group lie: its neurons are contiguous, and the synapses sorted by source."""
        start = self.net.host[name][4]
        return int(start[self.offset]), int(start[self.offset + self.net.copies[self.k]["n"]])

    def _group_arrays(self, plastic: bool):
        """Per group, in `_groups`' order: its arrays and where this copy's range starts (nothing of the host's
        lists of sources and targets is copied)."""
        for name, arrays in (("fixed", self.net.f), ("depress", self.net.d), ("plastic", self.net.p),
                             ("bind", self.net.b), ("reward", self.net.r)):
            if plastic and name not in ("plastic", "reward"):
                continue
            if name == "bind":  # read as they stand (`bound_weights`); a weight set is one written now
                arrays = _Bound(self.net)
            yield arrays, self._range(name)[0]

    def _groups(self, plastic: bool):
        """Per group: its arrays, and this copy's range, sources and targets (numbered within the copy)."""
        for name, arrays in (("fixed", self.net.f), ("depress", self.net.d), ("plastic", self.net.p),
                             ("bind", self.net.b), ("reward", self.net.r)):
            if plastic and name not in ("plastic", "reward"):
                continue
            a, b = self._range(name)
            pre, post = self.net.host[name][:2]
            if name == "bind":  # read as they stand (`bound_weights`); a weight set is one written now
                arrays = _Bound(self.net)
            yield arrays, a, b, pre[a:b] - self.offset, post[a:b] - self.offset

    def plastic_synapses(self, sources: list[str], targets: list[str]) -> np.ndarray:
        """Where the plastic synapses from some populations to others lie in `plastic_weights()`."""
        first, last = self._range("plastic")
        pre, post = self.net.host["plastic"][0][first:last] - self.offset, self.net.host["plastic"][1][first:last] - self.offset
        n = self.net.copies[self.k]["n"]
        is_source, is_target = np.zeros(n, bool), np.zeros(n, bool)
        for name in sources:
            is_source[self.slices[name]] = True
        for name in targets:
            is_target[self.slices[name]] = True
        return np.flatnonzero(is_source[pre] & is_target[post])

    def plastic_weights(self) -> np.ndarray:
        """This copy's plastic weights (mV), in the order `plastic_synapses` indexes."""
        first, last = self._range("plastic")
        return self.net.p["w"][first:last].get()

    def weights(self, sources: list[str], targets: list[str], plastic: bool = False) -> np.ndarray:
        """As `Bench.weights`: the mean weight (mV) from each source population to each target. Where those synapses
        lie is sought once per question, among the sources' own (the synapses are sorted by source: over all of the
        copy's it took a third of a second at 32,000 neurons, and a life asks hundreds of questions); a later read
        fetches from the card the span that holds them, no more."""
        key = (tuple(sources), tuple(targets), plastic)
        if key not in self._found:
            n = self.net.copies[self.k]["n"]
            target_of = np.full(n, -1)
            for k, name in enumerate(targets):
                target_of[self.slices[name]] = k
            at = sorted({name: k for k, name in enumerate(sources)}.items(), key=lambda x: self.slices[x[0]].start)
            found = []
            for name in ("plastic", "reward") if plastic else ("fixed", "depress", "plastic", "bind", "reward"):  # `_groups`' order
                post, start, (first, _) = self.net.host[name][1], self.net.host[name][4], self._range(name)
                parts = []
                for source, k in at:
                    low, high = (int(start[self.offset + i]) for i in (self.slices[source].start, self.slices[source].stop))
                    b = target_of[post[low:high] - self.offset]
                    here = np.flatnonzero(b >= 0)
                    parts.append((low - first + here, np.full(len(here), k), b[here]))
                found.append(tuple(np.concatenate(x) for x in zip(*parts)))
            self._found[key] = found
        total = np.zeros((len(sources), len(targets)))
        count = np.zeros((len(sources), len(targets)))
        for (arrays, first), (keep, a, b) in zip(self._group_arrays(plastic), self._found[key]):
            if len(keep):
                low, high = int(keep[0]), int(keep[-1]) + 1  # the synapses are sorted by source: a narrow span
                np.add.at(total, (a, b), arrays["w"][first + low:first + high].get()[keep - low])
                np.add.at(count, (a, b), 1)
        return np.divide(total, count, out=np.zeros_like(total), where=count > 0)

    def plastic_state(self) -> list[np.ndarray]:
        """As `Bench.plastic_state`: the plastic weights (mV), one array per Brian2 object build_merged would make,
        in its order."""
        if len(np.diff(self._range("reward"))) and np.diff(self._range("reward"))[0]:
            raise NotImplementedError("the weights of synapses learned from a reward are read with `weights`")
        first, last = self._range("plastic")
        w = self.net.p["w"][first:last].get()
        return [w[where].astype(np.float64) for where in self.net.copies[self.k]["plastic_objects"]]

    def load_plastic(self, state: list[np.ndarray]) -> None:
        first, last = self._range("plastic")
        w = self.net.p["w"][first:last].get()
        for where, values in zip(self.net.copies[self.k]["plastic_objects"], state, strict=True):
            w[where] = values
        self.net.p["w"][first:last] = cp.asarray(w)

    def set_weights(self, links: list[tuple[str, str, float]]) -> None:
        """As `Bench.set_weights`: every synapse from a population to another set to a weight (mV)."""
        index = {name: k for k, name in enumerate(self.slices)}
        population = np.empty(self.net.copies[self.k]["n"], np.int64)
        for name, where in self.slices.items():
            population[where] = index[name]
        lookup = {index[s] * len(index) + index[t]: w for s, t, w in links}
        codes = np.array(list(lookup))
        for arrays, first, last, pre, post in self._groups(False):
            key = population[pre] * len(index) + population[post]
            hit = np.isin(key, codes)
            if hit.any():
                w = arrays["w"][first:last].get()
                w[hit] = [lookup[k] for k in key[hit].tolist()]
                arrays["w"][first:last] = cp.asarray(w)


class _Bound:
    """The bound synapses' weights for `_Copy.weights` and `set_weights`, as `arrays["w"][a:b]`: read as they stand
    (`_Network.bound_weights`), and set as written at the present step, so that no earlier clear erases them."""

    def __init__(self, net: _Network, weights: bool = False):
        self.net, self.weights = net, weights

    def __getitem__(self, item):
        if not self.weights:  # arrays["w"]
            return _Bound(self.net, weights=True)
        return self.net.bound_weights(item.start, item.stop)

    def __setitem__(self, item, values):
        self.net.b["w"][item] = values
        self.net.b["set"][item] = self.net.step


def _play(net: _Network, copies: list[_Copy], events: list[list[tuple[float, str, bool]]], duration: float,
          every: float) -> None:
    """Run the network for `duration` (ms), each copy with its own events (ms from now): (time, input, on),
    (time, "learning", on) or (time, "recording", on), applied at the start of every `every` ms, as `Bench.play`
    applies them. A copy whose learning turns on at all keeps its postsynaptic pathway on throughout."""
    pending = sorted(((t, k, name, on) for k, mine in enumerate(events) for t, name, on in mine), key=lambda e: e[0])
    for k, mine in enumerate(events):
        if any(name == "learning" and on for _, name, on in mine):
            copies[k].learning(False)
            net.post_active[k] = 1
    done, next_event = 0.0, 0  # ms from the start, always on a tick (a multiple of `every`) or at the end
    while done < duration - 1e-9:
        while next_event < len(pending) and pending[next_event][0] <= done + 1e-6:
            _, k, name, on = pending[next_event]
            next_event += 1
            if name == "learning":
                copies[k].learning(on, pathway=False)
            elif name == "recording":
                copies[k].recording(on)
            else:
                copies[k].set(name, on)
        ahead = duration if next_event == len(pending) else np.ceil((pending[next_event][0] - 1e-6) / every) * every
        ahead = min(ahead, duration)
        # the spikes copied to the host when the device's record fills and at the end, not at each stretch between
        # two events: each copy keeps a bound per neuron (L65's batch of 4: 5.8 MB a stretch)
        net.run(ahead - done, flush=False)
        done = ahead
    net._flush(only_if_full=False)


class GpuBench(_Copy):
    """A circuit of motifs on the GPU, with the methods of `sim.brian.Bench` that the experiments call: `set`,
    `run`, `play`, `learning`, `recording`, `rate`, `spike_times`, `weights`, `plastic_state`, `load_plastic`,
    `set_weights` and `t`. The synapses are those `sim.brian.build_merged` draws for the same seed."""

    def __init__(self, circuit: Circuit, config: LIFConfig, seed: int = 0, merged: bool = True):
        if not merged:
            raise ValueError("the GPU simulator builds the circuit as one network, as Bench(merged=True) does")
        super().__init__(_Network([(circuit, seed)], config), 0)

    def run(self, duration: float) -> None:
        self.net.run(duration)

    def play(self, events: list[tuple[float, str, bool]], duration: float, every: float = 50.0) -> None:
        """As `Bench.play`: the inputs (and "learning") set on and off at times (ms from now), applied at the
        start of every `every` ms, with the postsynaptic pathway on throughout if learning turns on at all."""
        _play(self.net, [self], [events], duration, every)


class GpuBatch:
    """Many circuits of motifs, each with its seed, run together on the GPU: the seeds and conditions of an
    experiment at once. `copies[k]` has the methods of `sim.brian.Bench` that act on one circuit (`set`, `learning`,
    `recording`, `rate`, `spike_times`, `weights`, ...); `run` and `play` advance them all. A copy gives the run
    it gives alone in a `GpuBench` of the same seed, to the bit."""

    def __init__(self, circuits: list[tuple[Circuit, int]], config: LIFConfig):
        self.net = _Network(circuits, config)
        self.copies = [_Copy(self.net, k) for k in range(len(circuits))]

    @property
    def t(self) -> float:
        return self.net.t

    def run(self, duration: float) -> None:
        self.net.run(duration)

    def play(self, events: list[list[tuple[float, str, bool]]], duration: float, every: float = 50.0) -> None:
        """Each copy's events, as `GpuBench.play` takes them (and "recording"), all over the same `duration`."""
        _play(self.net, self.copies, events, duration, every)


def listen(net: _Network, copies: list[_Copy]):
    """For a run that reads some populations as it goes (`proto.lif.live.play_live`): `advance(ms)`, which moves the
    network on without copying its spikes to the host, and `times(k, name, since)`, the spikes (ms) recorded so far of a
    population of copy k (those of the ticks before `since` left out), tapped from the device's record as they come (the population tagged when first asked
    for, before the tick its wait starts recording). Flush the network once the run is over (`net._flush`)."""
    tags: dict[tuple[int, str], int] = {}
    tag = np.full(net.n, -1, np.int32)
    heard: list[list[np.ndarray]] = []

    def times(k, name, since=0.0):
        if (k, name) not in tags:
            tags[k, name] = len(heard)
            tag[copies[k]._global(name)] = tags[k, name]
            net.tag = cp.asarray(tag)
            heard.append([])
        # from the last ones back: putting a whole life together again at each tick cost more than the network did, past
        # some minutes simulated
        spikes = heard[tags[k, name]]
        first = len(spikes)
        while first and spikes[first - 1][-1] * net.config.dt >= since - 1.0:
            first -= 1
        spikes = spikes[first:]
        return np.concatenate(spikes) * net.config.dt if spikes else np.zeros(0)

    def tap(steps, which):
        for j in np.unique(which):
            heard[j].append(steps[which == j])

    net.tap, net.tag = tap, cp.asarray(tag)

    def advance(ms):
        net.run(ms, flush=False)
        net.peek()

    return advance, times
