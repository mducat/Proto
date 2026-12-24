"""Circuits written as logic, over `proto.lif.net` (the embedded form of `docs/design/network_dsl.md`).

A `Logic` wraps a `Net`. Its signals (`Sig`) are the net's populations (`Pop`, so they wire themselves as before)
with logical operators, and `let` turns an expression into the motifs it stands for, each with one fixed
expansion:

| Written | Made |
|---|---|
| `let(n, a & b, **gate)` | a gate `n` by disinhibition: **the left operand is the source**, the right one opens it |
| `let(n, a & b & ~v & ~any_of(vs), veto=w)` | the same gate, inhibited by `v` and each of `vs` (a veto, weight `w`) |
| `let(n, any_of(xs))` | a population `n` excited by each of `xs` (an OR; `w`, `slow`) |
| `let(n, ~x)`, `let(n, ~any_of(xs))` | a population `n` driven by the tonic input, inhibited by each (a NOT, a NOR) |
| `let(n, any_of(xs) & ~v, veto=w)` | the OR, vetoed |
| `hold(n, set=s, reset=r, **latch)` | a latch: set by `s`, its own reset link from `r` |
| `until(x, c, w)` | an inhibition of `x` by `c`, apart from its latch's reset; `c` an expression makes its gate first |
| `floor(x, w)` | the tonic input against `x`: a floor under a latch's noise, or a bias only coincidences overcome |
| `drive(x, s, w)` | `s` excites `x`: an input of an OR written elsewhere, or a relay into a latch's set |
| `encode(xs, CODES, ys, w)` | `xs[i]` excites `ys[u]` for every unit u of `CODES[i]` |
| `decode(xs, CODES, ys, w, veto)` | `ys[i]` excited by the units of its code, inhibited by the others; the vetoes returned |
| `weights(xs, M, ys, w)` | `xs` onto `ys` by a matrix (units of xs x units of ys, signed, times w): a trained network |
| `pair(xs, KEY)` | no neurons: `xs` reindexed, unit u standing for `xs[KEY[u]]` (a permutation of the links) |

The operators are logic only by their tuning: a gate is an AND as long as its hold outweighs its source, an OR
fires on one input only if its weight drives it, and a NOT needs its tonic drive to beat its noise. `check()` tests
each operator of a circuit, with each set of values it is used with, alone on Brian2 (`regime`): up to which rate of
its source a gate stays shut, what it relays open, from which rate of its input a NOT stops. That is the constraint
the notation cannot state: a gate written `a & b` is an AND only for sources slower than its row says.

Expressions are built as they are written, and every `let` adds its motifs and wiring at once, in the order of the
expression (source, opener, vetoes from left to right): a circuit written here in the order of the `Net` calls it
replaces is the same circuit, which `circuit.fingerprint` checks (`tests/test_lang_logic.py` on L62). Indices stay in
Python (loops, comprehensions); there is no compiler, only this expansion. `view()` lists what was written as
equations, block by block, copies made in a loop folded into one line.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from ...net import Net, Pop


class Sig(Pop):
    """A population of a `Logic`'s net, with `&` (gated by), `|` (or) and `~` (not)."""

    def __and__(self, other) -> "And":
        return _expr(self) & other

    def __or__(self, other) -> "Or":
        return _expr(self) | other

    def __invert__(self) -> "Not":
        return Not(Ref(self))


def _vector(x) -> bool:
    """A pattern of the text form (`proto.lif.lang`): combined unit by unit, by its own operators."""
    return hasattr(x, "lanes") or (hasattr(x, "is_array") and x.is_array())


class Expr:
    def __and__(self, other) -> "And":
        if _vector(other):
            return NotImplemented
        return And(_terms(self) + _terms(_expr(other)))

    def __or__(self, other) -> "Or":
        if _vector(other):
            return NotImplemented
        return Or(_items(self) + _items(_expr(other)))

    def __invert__(self) -> "Not":
        return Not(self)


@dataclass(frozen=True)
class Ref(Expr):
    pop: str

    def text(self) -> str:
        return str(self.pop)


