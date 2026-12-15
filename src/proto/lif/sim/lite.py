"""A circuit run as logic: one boolean per population, no neurons (`run --lite`).

The same circuit as the LIF run (`compile_net`, lesions and agents included) and the same protocol (events, waits,
reads, measures), with each population on or off. A population's kind, set by the motif that made it (`Net.kinds`),
gives its rule; the projections give, for each population, what excites it and what inhibits it, by their weight
times their synapses (w p N, in mV):

| Kind | On at the next step |
|---|---|
| input | set by the protocol (or excited from inside, an input driven from inside) |
| gate's hold | nothing inhibits it (it is driven from the start) |
| latch | set (excitation from outside over its inhibition above `THETA`), or held through its own loop, while no inhibition from outside (a clear, an `until`; not its own inhibition, not the tonic floor) |
| register item, selector output | the strongest of its competition's group whose excitation is above `THETA`; else held through its own loop; cleared by inhibition from outside |
| clock phase | started by excitation from outside; on for its duration (from its hold), then the next phase on; stopped by inhibition from outside |
| `atleast n` | n of its inputs on, or one input above the floor (the `n` of the file, not the floor tuned for LIF rates) |
| any other (OR, NOT, NOR, gate, bus, decode) | excitation above `THETA`, no inhibition but the tonic floor, and the floor reached (a decode: its vetoes weighed `KAPPA` times; a NOT: shut by any input, by the tonic input too when it inhibits more than it drives; a gate's output drives its targets at its source's rate) |

Synapses written by a third signal (`<~`, `motifs.bind`) are one boolean per projection: written while its source,
its target and its gate all fire at 50 Hz or more (an input at its default drive, 47 Hz, writes nothing), put back to
0 while a population of its clear fires, read (excitation at w p N) while written and its source fires.

A step is `DT` ms, one layer of the circuit. The protocol's events are applied on its grid of `every` ms (50) as on
Brian2 and the GPU. When no population changes, the run jumps to the next event or the next phase's end: a long
stretch where nothing moves costs one step.

What it does not model: rates (a gate that leaks a fast source, a latch that grows from noise, a NOT a weak input
does not silence), noise, the decay of slow synapses (`slow()`), the depression that times a phase (its duration is
read from its hold, `RING_MS`), weights by a matrix (L82's eye: the populations it drives stay silent). So a circuit
whose logic is right succeeds here on every seed, and what fails here fails by its logic: a lesion, a wrong
connection, a protocol that waits for what never comes. Never a result to report: `docs/tools.md`.
"""

from __future__ import annotations

import re
from collections import defaultdict

import numpy as np

from ..motifs import INPUT_DRIVE, INPUT_RATES


def _compiled():
    """`_lite_step.rules`, built by Cython with the compiler Brian2 uses (MSVC), once; None when it cannot be built
    (the same rules in NumPy then, about three times slower; `LITE_NUMPY=1` asks for them)."""
    import os

    if os.environ.get("LITE_NUMPY"):
        return None
    try:
        import pyximport

        pyximport.install(setup_args={"include_dirs": np.get_include()}, language_level=3, inplace=False)
        from . import _lite_step

        return _lite_step
    except Exception as e:  # no compiler: NumPy
        import warnings

        warnings.warn(f"--lite: the compiled rules could not be built ({e}), NumPy's are used")
        return None


_RULES = []  # [the compiled rules or None], made at the first step

