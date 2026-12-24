"""A circuit run as its gates (`run --gates`): the logic of the circuit read off its wiring, one node per operator,
evaluated event by event in compiled code. No neurons, and no rate computed as it runs.

`--lite` (`proto.lif.sim.lite`) keeps a boolean per population and recomputes every population's weighted sums each
step. Here the populations a motif adds to make an operator out of neurons are folded back into the operator, and the
weights are read once, when the gates are built:

| Written | Neurons (LIF, `--lite`) | Gate here |
|---|---|---|
| `g = a while b` | `g` excited by `a`, inhibited by a hold that `b` inhibits | `g = a AND b`: a clause `any(b)` (the double negation folded) |
| `y = a & b` | `y` excited by `a`, vetoed by `y_off`, a NOT of `b` driven by the tonic input | `y = a AND (b OR NOT tonic)` |
| `y = any(xs) & !v` | `y` excited by each `x`, inhibited by `v` | `y = OR(xs) AND NOT v` |
| `y = !any(xs)` | `y` driven by the tonic input, inhibited by each `x` | `y = tonic AND NOR(xs)` |
| an OR whose inputs each pass its threshold (and its floor) alone | weighted sum | `OR` (the weights do not matter) |
| `atleast(n, ...)`, a decode, inputs that need each other | weighted sum | a threshold gate (the weights, in mV, decide) |
| a state (latch) | set, recurrent, reset populations | a set-reset flip-flop: set by its input held 10 ms, held, cleared by any veto |
| `<~` (a bound synapse) | synapses written by a third signal | a one-bit cell: `w <- (w AND NOT clear) OR (src AND tgt AND gate)`, adding its weight to `tgt` while `w AND src` |
| `slow(...)` | NMDA synapses that charge | a timer: on once its source has been on long enough |
| a register, a selector, a ring | populations in competition, phases | the same rules as `--lite` (the strongest input held 20 ms wins; a phase for the time its hold gives) |

A step is 10 ms (`GATES_DT`; `--lite`'s is 5: see `GateCopy`) and every node keeps the delay its populations had: a folded clause changes a step after what
it reads, as the hold or the NOT it replaces did, so the races of the circuit stay (a read that answers in the step
between the end of a write and the end of what it reads, in L83, is lost if a gate answers a step sooner; a set must
hold two steps, a choice four). No rate is computed during the run: an input whose role declares a rate
(`rate=100` in `circuit.params`) weighs on its targets by it, and a gate relaying it as it does, weights fixed when
the gates are built (`GATES_RATES=declared`); `GATES_RATES=none` makes every source weigh as one, the logic with no
number but the thresholds (what then fails needs its call's weight: L83, L101), `GATES_RATES=run` the rate an input
is set at as the run goes, as `--lite`.
An input below 50 Hz writes no bound synapse either way. Never a result to report: a check of the logic, like `--lite`
(`docs/tools.md`).
"""

from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from .lite import (CHARGE, DT, GN, KAPPA, RATE_ON, SCALE, SETTLE, SETTLE_CHOICE, TAU_SLOW, THETA, WRITE_HZ,
                   LiteCopy, LiteNet, _rate, _REF_RATE)

POP, DECODED, NEGATION, HOLD, AUX, LATCH, ATLEAST, INPUT, DRIVEN, GROUP, PHASE = range(11)
TO_E, TO_V, TO_CLAUSE = range(3)
CODES = {POP: "gate", DECODED: "decode", NEGATION: "NOT", HOLD: "hold", AUX: "inner", LATCH: "flip-flop",
         ATLEAST: "at least n", INPUT: "input", DRIVEN: "input driven", GROUP: "competition", PHASE: "clock phase"}
HELD = 10 ** 12  # the excitation of a population driven from the start
GATES_DT = 10.0  # ms a step (`GateCopy`; `GATES_DT` sets another)


def _kernel():
    import pyximport

    pyximport.install(setup_args={"include_dirs": np.get_include()}, language_level=3, inplace=False)
    from . import _gates_kernel

    return _gates_kernel


def _edges(channel, n):
    """A channel of `LiteNet` (sorted by source) as (sources, targets, values)."""
    start, tgt, val = channel
    return np.repeat(np.arange(n), np.diff(start)), tgt, val