@dataclass(frozen=True)
class Or(Expr):
    items: tuple
    slow: bool = False

    def text(self) -> str:
        inner = ", ".join(i.text() for i in self.items)
        return f"{'slow(' if self.slow else ''}any({inner}){')' if self.slow else ''}"


@dataclass(frozen=True)
class Not(Expr):
    of: Expr

    def text(self) -> str:
        return f"!{self.of.text()}"


@dataclass(frozen=True)
class And(Expr):
    terms: tuple

    def text(self) -> str:
        gate = any(isinstance(t, Mark) and t.kind == "gate" for t in self.terms)
        shown = [t.text() for t in self.terms if not isinstance(t, Mark)]
        return " while ".join([shown[0], " & ".join(shown[1:])]) if gate and len(shown) > 1 else " & ".join(shown)


@dataclass(frozen=True)
class Mark(Expr):
    """How the `&` of an expression is to be built, in a file that does not declare `gate conjunctions`: "both", a
    conjunction by a veto (`a & b`: `a` relayed, held off by the silence of `b`), which no rate of `a` passes; "gate",
    the gate by disinhibition, written `a while b` there."""
    kind: str

    def text(self) -> str:
        return ""


BOTH, GATE = Mark("both"), Mark("gate")
AND_W, AND_VETO = 20.0, 250.0  # a conjunction's relay and veto, where its role gives none


def _expr(x) -> Expr:
    if isinstance(x, Expr):
        return x
    if isinstance(x, str):
        return Ref(x)
    if hasattr(x, "signal"):  # a name of the text form (`proto.lif.lang`), resolved where it is used
        return Ref(x.signal())
    raise TypeError(f"not a signal: {x!r}")


def _terms(e: Expr) -> tuple:
    return e.terms if isinstance(e, And) else (e,)


def _items(e: Expr) -> tuple:
    return e.items if isinstance(e, Or) and not e.slow else (e,)


def any_of(xs, slow: bool = False) -> Or:
    """Any of `xs` (an OR); `slow`: through slow synapses."""
    return Or(tuple(_expr(x) for x in xs), slow)


def pair(xs: list, key: list[int]) -> list:
    """`xs` reindexed by a permutation: entry u is `xs[key[u]]`. Writing unit u of a pattern onto `pair(ys, key)[u]`
    stores it permuted; reading `pair(ys, key)[u]` onto unit u reads it back unpermuted. No neurons."""
    return [xs[k] for k in key]


def _pops(e: Expr) -> list[str]:
    """The populations of an OR (or of one signal)."""
    if isinstance(e, Ref):
        return [e.pop]
    if isinstance(e, Or):
        return [p for i in e.items for p in _pops(i)]
    raise ValueError(f"expected a signal or any(...), got {e.text()}")