DT = 5.0  # ms a step: about the time a layer of LIF populations takes to answer
THETA = 10.0  # mV: the excitation (w p N) that fires a population (an OR's input: 10 x 0.5 x 20 = 100; a relay into an input driven from inside, 2 x 0.5 x 20 = 20)
KAPPA = 1.0  # inhibition against excitation (a weight means mV at threshold: `LIFConfig`, conductance)
GN = 10.0  # a slow (NMDA) synapse sums over its long time constant: once charged, w p N counts ten times
CHARGE = 245.0  # mV ms: what a projection of slow synapses (w p N) gathers, its source firing, before it fires its
# target (a timer of `STALL`, 0.07 x 0.5 x 20, gives up after about 350 ms, as in L65: lib/tour_walk/circuit.params)
TAU_SLOW = 100.0  # ms: the slow synapses' decay (`LIFConfig.tau_nmda`), once their source stops
SETTLE = 2  # steps a latch's set must hold to set it (10 ms)
SETTLE_CHOICE = 4  # steps an item or a selector's input must hold to win (20 ms)
RATE_ON = 200.0  # Hz of a population on: a spike a step, one neuron (`sizes` are 1)
WRITE_HZ = 50.0  # the rate the three ends of a bound synapse need to write it (`motifs.bind`, 20 ms window)
RING_MS = ((4.0, 100.0), (16.0, 200.0))  # a phase's hold (mV) and how long it lasts (docs/netlang.md, ring)
SCALE = 1000  # the sums are kept in integers of a thousandth of a mV: exact, whatever the order of the changes

_REF_RATE = float(np.interp(INPUT_DRIVE, *zip(*INPUT_RATES)))  # an input at the bench's drive (47.5 Hz)
_AUX = ("latch's inhibition", "competition", "clock phase's inhibition")


def _rate(drive: float) -> float:
    mv, hz = zip(*INPUT_RATES)
    return float(np.interp(drive, mv, hz))


def _ring_ms(hold: float) -> float:
    (h0, m0), (h1, m1) = RING_MS
    return max(DT, m0 + (hold - h0) * (m1 - m0) / (h1 - h0))