class GateNet:
    """The gates of a circuit, built from its `LiteNet` (the same circuit, lesions and agents, the same reading of
    each population's kind)."""

    def __init__(self, lite: LiteNet, drives: dict | None = None, rates: str | None = None):
        """`rates` (`GATES_RATES`): "declared" (the default), each input weighs on its targets by the rate its role
        declares (`circuit.params`, `rate=100`: twice an input at 47 Hz), a gate relaying it as it does, the weights
        fixed once built; "run", by the rate it is set at as the run goes, as `--lite` (a protocol's `at` too); "none",
        every source as one. `drives`: each input's declared drive (mV, `Net.drives`)."""
        import os

        rates = rates or os.environ.get("GATES_RATES", "declared")
        if rates not in ("declared", "run", "none"):
            raise ValueError(f"GATES_RATES: declared, run or none, not {rates!r}")
        L, n = lite, lite.n
        self.lite, self.n, self.names, self.ix = L, n, L.names, L.ix
        m, theta = L.masks, int(THETA * SCALE)
        code = np.full(n, POP, np.int8)
        code[m["pop"] & L.decoded] = DECODED
        code[m["pop"] & L.negation] = NEGATION
        for c, name in ((HOLD, "hold"), (AUX, "aux"), (LATCH, "latch"), (ATLEAST, "atleast"), (INPUT, "input"),
                        (GROUP, "group"), (PHASE, "phase")):
            code[m[name]] = c
        code[L.driven] = DRIVEN
        self.code = code
        tonic = L.tonic
        ch = {c: _edges(L.channels[c], n) for c in L.channels}

        # what each population receives, by channel
        into = defaultdict(lambda: defaultdict(list))  # target -> channel -> [(source, value)]
        for c, (src, tgt, val) in ch.items():
            for s, t, v in zip(src.tolist(), tgt.tolist(), val.tolist()):
                into[t][c].append((s, v))
        floor = np.zeros(n, np.int64)  # the tonic input's inhibition of each (its floor)
        for t, chans in into.items():
            floor[t] = sum(v for s, v in chans["io"] if tonic[s])

        th = np.full(n, theta, np.int64)
        base = np.zeros(n, np.int64)
        uses_ex = ~np.isin(code, [HOLD, INPUT, ATLEAST])
        edges = []  # (source, kind, index, weight)
        clauses = []  # (owner, base)
        self.folded = Counter()  # the double negations folded, by the kind of the node folded
        self.pure = 0  # gates whose weights do not matter: each excitation passes alone
        self.threshold = 0

        def negation_clause(t: int, s: int) -> bool:
            """`s` vetoes `t`: if `s` is a hold or a NOT of what it is inhibited by, `t` gets a clause instead (the
            OR of what inhibits `s`), and True."""
            if code[s] == HOLD:
                lits = [(x, 1) for x, _ in into[s]["ia"]]
                b = 0
            elif code[s] == NEGATION:
                drivers = {x for x, _ in into[s]["ex"]}
                if not drivers or not all(tonic[x] for x in drivers):
                    return False
                net = sum(v for _, v in into[s]["ex"]) - floor[s]
                if net <= theta:  # never on (`x & tonic`): its veto is no veto
                    self.folded["NOT never on"] += 1
                    return True
                lits = [(x, 1) for x, _ in into[s]["ir"]] + [(x, -1) for x in drivers]
                b = 1  # NOT tonic: on while the tonic input is off
            else:
                return False
            c = len(clauses)
            clauses.append((t, b))
            for x, w in lits:
                edges.append((x, TO_CLAUSE, c, w))
            self.folded[CODES[int(code[s])]] += 1
            return True

        for t in range(n):
            c, chans = int(code[t]), into[t]
            if c in (POP, AUX, DRIVEN, PHASE, NEGATION, DECODED, LATCH, GROUP):
                for s, v in chans["ex"]:
                    edges.append((s, TO_E, t, v))
            if c in (POP, AUX):
                for s, v in chans["self"]:
                    edges.append((s, TO_E, t, v))
            if c == POP:
                th[t] = max(theta, int(floor[t]) - 1)  # over its threshold and as strong as its floor
                if L.held[t]:
                    base[t] = HELD
                for s, _ in chans["ir"]:
                    if not negation_clause(t, s):
                        edges.append((s, TO_V, t, 1))
                exc = [v for _, v in chans["ex"]]
                if exc and not L.held[t]:
                    if min(exc) > th[t]:
                        self.pure += 1
                    else:
                        self.threshold += 1
            elif c == DECODED:  # its code's units against the others, as the weights give
                for s, v in chans["ia"]:
                    edges.append((s, TO_E, t, -int(round(v * KAPPA))))
                self.threshold += 1
            elif c == NEGATION:
                for s, v in chans["io"]:
                    if tonic[s]:
                        edges.append((s, TO_E, t, -v))
                for s, _ in chans["ir"]:
                    edges.append((s, TO_V, t, 1))
            elif c == HOLD:
                for s, _ in chans["ia"]:
                    edges.append((s, TO_V, t, 1))
            elif c == AUX:
                th[t] = 0
            elif c in (LATCH, GROUP):  # set by what excites it over what inhibits it from outside; reset by a veto
                for s, v in chans["io"]:
                    edges.append((s, TO_E, t, -v))
                for s, _ in chans["ir"]:
                    edges.append((s, TO_V, t, 1))
            elif c == ATLEAST:
                k = int(L.atleast[t])
                for s, v in chans["lane"]:
                    edges.append((s, TO_E, t, SCALE))
                for s, v in chans["alone"]:
                    edges.append((s, TO_E, t, k * SCALE))
                th[t] = k * SCALE - 1
                self.threshold += 1
            elif c == PHASE:
                for s, _ in chans["ir"]:
                    edges.append((s, TO_V, t, 1))
        self.th, self.base = th, base

        e = np.array(edges, np.int64).reshape(-1, 4)
        order = np.argsort(e[:, 0], kind="stable")
        e = e[order]
        self.ostart = np.searchsorted(e[:, 0], np.arange(n + 1)).astype(np.int64)
        self.okind, self.oidx, self.ow = e[:, 1].astype(np.int8), e[:, 2].copy(), e[:, 3].copy()
        self.cowner = np.array([o for o, _ in clauses], np.int64)
        self.cbase = np.array([b for _, b in clauses], np.int64)
        self.nclause = np.bincount(self.cowner, minlength=n).astype(np.int32) if clauses else np.zeros(n, np.int32)
        self.uses_ex = uses_ex

        # competitions
        gid = np.full(n, -1, np.int64)
        members = L.group_members
        if len(members):
            gid[members] = L.group_id
            self.gmem = members.astype(np.int64)
            self.gstart = np.r_[L.group_starts, len(members)].astype(np.int64)
        else:
            self.gmem, self.gstart = np.zeros(0, np.int64), np.zeros(1, np.int64)
        self.gid = gid
        # rings
        self.pnode = L.phases.astype(np.int64)
        self.pidx = np.full(n, -1, np.int64)
        self.pidx[self.pnode] = np.arange(len(self.pnode))
        self.pnext, self.pms = L.next.astype(np.int64), L.ms.astype(float)
        # slow synapses: timers
        self.ssrc, self.stgt = L.slow_src.astype(np.int64), L.slow_tgt.astype(np.int64)
        self.sval = L.slow_val.astype(float)
        self.sadd = np.round(np.maximum(self.sval * GN, 2 * THETA) * SCALE).astype(np.int64)
        so = np.argsort(self.ssrc, kind="stable")
        self.sostart = np.searchsorted(self.ssrc[so], np.arange(n + 1)).astype(np.int64)
        self.solist = so.astype(np.int64)
        # bound synapses: one bit each, and for each node the bits it takes part in
        B = len(L.bound_src)
        self.bsrc, self.btgt, self.bval = (a.astype(np.int64) for a in (L.bound_src, L.bound_tgt, L.bound_val))

        def csr(of, pop):
            o = np.argsort(of, kind="stable")
            return np.searchsorted(of[o], np.arange(B + 1)).astype(np.int64), pop[o].astype(np.int64)

        self.bgstart, self.bglist = csr(L.gate_of, L.gate_pop)
        self.bcstart, self.bclist = csr(L.clear_of, L.clear_pop)
        pairs = [(int(x), b) for b in range(B) for x in (self.bsrc[b], self.btgt[b])]
        pairs += [(int(p), int(b)) for b, p in zip(L.gate_of, L.gate_pop)]
        pairs += [(int(p), int(b)) for b, p in zip(L.clear_of, L.clear_pop)]
        pairs = np.array(sorted(set(pairs)), np.int64).reshape(-1, 2)
        self.nbstart = np.searchsorted(pairs[:, 0], np.arange(n + 1)).astype(np.int64)
        self.nblist = pairs[:, 1].copy()
        self.tonic_of = L.tonic_of.astype(np.int64)
        self.loop, self.selector, self.is_input = L.loop, L.selector, L.is_input
        self.gate_src = L.gate_src.astype(np.int64) if rates == "run" else np.full(n, -1, np.int64)
        self.rates = rates
        if rates == "declared":  # each input's declared rate, and a gate's relaying it, folded into its weights
            level = np.ones(n)
            for name, mv in (drives or {}).items():
                if name in self.ix and self.is_input[self.ix[name]]:
                    level[self.ix[name]] = _rate(mv) / _REF_RATE
            for g in L.relay:
                level[g] = max(level[L.gate_src[g]], 1.0)
            src = np.repeat(np.arange(n), np.diff(self.ostart))
            scale = (self.okind == TO_E) & (level[src] != 1.0)
            self.ow[scale] = np.round(self.ow[scale] * level[src[scale]]).astype(np.int64)
            self.declared = {self.names[i]: float(level[i]) for i in np.flatnonzero(level != 1.0)}

    @classmethod
    def from_compiled(cls, net, logic, condition: str | None = None) -> "GateNet":
        agents = list(net.agents)
        drives = {f"{a}_{k}": v for a in agents for k, v in net.drives.items()} if agents else dict(net.drives)
        return cls(LiteNet.from_compiled(net, logic, condition), drives)

    @classmethod
    def from_folder(cls, folder, condition: str | None = None) -> "GateNet":
        from ..lang.compiler.compile import compile_net

        _, net, logic = compile_net(folder, condition)
        return cls.from_compiled(net, logic, condition)

    def describe(self) -> str:
        """The gates, by kind, and the double negations folded."""
        kinds = Counter(CODES[int(c)] for c in self.code)
        folded = sum(v for k, v in self.folded.items() if k != "NOT never on")
        parts = ", ".join(f"{v} {k}" for k, v in kinds.most_common())
        return (f"{self.n} nodes ({parts}); {folded} double negations folded into their gates "
                f"({', '.join(f'{v} {k}' for k, v in self.folded.items())}); gates and ORs: {self.pure} pure, "
                f"{self.threshold} threshold; {len(self.ssrc)} timers, {len(self.bsrc)} one-bit synapses")