@dataclass
class Logic:
    """Logic over a `Net`. `tonic` is the input that drives a NOT; `detect` the weights of ORs and NOTs
    ("on": an input of an OR, "tonic": the drive of a NOT, "silence": an input of a NOT)."""

    net: Net
    tonic: str | None = None
    detect: dict = field(default_factory=lambda: {"on": 8.0, "tonic": 12.0, "silence": 8.0})
    equations: list = field(default_factory=list)  # (part, name, written), for `view`
    uses: dict = field(default_factory=dict)  # (operator, its values) -> the names made with them, for `check`
    where: object = None  # a function giving where each equation is written: (file, line, text, loop variables)
    origins: dict = field(default_factory=dict)  # a population -> where it was written (the text form fills it)
    used: dict = field(default_factory=dict)  # (file, line) -> the values each role gave it (the text form fills it)
    modules: dict = field(default_factory=dict)  # a population made in a module -> (name, count, copy) (the text form)
    module_clears: dict = field(default_factory=dict)  # a module -> what clears its states (the text form)
    axes: dict = field(default_factory=dict)  # an array -> the letter of each index, for the view (the text form)
    decoded: list = field(default_factory=list)  # the populations made by `decode`, for `proto.lif.sim.lite`
    atleast: dict = field(default_factory=dict)  # a population written `atleast(n, ...)` -> n, for the same

    def __getstate__(self):  # kept compiled (`compile.CACHE`) without the function that ran with the file
        return {**self.__dict__, "where": None}

    # names

    def sig(self, pop: str) -> Sig:
        return Sig(str(pop), self.net)

    def source(self, name: str, size: int = 20) -> Sig:
        """An input, turned on and off from outside."""
        return self.sig(self.net.source(name, size))

    def sources(self, prefix: str, count: int) -> list[Sig]:
        return [self.source(f"{prefix}_{k}") for k in range(count)]

    def relay(self, name: str, size: int = 20) -> Sig:
        """A population driven only by the wiring (a bus, a latch's set, a register's input)."""
        return self.sig(self.net.population(name, size))

    def relays(self, prefix: str, count: int) -> list[Sig]:
        return [self.relay(f"{prefix}_{k}") for k in range(count)]

    def part(self, name: str):
        return self.net.part(name)

    def _say(self, name: str, written: str) -> None:
        self.equations.append((self.net.current_part, str(name), written, self.where() if self.where else None))

    def _use(self, operator: str, values: tuple, name: str) -> None:
        self.uses.setdefault((operator, values), []).append(str(name))

    def check(self, seed: int = 0, drives: tuple[float, ...] = (25.0, 50.0, 100.0, 200.0, 400.0)) -> str:
        """Each operator of the circuit, with each set of values it is used with, tested alone on Brian2 (`regime`):
        whether it behaves as its logic, and up to which rate of its inputs. A table, one row per set of values.
        A test in isolation: in the circuit the inputs' rates are what the circuit makes them (`L62_TRACE`)."""
        lines = [f"  {'operator':<8} {'used by':<24} {'values':<44} regime"]
        for (operator, values), names in self.uses.items():
            used = f"{names[0]}{f' +{len(names) - 1}' if len(names) > 1 else ''}"
            shown = ", ".join(f"{k}={v:g}" if isinstance(v, (int, float)) else f"{k}={v}" for k, v in values)
            lines.append(f"  {operator:<8} {used:<24} {shown:<44} {describe_regime(operator, dict(values), seed, drives)}")
        return "\n".join(lines)

    # logic

    def let(self, name: str, expr, w: float | None = None, slow: bool = False, veto: float | None = None,
            tonic: float | None = None, silence: float | None = None, **gate) -> Sig:
        """`name` = the expression, as its motifs (see the module's table). `w`: the weight of an OR's inputs;
        `veto`: the weight of each veto; `gate`: the gate's values (`w_relay`, `w_hold`, ...)."""
        e = _expr(expr)
        marks = {t.kind for t in _terms(e) if isinstance(t, Mark)}
        terms = tuple(t for t in _terms(e) if not isinstance(t, Mark))
        positive = [t for t in terms if not isinstance(t, Not)]
        negative = [p for t in terms if isinstance(t, Not) for p in _pops(t.of)]
        negation = False
        if not positive:  # a NOT or a NOR, alone: the tonic drive against each
            if len(terms) != 1 or self.tonic is None:
                raise ValueError(f"{name}: a NOT alone takes one operand and a tonic input ({e.text()})")
            out = self.relay(name)
            self.sig(self.tonic).excites(out, self.detect["tonic"], role="tonic")
            for p in negative:
                self.sig(p).inhibits(out, self.detect["silence"], role="inputs")
            self._use("not", (("tonic", self.detect["tonic"]), ("silence", self.detect["silence"])), name)
        elif len(positive) == 1:  # an OR (or one signal), vetoed
            if gate:
                raise ValueError(f"{name}: gate values given, but nothing opens it ({e.text()})")
            first = positive[0]
            out = self.relay(name)
            # `tonic & !x`: a NOT written out, with its own weights; its parts are named as a NOT's
            negation = self.tonic is not None and [str(p) for p in _pops(first)] == [str(self.tonic)]
            for p in _pops(first):
                self.sig(p).excites(out, w if w is not None else self.detect["on"],
                                    slow=slow or (isinstance(first, Or) and first.slow),
                                    role="tonic" if negation else "inputs")
        elif len(positive) == 2 and "both" in marks:  # a conjunction by a veto: the left operand relayed, held off
            if gate:                                  # by the silence of the right one (a NOT of it, made here)
                raise ValueError(f"{name}: a conjunction takes `w` and `veto`, not a gate's values; write "
                                 f"`a while b` for a gate ({e.text()})")
            source = _pops(positive[0])
            if len(source) != 1:
                raise ValueError(f"{name}: the left operand of a conjunction is one signal; name an OR first "
                                 f"({e.text()})")
            kept = self.detect  # the NOT of the right operand, with the conjunction's own `tonic` and `silence`
            self.detect = {**kept, **{k: v for k, v in (("tonic", tonic), ("silence", silence)) if v is not None}}
            try:
                off = self.let(f"{name}_off", Not(positive[1]))
            finally:
                self.detect = kept
            out = self.relay(name)
            self.sig(source[0]).excites(out, w if w is not None else AND_W, slow=slow, role="inputs")
            veto = veto if veto is not None else AND_VETO
            self.sig(off).inhibits(out, veto, role="veto")
            self._use("and", (("w", w if w is not None else AND_W), ("veto", veto)), name)
        elif len(positive) == 2:  # a gate: the left operand relayed while the right one fires
            source, opener = (_pops(t) for t in positive)
            if len(source) != 1 or len(opener) != 1:
                raise ValueError(f"{name}: a gate's source and opener are single signals; name an OR first "
                                 f"({e.text()})")
            out = self.sig(self.net.gate(name, source[0], by=opener[0], **gate))
            self._use("gate", tuple(sorted(gate.items())), name)
        else:
            raise ValueError(f"{name}: a chain of gates is written one gate at a time ({e.text()})")
        if negative and positive:
            if veto is None:
                raise ValueError(f"{name}: a veto needs its weight ({e.text()})")
            for p in negative:
                self.sig(p).inhibits(out, veto, role="inputs" if negation else "veto")
        shown = [t for t in terms if not (isinstance(t, Not) and not _pops(t.of))]  # `!any()` of nothing
        self._say(name, And(tuple(shown) + ((GATE,) if "gate" in marks else ())).text())
        return out

    def floor(self, target: str, w: float) -> str:
        """The tonic input against `target`: a floor under a latch's noise, or a bias that only coincidences
        overcome."""
        self._say(target, f"floor {w:g}")
        return self.sig(self.tonic).inhibits(target, w)

    def hold(self, name: str, set: str, reset: str, **latch) -> Sig:
        """A latch: set by `set`, its own reset link from `reset` (`motifs.latch`'s values in `latch`)."""
        out = self.sig(self.net.latch(name, set=set, reset=reset, **latch))
        self._say(name, f"<- {set}  reset {reset}")
        return out

    def until(self, target: str, cond, w: float, name: str | None = None, **gate) -> Sig:
        """An inhibition of `target` by `cond`, apart from a latch's reset link. A condition that is an expression
        is made first, as `let(name, cond, **gate)`."""
        c = _expr(cond)
        source = self.sig(c.pop) if isinstance(c, Ref) else self.let(name, c, **gate)
        source.inhibits(target, w)
        self._say(target, f"until {c.text()}")
        return source

    def balance(self, target: str, source: str, w: float, rate: float, **rule) -> str:
        """An inhibition of `target` by `source` whose weight is learned, toward `rate` (`motifs.balance`)."""
        self._say(target, f"until {source} balanced")
        return self.sig(source).balances(target, w, rate, **rule)

    def rewarded(self, target: str, source: str, gate: str, **rule) -> str:
        """An excitation of `target` by `source` whose weight is learned from the late reward `gate`
        (`motifs.reward`)."""
        self._say(target, f"+= {source} rewarded by {gate}")
        return self.sig(source).is_paid(target, gate, **rule)

    def drive(self, target: str, source: str, w: float, slow: bool = False, facilitate: tuple | None = None,
              depress: tuple | None = None, p: float = 0.5) -> str:
        """`source` excites `target`: an input of an OR written elsewhere, or a relay into a latch's set."""
        self._say(target, f"+= {source}")
        return self.sig(source).excites(target, w, slow=slow, facilitate=facilitate, depress=depress, p=p)

    def bind(self, target: str, source: str, gate: str, w: float, clear: str = "", **synapse) -> str:
        """Synapses from `source` onto `target` written in one go while both and `gate` fire, erased by `clear`
        (`motifs.bind`): a link held in the synapses, read back by `source` firing alone."""
        self._say(target, f"<~ {source} when {gate}" + (f" cleared by {clear}" if clear else ""))
        return self.sig(source).binds(target, w, gate, clear, **synapse)

    # patterns

    def encode(self, xs: list, codes: list, ys: list, w: float) -> None:
        """Each `xs[i]` excites the units of its code among `ys`: a pattern written from a choice."""
        for x, code in zip(xs, codes):
            for u in code:
                self.sig(x).excites(ys[u], w)
        self._say(f"{_stem(ys)}[u]", f"encode({_stem(xs)}, codes)")

    def weights(self, xs: list, values, ys: list, w: float = 1.0) -> list[str]:
        """`xs` onto `ys` by a matrix of weights (units of `xs` x units of `ys`, signed, times `w` mV per spike):
        the units of a list of several populations are its populations (each neuron of one with its row or column),
        those of one population its neurons. A network trained elsewhere (L82's eye). The projections made."""
        import numpy as np

        values = np.asarray(values, dtype=float) * w
        sizes = self.net.sizes()
        rows = [(x, None) for x in xs] if len(xs) > 1 else [(xs[0], u) for u in range(sizes[str(xs[0])])]
        cols = [(y, None) for y in ys] if len(ys) > 1 else [(ys[0], u) for u in range(sizes[str(ys[0])])]
        if values.shape != (len(rows), len(cols)):
            raise ValueError(f"a matrix of {values.shape} from {len(rows)} units onto {len(cols)}")
        made = []
        for x in dict.fromkeys(x for x, _ in rows):
            r = [i for i, (q, _) in enumerate(rows) if q == x]
            for y in dict.fromkeys(y for y, _ in cols):
                c = [j for j, (q, _) in enumerate(cols) if q == y]
                block = values[np.ix_(r, c)]
                if len(r) == 1:  # a population of the list: every neuron of it with its row
                    block = np.repeat(block, sizes[str(x)], axis=0)
                if len(c) == 1:
                    block = np.repeat(block, sizes[str(y)], axis=1)
                made += self.sig(x).weighs(y, block)
        self._say(f"{_stem(ys)}", f"weights({_stem(xs)}, matrix)")
        return made

    def decode(self, xs: list, codes: list, ys: list, w: float, veto: float) -> list[str]:
        """Each `ys[i]` excited by the units of `xs` in its code and inhibited by the others: the one code the
        pattern is, or none. Returns the vetoes (a lesion)."""
        vetoes = []
        for y, code in zip(ys, codes):
            for u, x in enumerate(xs):
                if u in code:
                    self.sig(x).excites(y, w, role="decode")
                else:
                    vetoes.append(self.sig(x).inhibits(y, veto, role="veto"))
        self._say(f"{_stem(ys)}[i]", f"decode({_stem(xs)}, codes)")
        self.decoded += [str(y) for y in ys]
        return vetoes

    def wta(self, name: str, inputs: list, **selector) -> list[Sig]:
        """One of `inputs` (`motifs.selector`)."""
        out = [self.sig(p) for p in self.net.selector(name, inputs, **selector)]
        self._say(f"{name}[k]", f"wta({_stem(inputs)})")
        return out

    def ring(self, name: str, holds: list[float], start: str, stop: str, **values) -> list[Sig]:
        """Phases that follow one another in a ring by themselves (`motifs.phase_ring`)."""
        out = [self.sig(p) for p in self.net.phase_ring(name, holds, start, stop, **values).phases]
        self._say(f"{name}[k]", f"ring of {len(holds)} phases, started by {start}, stopped by {stop}")
        return out

    def register(self, name: str, count: int, **values) -> tuple[list[Sig], list[Sig]]:
        """One item of `count`, held by self-excitation and competition (`motifs.written_register`), written through
        relays `{name}_in_{k}`. Returns (items, relays)."""
        relays = self.relays(f"{name}_in", count)
        items = [self.sig(p) for p in self.net.written_register(name, relays, **values).items]
        self._say(f"{name}[k]", f"register <- {name}_in[k]")
        return items, relays

    # the view

    def view(self) -> str:
        """What was written, as equations, block by block, copies made in a loop folded into one line
        (`viewer.fold.view`)."""
        from ..viewer.fold import view

        return view(self)

    def origin_view(self) -> str:
        """Each line of the file, with the populations it made (`viewer.fold.origin_view`)."""
        from ..viewer.fold import origin_view

        return origin_view(self)