class LiteNet:
    """A circuit as the rules of `proto.lif.sim.lite`: built once per condition, run by `LiteCopy`."""

    def __init__(self, circuit, kinds: dict[str, str], atleast: dict[str, int], agents: list[str] = (),
                 decoded: set[str] = frozenset()):
        names = [p.name for p in circuit.populations]
        self.names, self.n = names, len(names)
        self.ix = {name: i for i, name in enumerate(names)}
        ix = self.ix
        kind = np.array([kinds.get(name, "population") for name in names], dtype=object)
        self.kind = kind
        prefix = re.compile(rf"^({'|'.join(map(re.escape, agents))})_") if agents else None

        def stem(name):  # the name in its agent (`a_tonic` is `tonic`)
            return prefix.sub("", name) if prefix else name

        tonic = np.array([stem(name) == "tonic" for name in names])
        self.is_input = np.array([k.startswith("input") for k in kind])
        driven = np.array([k == "input, driven from inside" for k in kind])
        held = np.array([bool(p.initial.get("drive")) for p in circuit.populations])
        self.unsupported: dict[str, int] = defaultdict(int)

        # groups of a competition: register items and selector outputs inhibited by the same population
        inhibitors = defaultdict(set)
        for q in circuit.projections:
            if "gi_post" in q.on_pre:
                inhibitors[q.target].add(q.source)
        group_of = {}
        for name in names:
            if kind[ix[name]] in ("register item", "selector output"):
                comps = sorted(s for s in inhibitors[name] if kind[ix[s]] == "competition")
                group_of[name] = comps[0] if comps else name

        # rings: each phase, the next (its forward projection), its duration (its hold)
        phase = np.array([k == "clock phase" for k in kind])
        nxt, ms = {}, {}
        for q in circuit.projections:
            if q.name == f"{q.source}_forward" and phase[ix[q.source]]:
                nxt[q.source] = q.target
            if q.name.endswith("_hold") and q.source.endswith("_inh") and phase[ix[q.target]]:
                ms[q.source[:-len("_inh")]] = _ring_ms(q.weight)
        self.phases = np.flatnonzero(phase)
        self.next = np.array([ix.get(nxt.get(names[i], ""), -1) for i in self.phases], int)
        self.ms = np.array([ms.get(names[i], DT) for i in self.phases])
        ring_parts = {names[i] for i in self.phases} | {f"{names[i]}_inh" for i in self.phases}

        # the sums: (source, target, value) for each, kept sorted by source
        channels = {c: ([], [], []) for c in ("ex", "self", "ia", "io", "ir", "lane", "alone")}
        slow_edges = []  # (source, target, w p N): each projection a timer of its own
        bound = []  # (source, target, value, channel, gate, clears)
        floors = {t: 0.0 for t in atleast}
        for q in circuit.projections:
            if "gi_post" in q.on_pre and q.target in floors and tonic[ix[q.source]]:
                floors[q.target] += (q.weight or 0) * q.p * circuit_size(circuit, q.source)
        sizes = {p.name: p.size for p in circuit.populations}
        for q in circuit.projections:
            s, t = ix[q.source], ix[q.target]
            if q.connect == "matrix":
                self.unsupported["weights by a matrix"] += 1
                continue
            first = q.on_pre.strip().splitlines()[0]
            value = (q.weight or 0.0) * q.p * sizes[q.source]
            if q.gate or first.startswith("w = w * int(cleared"):  # `<~`
                w = _bound_weight(q)
                value = w * q.p * sizes[q.source] * (GN if "gn_post" in q.on_pre else 1.0)
                gates = [ix[g] for g in re.split(r"[,|\s]+", q.gate) if g]
                clears = [ix[c] for c in re.split(r"[,|\s]+", q.clear) if c]
                bound.append((s, t, value, gates, clears))
                continue
            if "gi_post" in q.on_pre:
                k = 1.0 if tonic[s] else KAPPA
                channels["ia"][0].append(s), channels["ia"][1].append(t), channels["ia"][2].append(value * k)
                if names[t] in ring_parts and names[s] in ring_parts:
                    continue  # a ring's own inhibition: its timing is the phase's rule
                own = q.source in (f"{q.target}_inh", group_of.get(q.target))
                if not own:
                    channels["io"][0].append(s), channels["io"][1].append(t), channels["io"][2].append(value * k)
                    if not tonic[s]:
                        channels["ir"][0].append(s), channels["ir"][1].append(t), channels["ir"][2].append(value)
                continue
            slow = "gn_post" in q.on_pre
            if slow:
                value *= GN
            if q.source == q.target:
                channels["self"][0].append(s), channels["self"][1].append(t), channels["self"][2].append(value)
                continue
            if names[t] in ring_parts and names[s] in ring_parts:
                continue  # a ring's own excitation (forward, onto its inhibition): the phase's rule
            if slow:  # gathered over time (`LiteCopy._charge`): a timer when weak
                slow_edges.append((s, t, value / GN))
            else:
                channels["ex"][0].append(s), channels["ex"][1].append(t), channels["ex"][2].append(value)
            if q.target in atleast:
                c = "alone" if value >= floors[q.target] else "lane"
                channels[c][0].append(s), channels[c][1].append(t), channels[c][2].append(1.0)
        # a phase's inhibition fires with its phase
        for i in self.phases:
            inh = ix.get(f"{names[i]}_inh")
            if inh is not None:
                channels["ex"][0].append(i), channels["ex"][1].append(inh), channels["ex"][2].append(1.0)
        self.channels = {}
        for c, (src, tgt, val) in channels.items():
            src, tgt = np.array(src, int), np.array(tgt, int)
            val = np.round(np.array(val, float) * SCALE).astype(np.int64)
            order = np.argsort(src, kind="stable")
            src, tgt, val = src[order], tgt[order], val[order]
            start = np.searchsorted(src, np.arange(self.n + 1))
            self.channels[c] = (start, tgt, val)

        self.slow_src = np.array([e[0] for e in slow_edges], int)
        self.slow_tgt = np.array([e[1] for e in slow_edges], int)
        self.slow_val = np.array([e[2] for e in slow_edges], float)
        self.bound_src = np.array([b[0] for b in bound], int)
        self.bound_tgt = np.array([b[1] for b in bound], int)
        self.bound_val = np.round(np.array([b[2] for b in bound], float) * SCALE).astype(np.int64)
        # each bound projection's gates and clears as pairs (projection, population), for `np.bincount`
        self.gate_of = np.array([k for k, b in enumerate(bound) for _ in b[3]], int)
        self.gate_pop = np.array([g for b in bound for g in b[3]], int)
        self.clear_of = np.array([k for k, b in enumerate(bound) for _ in b[4]], int)
        self.clear_pop = np.array([c for b in bound for c in b[4]], int)

        self.loop = np.zeros(self.n, bool)
        self.loop[self.channels["self"][1]] = True  # a population with its own loop (a lesion may cut it)
        self.held = held
        rule = np.full(self.n, "pop", dtype=object)
        rule[kind == "gate's hold"] = "hold"
        rule[np.isin(kind, _AUX)] = "aux"
        rule[kind == "latch"] = "latch"
        rule[np.isin(kind, ["register item", "selector output"])] = "group"
        rule[phase] = "phase"
        rule[self.is_input & ~driven] = "input"
        self.atleast = np.zeros(self.n, int)
        for name, n in atleast.items():
            if name in ix:
                self.atleast[ix[name]] = n
                rule[ix[name]] = "atleast"
        self.masks = {r: rule == r for r in ("pop", "hold", "aux", "latch", "group", "phase", "atleast", "input")}
        self.driven = driven
        self.selector = kind == "selector output"
        self.gate = kind == "gate"
        # a gate's output relays its source at the source's rate: an input at 100 Hz through a gate (L83's call,
        # `choose` onto `kind_id`) drives as that input does, past a floor that the same weight at 47 Hz would not
        self.gate_src = np.full(self.n, -1)
        best = np.zeros(self.n)
        for q in circuit.projections:
            t = ix[q.target]
            if self.gate[t] and "gi_post" not in q.on_pre and q.source != q.target and (q.weight or 0) > best[t]:
                best[t], self.gate_src[t] = q.weight, ix[q.source]
        self.relay = np.flatnonzero(self.gate & (self.gate_src >= 0))
        self.decoded = np.array([name in decoded for name in names])
        # a NOT or a NOR: a population that only the tonic input excites (others inhibit); `tonic_of` its tonic
        self.tonic_of = np.zeros(self.n, int)
        self.negation = np.zeros(self.n, bool)
        other = set()
        for q in circuit.projections:
            if "gi_post" in q.on_pre or kind[ix[q.target]] != "population":
                continue
            if tonic[ix[q.source]]:
                self.negation[ix[q.target]] = True
                self.tonic_of[ix[q.target]] = ix[q.source]
            else:
                other.add(ix[q.target])
        self.negation[list(other)] = False
        members = np.flatnonzero(self.masks["group"])
        if len(members):
            gid = np.array([group_of[names[i]] for i in members])
            order = np.argsort(gid, kind="stable")
            self.group_members = members[order]
            gid = gid[order]
            self.group_starts = np.flatnonzero(np.r_[True, gid[1:] != gid[:-1]])
            self.group_id = np.repeat(np.arange(len(self.group_starts)), np.diff(np.r_[self.group_starts, len(gid)]))
        else:
            self.group_members = np.zeros(0, int)
        self.ins = {name: i for i, name in enumerate(names) if self.is_input[i]}

    @classmethod
    def from_folder(cls, folder, condition: str | None = None) -> "LiteNet":
        """The circuit of a folder for a condition, as `compiler.compile.build` makes it (its agents too)."""
        from ..lang.compiler.compile import compile_net

        _, net, logic = compile_net(folder, condition)
        return cls.from_compiled(net, logic, condition)

    @classmethod
    def from_compiled(cls, net, logic, condition: str | None = None) -> "LiteNet":
        """The circuit of a net and its logic already compiled (`compile_net`) for a condition."""
        from ..lang.compiler.compile import several

        circuit = net.circuit(condition)
        kinds = dict(net.kinds)
        atleast = {}
        for _, name, written, _ in logic.equations:
            m = re.match(r"atleast (\d+)", written)
            if m:
                atleast[str(name)] = int(m.group(1))
        agents = list(net.agents or [])
        if agents:
            circuit = several(circuit, agents, net.channels)
            kinds = {f"{a}_{k}": v for a in agents for k, v in kinds.items()}
            atleast = {f"{a}_{k}": v for a in agents for k, v in atleast.items()}
            channels = {p.name for p in circuit.populations}
            kinds.update({name: "population" for name in channels if name not in kinds})
        decoded = set(logic.decoded)
        if agents:
            decoded = {f"{a}_{d}" for a in agents for d in decoded}
        return cls(circuit, kinds, atleast, agents, decoded)