def _incoming(net: GateNet) -> dict:
    """For each node, what reaches it: kind -> [(source, weight)], clauses as ("clause", c)."""
    src = np.repeat(np.arange(net.n), np.diff(net.ostart))
    into = defaultdict(lambda: defaultdict(list))
    for s, k, i, w in zip(src.tolist(), net.okind.tolist(), net.oidx.tolist(), net.ow.tolist()):
        if k == TO_CLAUSE:
            into[int(net.cowner[i])][("clause", i)].append((s, w))
        else:
            into[i][k].append((s, w))
    return into


def equations(net: GateNet, only: str | None = None, limit: int = 60) -> list[str]:
    """The nodes as equations of booleans (`gates FOLDER`): `&` and, `|` or, `!` not; a threshold gate as its weighed
    sum (mV) against its threshold."""
    import re

    into, names = _incoming(net), net.names
    theta = THETA * SCALE

    def any_(xs):
        xs = [names[x] for x in xs]
        return xs[0] if len(xs) == 1 else f"any({', '.join(xs)})"

    def weighed(lits, th):
        terms = " + ".join(f"{w / SCALE:g} {names[s]}" for s, w in lits)
        return f"[{terms} > {th / SCALE:g}]"

    out = []
    for i, name in enumerate(names):
        if only and not re.search(only, name):
            continue
        c, k = int(net.code[i]), into[i]
        ex, veto = k.get(TO_E, []), [s for s, _ in k.get(TO_V, [])]
        parts = []
        if c == INPUT:
            continue
        if net.base[i]:
            parts.append("1")
        elif ex:
            pos = [(s, w) for s, w in ex if w > 0 and s != i]
            if c in (POP, AUX, DRIVEN, PHASE) and pos and all(w > net.th[i] for _, w in pos) and \
                    all(w > 0 for _, w in ex):
                parts.append(any_([s for s, _ in ex]))
            else:
                parts.append(weighed(ex, net.th[i]))
        for key, lits in k.items():
            if isinstance(key, tuple):
                pos = [s for s, w in lits if w > 0]
                neg = [f"!{names[s]}" for s, w in lits if w < 0]
                parts.append("any(" + ", ".join([names[x] for x in pos] + neg) + ")" if len(pos) + len(neg) > 1
                             else (names[pos[0]] if pos else neg[0]))
        if c == NEGATION:
            parts.append(names[int(net.tonic_of[i])])
        if veto:
            parts.append(f"!{any_(veto)}")
        rhs = " & ".join(parts) if parts else "0"
        if c == LATCH:
            rhs = f"flip-flop(set {rhs.replace(' & !', ', reset ', 1) if veto else rhs})"
        elif c == GROUP:
            rhs = f"strongest of its group({rhs})"
        elif c == PHASE:
            rhs = f"phase({rhs}), then {names[net.pnext[net.pidx[i]]] if net.pnext[net.pidx[i]] >= 0 else '-'}"
        elif c == DRIVEN:
            rhs = f"input | {rhs}"
        out.append(f"{name} = {rhs}")
        if len(out) >= limit:
            break
    return out