SHUT = 2.0  # Hz: an output below this rate counts as silent in `regime`


def regime(operator: str, values: dict, seed: int = 0, drives: tuple[float, ...] = (25.0, 50.0, 100.0, 200.0, 400.0),
           ms: float = 300.0) -> list[tuple[float, float, float]]:
    """An operator alone on Brian2, its input driven at each of `drives` (mV; 25 is an input's usual drive, about
    47 Hz): rows (input's rate, output's rate while it should be silent, output's rate while it should fire), each
    over the last two thirds of `ms`.

    - "gate" (`values` as `Net.gate` takes them): the source driven, the opener off, then on.
    - "and" (`w`, `veto`: a conjunction by a veto): the left operand driven, the right one off, then on.
    - "not" (`tonic`, `silence`): the input driven (the output should stop), then off (it should fire).
    """
    from ...config import LIFConfig
    from ...sim.brian import Bench

    net = Net(LIFConfig())
    L = Logic(net, detect={"on": 8.0, **values} if operator == "not" else {"on": 8.0, "tonic": 12.0, "silence": 8.0})
    L.tonic = L.source("tonic")
    a, b = L.source("a"), L.source("b")
    if operator == "gate":
        L.let("y", a & b, **values)
    elif operator == "and":
        L.let("y", _expr(a) & BOTH & b, **values)
    elif operator == "not":
        L.let("y", ~a)
    else:
        raise ValueError(f"no regime for {operator!r}")
    bench = Bench(net.circuit(), net.c, seed=seed)
    bench.set("tonic", True)

    def window(on: dict[str, float]) -> tuple[float, float]:
        for name in ("a", "b"):
            bench.set(name, name in on, on.get(name, 0.0))
        start = bench.t
        bench.run(ms)
        return bench.rate("a", start + ms / 3, start + ms), bench.rate("y", start + ms / 3, start + ms)

    rows = []
    for drive in drives:
        rate, silent = window({"a": drive})
        firing = window({"a": drive, "b": 25.0})[1] if operator in ("gate", "and") else window({})[1]
        rows.append((float(rate), float(silent), float(firing)))
    return rows