def circuit_size(circuit, name: str) -> int:
    return next(p.size for p in circuit.populations if p.name == name)


def _bound_weight(q) -> float:
    m = re.search(r"w = w \+ hit \* \(([-\d.eE]+)\*mV", q.on_pre)
    return float(m.group(1)) if m else float(q.weight or 0.0)


class LiteCopy:
    """One job's run on a `LiteNet`, read as a bench is (`rate`, `spike_times`, `sizes`): the protocol's measures, its
    waits (`proto.lif.live.play_live`) and its expectations read it unchanged."""

    def __init__(self, net: LiteNet):
        self.net = net
        self.sizes = {name: 1 for name in net.names}
        self.s = np.zeros(net.n, bool)
        self.level = np.zeros(net.n)  # a source's weight on its targets: 1 on, an input by its rate, 0 off
        self.inputs = np.zeros(net.n, bool)
        self.input_rate = np.zeros(net.n)
        self.sums = {c: np.zeros(net.n, np.int64) for c in net.channels}
        self.written = np.zeros(len(net.bound_src), bool)
        self.bound_on = np.zeros(len(net.bound_src), bool)  # written and its source on: what it adds now
        self.started = np.zeros(len(net.phases))  # when each phase came on
        self.armed = np.zeros(net.n, np.int64)  # the steps the condition that stores has held, up to SETTLE_CHOICE
        self.charge = np.zeros(len(net.slow_src))  # what each projection of slow synapses gathered (mV ms)
        self.slow_in = np.zeros(net.n, np.int64)  # what the charged ones add to each target
        self.time = 0.0
        self.toggles: list[list[float]] = [[] for _ in range(net.n)]  # the times each population turned on or off
        self.steps = 0
        self.frozen = False

    @property
    def t(self) -> float:
        return self.time

    # what a bench does
    def set(self, name: str, on, strength: float = INPUT_DRIVE) -> None:
        i = self.net.ix.get(name)
        if i is None or not self.net.is_input[i]:
            return
        if isinstance(on, float) and on:
            on, strength = True, on
        self.inputs[i] = bool(on)
        self.input_rate[i] = _rate(strength) if on else 0.0

    def learning(self, on: bool, pathway: bool = True) -> None:
        pass

    def recording(self, on: bool) -> None:
        pass  # every change is kept: a few per population

    def watch(self, names) -> None:
        pass

    def freeze(self) -> None:
        self.frozen = True

    def play(self, events: list, duration: float, every: float = 50.0) -> None:
        """As `Bench.play`: the events applied on the grid of `every` ms, the run for `duration` ms."""
        pending = sorted(((np.ceil((t - 1e-6) / every) * every, k, name, on) for k, (t, name, on) in enumerate(events)
                          if name not in ("recording", "learning")))
        start = self.time
        k = 0
        while self.time < start + duration - 1e-6:
            while k < len(pending) and pending[k][0] <= self.time - start + 1e-6:
                self.set(pending[k][2], pending[k][3])
                k += 1
            until = start + (pending[k][0] if k < len(pending) else duration)
            self.run(min(until, start + duration) - self.time)

    def run(self, ms: float) -> None:
        """On for `ms`, the inputs as they are set."""
        end = self.time + ms
        while self.time < end - 1e-6:
            if self.frozen:
                self.time = end
                return
            moved = self._step()
            self.time += DT
            if not moved:  # a fixed point: nothing changes until an input does, a phase ends or a timer gives up
                wake = min(end, self.time + self._slow_wake())
                on = self.s[self.net.phases]
                if on.any():
                    wake = min(wake, float(np.min(self.started[on] + self.net.ms[on])))
                to = max(self.time, min(end, np.ceil((wake - 1e-6) / DT) * DT))
                if to > self.time:
                    self._charge(to - self.time)
                    self.time = to

    def rate(self, name: str, start: float, end: float) -> float:
        return self._on_time(self.net.ix[name], start, end) / max(end - start, 1e-9) * RATE_ON

    def spike_times(self, name: str, since: float = 0.0) -> np.ndarray:
        """A spike each step it is on (one neuron at `RATE_ON`), from `since`."""
        times = self.toggles[self.net.ix[name]] + ([self.time] if self.s[self.net.ix[name]] else [])
        out = [np.arange(max(a, np.floor(since / DT) * DT), b, DT) for a, b in zip(times[::2], times[1::2]) if b > since]
        return np.concatenate(out) if out else np.zeros(0)

    def on(self, name: str) -> bool:
        return bool(self.s[self.net.ix[name]])

    def _on_time(self, i: int, t0: float, t1: float) -> float:
        times = self.toggles[i] + ([max(self.time, t1)] if self.s[i] else [])
        return sum(max(0.0, min(b, t1) - max(a, t0)) for a, b in zip(times[::2], times[1::2]))

    # the rules
    def _sum(self, level_new: np.ndarray, changed: np.ndarray) -> None:
        """The sums moved by the sources whose level changed."""
        for c, (start, tgt, val) in self.net.channels.items():
            a, b = start[changed], start[changed + 1]
            count = b - a
            if not count.sum():
                continue
            idx = np.repeat(a - np.cumsum(np.r_[0, count[:-1]]), count) + np.arange(count.sum())
            src = np.repeat(changed, count)
            delta = level_new[src] - self.level[src]
            if c in ("lane", "alone"):  # counted, not weighed
                delta = (level_new[src] > 0).astype(float) - (self.level[src] > 0)
            np.add.at(self.sums[c], tgt[idx], np.round(val[idx] * delta).astype(np.int64))

    def _codes(self) -> np.ndarray:
        """Each population's rule for the compiled pass (`_lite_step`)."""
        net, m = self.net, self.net.masks
        code = np.full(net.n, 8, np.int8)  # a group's member or a ring's phase: NumPy's
        code[m["pop"]] = 0
        code[m["pop"] & net.decoded] = 1
        code[m["pop"] & net.negation] = 2
        for k, name in ((3, "hold"), (4, "aux"), (5, "latch"), (6, "atleast"), (7, "input")):
            code[m[name]] = k
        return code

    def _step(self) -> bool:
        net, s, S = self.net, self.s, self.sums
        theta = THETA * SCALE
        ia, io, ir = S["ia"], S["io"], S["ir"]
        ex = S["ex"] + self.slow_in
        selfs = S["self"]
        if not _RULES:
            _RULES.append(_compiled())
        if _RULES[0] is not None:
            if getattr(net, "code", None) is None:
                net.code = self._codes()
                net.loop8, net.held8 = net.loop.view(np.uint8), net.held.view(np.uint8)
                net.atleast64 = net.atleast.astype(np.int64)
                net.tonic64 = net.tonic_of.astype(np.int64)
            new = s.copy()
            armed = self.armed
            armed_moved = _RULES[0].rules(net.code, ex, selfs, ia, io, ir, S["lane"], S["alone"], net.atleast64, net.held8,
                                    net.loop8, net.tonic64, s.view(np.uint8), self.inputs.view(np.uint8), armed,
                                    new.view(np.uint8), theta, KAPPA, SETTLE, SETTLE_CHOICE, SCALE)
            return self._after_rules(new, ex, ir, ia, io, armed_moved)
        new = s.copy()
        m = net.masks
        # any inhibition but the tonic floor shuts a population (an OR vetoed, a gate by its hold); a decoded item
        # weighs its vetoes against its code's units, as the weights give (a superposed link tolerated); a floor (the
        # tonic input, `io` once `ir` is 0) is passed by an excitation that reaches it (a kind resembled onto its
        # identity, lib/kinds: as tuned, one input as strong as the floor; a coincidence, two inputs over it)
        drive = ex + selfs * s + net.held * 10 ** 9
        pop = (ir <= 0) & (drive - io >= 0) & (drive > theta)
        pop[net.decoded] = (ex - KAPPA * ia > theta)[net.decoded]
        # a NOT: any input shuts it, the tonic input too when it inhibits more than it drives (`x & tonic` compiles to a
        # NOT of the tonic input, never on: `x` passes unchanged, L101's `to_write = opening_kind & tonic`)
        pop[net.negation] = ((ir <= 0) & (ex - io > theta))[net.negation] & self.s[net.tonic_of[net.negation]]
        new[m["pop"]] = pop[m["pop"]]
        new[m["hold"]] = (ia <= 0)[m["hold"]]
        new[m["aux"]] = (ex + selfs > 0)[m["aux"]]
        # what is stored needs its input held: a glitch, where one population turns a step before another, writes
        # nothing (LIF populations integrate over ~10 ms, a competition takes longer to turn)
        setting = ex - io > theta
        before = self.armed
        self.armed = np.where(setting, np.minimum(before + 1, SETTLE_CHOICE), 0)
        latch = ((self.armed >= SETTLE) | (s & net.loop)) & ~(ir > 0)
        new[m["latch"]] = latch[m["latch"]]
        if m["atleast"].any():
            fire = (S["lane"] >= net.atleast * SCALE) | (S["alone"] > 0)
            new[m["atleast"]] = fire[m["atleast"]]
        new[m["input"]] = self.inputs[m["input"]]
        return self._after_rules(new, ex, ir, ia, io, bool((self.armed != before).any()))

    def _after_rules(self, new, ex, ir, ia, io, armed_moved: bool) -> bool:
        """The step after each population's own rule: groups, rings, inputs driven from inside, bound synapses,
        the sums. Whether anything moved."""
        net, s, S = self.net, self.s, self.sums
        theta = THETA * SCALE
        g = net.group_members
        K = _RULES[0] if _RULES else None
        if len(g) and K is not None:
            if getattr(net, "c_members", None) is None:
                net.c_members, net.c_starts = g.astype(np.int64), net.group_starts.astype(np.int64)
                net.c_selector = net.selector.view(np.uint8)
            K.groups(net.c_members, net.c_starts, ex, io, ir, self.armed, s.view(np.uint8), net.loop.view(np.uint8),
                     net.c_selector, new.view(np.uint8), theta, SETTLE_CHOICE)
        elif len(g):
            drive, reset = (ex - io)[g], (ir > 0)[g]
            live = ~reset & (drive > theta) & (self.armed[g] >= SETTLE_CHOICE)
            held = s[g] & ~reset & net.loop[g] & (drive > -theta)
            # a selector's winner holds while its input does, against a newcomer; a register takes the strongest
            # item written
            sel = net.selector[g]
            incumbent = held & sel & live
            holding = np.logical_or.reduceat(incumbent, net.group_starts)[net.group_id]
            masked = np.where(live, drive, np.iinfo(np.int64).min)
            best = np.maximum.reduceat(masked, net.group_starts)[net.group_id]
            anyl = np.logical_or.reduceat(live, net.group_starts)[net.group_id]
            top = live & (drive >= best)
            pos = np.where(top, np.arange(len(g)), len(g))
            first = np.minimum.reduceat(pos, net.group_starts)[net.group_id] == np.arange(len(g))
            new[g] = np.where(holding, incumbent, np.where(anyl, first, held))
        if len(net.phases):
            self._phases(new, ex, ir)
        new[net.driven] = self.inputs[net.driven] | (ex > theta)[net.driven]
        moved = False
        if K is not None:
            if getattr(net, "c_relay", None) is None:
                net.c_relay, net.c_gate_src = net.relay.astype(np.int64), net.gate_src.astype(np.int64)
                net.c_input, net.c_driven = net.is_input.view(np.uint8), net.driven.view(np.uint8)
                net.c_bound = [a.astype(np.int64) for a in (net.bound_src, net.bound_tgt, net.bound_val, net.gate_of,
                                                            net.gate_pop, net.clear_of, net.clear_pop)]
            if not hasattr(self, "_scratch"):
                B = len(net.bound_src)
                self._scratch = (np.zeros(len(net.relay)), np.zeros(B, np.uint8), np.zeros(B, np.uint8))
            level, fast = np.empty(net.n), np.empty(net.n, bool)
            n8 = new.view(np.uint8)
            K.levels(n8, self.inputs.view(np.uint8), net.c_input, self.input_rate, net.c_driven, net.c_relay,
                     net.c_gate_src, _REF_RATE, WRITE_HZ, level, fast.view(np.uint8), self._scratch[0])
            if len(net.bound_src):
                moved = K.bound(n8, fast.view(np.uint8), self.written.view(np.uint8), self.bound_on.view(np.uint8),
                                *net.c_bound, S["ex"], self._scratch[1], self._scratch[2])
            return self._sums_after(new, level, armed_moved, moved)
        # bound synapses: written while their three ends fire fast enough, cleared while a clear fires
        level = np.where(new, 1.0, 0.0)
        fast = new & ~(net.is_input & self.inputs & (self.input_rate < WRITE_HZ))
        level[net.is_input] = np.where(new[net.is_input], self.input_rate[net.is_input] / _REF_RATE, 0.0)
        inside = net.driven & new & ~self.inputs  # an input fired from inside: as any population
        level[inside] = 1.0
        g = net.relay[new[net.relay]]
        level[g] = np.maximum(level[net.gate_src[g]], 1.0)  # a gate open: its source's rate, a population's at least
        if len(net.bound_src):
            B = len(net.bound_src)
            cleared = np.bincount(net.clear_of, weights=new[net.clear_pop], minlength=B) > 0
            gated = np.bincount(net.gate_of, weights=fast[net.gate_pop], minlength=B) > 0
            self.written = (self.written & ~cleared) | (gated & fast[net.bound_src] & fast[net.bound_tgt])
            on = self.written & new[net.bound_src]
            delta = on != self.bound_on
            if delta.any():
                np.add.at(S["ex"], net.bound_tgt[delta], net.bound_val[delta] * np.where(on[delta], 1, -1))
                self.bound_on = on
                moved = True
        return self._sums_after(new, level, armed_moved, moved)

    def _sums_after(self, new, level, armed_moved: bool, moved: bool) -> bool:
        """The sums moved by the levels that changed, the toggles kept, the slow synapses charged."""
        s = self.s
        changed = np.flatnonzero(level != self.level)
        if len(changed):
            self._sum(level, changed)
            self.level = level
        flipped = np.flatnonzero(new != s)
        for i in flipped:
            self.toggles[i].append(self.time)
        self.s = new
        self.steps += 1
        crossed = self._charge(DT)
        return bool(len(changed)) or moved or crossed or armed_moved

    def _charge(self, ms: float) -> bool:
        """The slow synapses over `ms`: each projection gathering while its source fires (up to `CHARGE`), decaying
        once it stops. A projection charged fires its target: its w p N counted `GN` times, at least twice `THETA`.
        Whether one crossed `CHARGE` either way."""
        net = self.net
        if not len(net.slow_src):
            return False
        before = self.charge >= CHARGE - 1e-9
        on = self.s[net.slow_src]
        self.charge = np.where(on, np.minimum(self.charge + net.slow_val * ms, CHARGE),
                               self.charge * np.exp(-ms / TAU_SLOW))
        charged = self.charge >= CHARGE - 1e-9
        if (charged == before).all():
            return False
        value = np.maximum(net.slow_val * GN, 2 * THETA) * SCALE
        self.slow_in = np.bincount(net.slow_tgt, weights=np.where(charged, value, 0.0), minlength=net.n).astype(np.int64)
        return True

    def _slow_wake(self) -> float:
        """In how many ms a projection of slow synapses is next charged, nothing else changing (inf: never)."""
        net = self.net
        up = self.s[net.slow_src] & (self.charge < CHARGE - 1e-9) if len(net.slow_src) else np.zeros(0, bool)
        if not up.any():
            return np.inf
        return max(float(np.min((CHARGE - self.charge[up]) / net.slow_val[up])), 0.0)

    def _phases(self, new: np.ndarray, ex: np.ndarray, ir: np.ndarray) -> None:
        net, theta = self.net, THETA * SCALE
        for k, i in enumerate(net.phases):
            if ir[i] > 0:
                new[i] = False
            elif self.s[i] and self.time - self.started[k] >= net.ms[k] - 1e-6:
                new[i] = False
                j = net.next[k]
                if j >= 0 and ir[j] <= 0:
                    kj = int(np.flatnonzero(net.phases == j)[0])
                    new[j], self.started[kj] = True, self.time
            elif not self.s[i] and ex[i] > theta:
                new[i], self.started[k] = True, self.time