def main(argv: list[str] | None = None) -> None:
    """`python -m proto.lif.lang gates FOLDER [--condition C] [--only REGEX] [--limit N]`: the circuit as its gates."""
    import argparse

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang gates")
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None)
    parser.add_argument("--only", default=None, help="a regular expression: the nodes shown")
    parser.add_argument("--limit", type=int, default=60)
    args = parser.parse_args(argv)
    from ..lang.viewer.page import resolve

    net = GateNet.from_folder(resolve(args.folder), args.condition)
    print(net.describe() + "\n")
    print("\n".join(equations(net, args.only, args.limit)))


class GateCopy:
    """One job's run on a `GateNet`, read as a bench is (`rate`, `spike_times`, `sizes`), as `LiteCopy`."""

    CAP = 1 << 18

    def __init__(self, net: GateNet):
        self.net = net
        n = net.n
        self.sizes = {name: 1 for name in net.names}
        E = net.base.copy()
        cnt = net.cbase.copy()
        nsat = np.bincount(net.cowner[cnt >= 1], minlength=n).astype(np.int32) if len(cnt) else np.zeros(n, np.int32)
        B, S = len(net.bsrc), len(net.ssrc)
        a = dict(code=net.code, th=net.th, ostart=net.ostart, okind=net.okind, oidx=net.oidx, ow=net.ow,
                 cowner=net.cowner, gid=net.gid, gstart=net.gstart, gmem=net.gmem, pidx=net.pidx, pnext=net.pnext,
                 pnode=net.pnode, tonic_of=net.tonic_of, loop=net.loop.view(np.uint8),
                 selector=net.selector.view(np.uint8), uses_ex=net.uses_ex.view(np.uint8),
                 is_input=net.is_input.view(np.uint8), E=E, V=np.zeros(n, np.int64), cnt=cnt,
                 armed=np.zeros(n, np.int64), gstamp=np.zeros(max(len(net.gstart) - 1, 1), np.int64),
                 nclause=net.nclause, nsat=nsat, s=np.zeros(n, np.uint8), inputs=np.zeros(n, np.uint8),
                 weak=np.zeros(n, np.uint8), incand=np.zeros(n, np.uint8), innext=np.zeros(n, np.uint8),
                 newv=np.zeros(n, np.uint8), hasnew=np.zeros(n, np.uint8), cand=np.zeros(n, np.int64),
                 nxt=np.zeros(n, np.int64), changed=np.zeros(n, np.int64), pms=net.pms,
                 pstarted=np.zeros(len(net.pnode)), ssrc=net.ssrc, stgt=net.stgt, sostart=net.sostart,
                 solist=net.solist, sadd=net.sadd, sval=net.sval, q=np.zeros(S), tq=np.zeros(S),
                 charged=np.zeros(S, np.uint8), charging=np.zeros(S, np.uint8), bsrc=net.bsrc, btgt=net.btgt,
                 bval=net.bval, bgstart=net.bgstart, bglist=net.bglist, bcstart=net.bcstart, bclist=net.bclist,
                 nbstart=net.nbstart, nblist=net.nblist, written=np.zeros(B, np.uint8), bon=np.zeros(B, np.uint8),
                 bdirty=np.zeros(B, np.uint8), blist=np.zeros(max(B, 1), np.int64),
                 lvl_in=np.ones(n), used=np.ones(n), gate_src=net.gate_src,
                 **{k: np.zeros(max(int((net.okind == TO_CLAUSE).sum()), 1), np.int64) for k in ("pc0", "pd0", "pc1", "pd1")})
        self.state = a
        import os

        # A step is `GATES_DT` ms, 10 by default: a node on fires once a step, 100 Hz, the rate of a LIF population
        # on, where `--lite`'s 5 ms (200 Hz) ran every stage of a circuit about twice as fast as LIF and lost the
        # races a protocol's world sets against them (L123: the next supposition refuted by the world's word on the
        # last, `shut` lasting 200 ms; L77's times half the GPU's). A slow projection gathers as its source fires:
        # at 100 Hz, half as fast (`CHARGE` scaled by the rate). With both, L123's needs met in 3.2, 6.6 and 8.9 s
        # (GPU: 3.4, 7.0, 9.6); L77 (G01) a question in 850 ms, a wave in 17.7 s, a puzzle in 126 s (GPU: 1048 ms,
        # 17.5 s, 128 s). Not modelled yet: a strong slow projection fires here in some 60 ms, in LIF
        # some 250 to 300 (`lib/agent/needs_suppose`'s POSE; L124's looks end before their protocol waits for them).
        self.dt = float(os.environ.get("GATES_DT", GATES_DT))
        charge = CHARGE * RATE_ON * self.dt / 1000.0
        self.k = _kernel().Kernel(a, self.dt, SETTLE, SETTLE_CHOICE, charge, TAU_SLOW, max(self.CAP, 4 * n))
        self.toggles: list[list[float]] = [[] for _ in range(n)]
        self.frozen = False

    @property
    def s(self) -> np.ndarray:
        return self.state["s"].view(bool)

    @property
    def time(self) -> float:
        return self.k.time

    @time.setter
    def time(self, value: float) -> None:
        self.k.time = value

    t = property(lambda self: self.k.time)
    steps = property(lambda self: self.k.steps)

    def set(self, name: str, on, strength: float | None = None) -> None:
        i = self.net.ix.get(name)
        if i is None or not self.net.is_input[i]:
            return
        from . import INPUT_DRIVE

        strength = INPUT_DRIVE if strength is None else strength
        if isinstance(on, float) and on:
            on, strength = True, on
        rate = _rate(strength) if on else 0.0
        self.k.set_input(i, bool(on), bool(on) and rate < WRITE_HZ, rate / _REF_RATE if self.net.rates == "run" else 1.0)

    def learning(self, on: bool, pathway: bool = True) -> None:
        pass

    def recording(self, on: bool) -> None:
        pass

    def watch(self, names) -> None:
        pass

    def freeze(self) -> None:
        self.frozen = True

    play = LiteCopy.play
    rate = LiteCopy.rate
    spike_times = LiteCopy.spike_times
    on = LiteCopy.on
    _on_time = LiteCopy._on_time

    def run(self, ms: float) -> None:
        end = self.k.time + ms
        if self.frozen:
            self.k.time = end
            return
        while self.k.run(end, int(THETA * SCALE)):
            self._drain()
        self._drain()

    def _drain(self) -> None:
        times, nodes = self.k.drain()
        tg = self.toggles
        for t, i in zip(times.tolist(), nodes.tolist()):
            tg[i].append(t)


__all__ = ["GateNet", "GateCopy", "RATE_ON"]