def describe_regime(operator: str, values: dict, seed: int = 0,
                    drives: tuple[float, ...] = (25.0, 50.0, 100.0, 200.0, 400.0)) -> str:
    """`regime` in words: for a gate, up to which rate of its source it stays shut, and what it relays; for a NOT,
    its rate alone and from which rate of its input it stops."""
    rows = regime(operator, values, seed, drives)
    shut = [rate for rate, silent, _ in rows if silent < SHUT]
    leaks = [(rate, silent) for rate, silent, _ in rows if silent >= SHUT]
    if operator in ("gate", "and"):
        held = f"shut up to {max(shut):.0f} Hz of its source" if shut and rows[0][1] < SHUT else "leaks at once"
        leak = f", leaks {leaks[0][1]:.0f} Hz at {leaks[0][0]:.0f} Hz" if leaks else ""
        return f"{held}{leak}; open, relays {rows[0][2]:.0f} Hz from {rows[0][0]:.0f} Hz"
    stops = f"silenced from {min(shut):.0f} Hz of its input" if shut else "never silenced"
    return f"{rows[0][2]:.0f} Hz alone, {stops}" + (f" (leaks {leaks[0][1]:.0f} Hz at {leaks[0][0]:.0f} Hz)"
                                                     if leaks else "")


def _stem(xs) -> str:
    """The common name of a list of populations (`f_0`, `f_1`, ... -> `f`)."""
    names = {re.sub(r"_\d+(?=_|$)", "", str(x)) for x in xs}
    return names.pop() if len(names) == 1 else "[" + ", ".join(sorted(names)) + "]"
