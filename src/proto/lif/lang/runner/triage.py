"""Failure triage: for each question of a run that failed, where it broke, and per condition how often each cause.

A protocol declares its questions and the causes it knows (`docs/netlang.md`, "Triage"):

    judge "before", "past"                  # the read kinds whose failure fails a question (all, unless given)

    def ask_goal(...):
        question "d" + str(d)               # a question starts: what follows, to the next one, is its own
        ...
        read answer at onset of found over WINDOW above 20 as kind expect goal
        expect current fires over 150 cause "the walk did not start"      # an expectation that names a cause
        cause "gave up" if onset(dead) over WINDOW                        # a cause: true (or a time) when it applies

A cause's condition is Python, evaluated once the run is over, on its spikes (`rate`, `rates`, `top`, `onset`,
`first`, `sequence`, `stored_map`, `window` below, over the cause's window unless given), with the protocol's names and the
values the schedule's variables had when the line ran. It gives False (no), True (yes, at the window's end), a time
(ms), a text (the detail, at the window's end) or both, `(time, "detail")`. An expectation that failed is a cause
too, its text the cause or else the statement, at the time it went wrong (a `silent` one when its population first
fired, `fires` and `holds` at the end of their window). Each failed question is put down to its first cause in
time (ties: the first written); the others found are listed after it. Causes and expectations from before the first
question (the tour) belong to each question of the seed.

A question fails when one of its reads (or scores) of a judged kind did not give what it expected. Without
`question` statements, each read is a question, with what came between it and the read before.

    .venv\\Scripts\\python -m proto.lif.lang triage --from results/rows/L92_2026-12-13_021500.json   # a run's rows, no run
    .venv\\Scripts\\python -m proto.lif.lang triage L65 --gpu 2 --only tokens                     # run, then the same

`run` prints the histogram under each condition and keeps the rows (`runner.rows`); `triage` also prints a line per
failed question (`--ok`: per question), from the rows a run kept (`--from`) or from a run of its own.

A failed question with no cause of its own is put down to what went wrong before it in its seed, if anything did:
the first question with a cause, or that failed, since the last question of the same kind (kinds that differ by their
last number are one: "solved 3" looks back to "solved 2"). It is shown as `earlier: ...`: what came before, which need
not be the reason.
"""

from __future__ import annotations

import ast
import copy as _copy
import re
from collections import Counter

import numpy as np

_now: dict = {"bench": None, "window": (0.0, 0.0), "populations": {}}  # the run and the cause being evaluated

LIT, FULL = 30.0, 150.0  # Hz: a stored unit lit (read as one) at or above LIT, half lit under FULL. On L65's map on
# lib/map, stored units are under 5 Hz or over 200; the few between (L67: 45 to 140) are read as lit by the walk


# ---- what a cause's condition reads (each over the cause's window unless t0, t1 are given)

def _window(t0, t1):
    w0, w1 = _now["window"]
    return (w0 if t0 is None else t0), (w1 if t1 is None else t1)


def _names(x) -> list[str]:
    from .protocol import _members

    return _members(_now["bench"], str(x), _now["populations"])


def rates(x, t0=None, t1=None) -> list[float]:
    """The rate (Hz) of each population `x` stands for (a population, a stem's in order, a pattern's)."""
    t0, t1 = _window(t0, t1)
    return [_now["bench"].rate(n, t0, t1) for n in _names(x)] if t1 > t0 else [0.0 for _ in _names(x)]


def rate(x, t0=None, t1=None) -> float:
    """The highest rate (Hz) of the populations `x` stands for."""
    return max(rates(x, t0, t1))


def top(x, above=20.0, t0=None, t1=None):
    """The index of the most active of a stem's populations (`answer`: 3 for answer_3), or None under `above` Hz."""
    r = rates(x, t0, t1)
    return int(np.argmax(r)) if max(r) > above else None


def onset(x, t0=None, t1=None):
    """The first time one of `x`'s populations holds (50 Hz over 100 ms, as `wait until`), or None."""
    from .protocol import _onset

    t0, t1 = _window(t0, t1)
    times = [t for n in _names(x) if (t := _onset(_now["bench"], n, t0, t1)) is not None]
    return min(times) if times else None


def first(x, above=10.0, t0=None, t1=None):
    """The start of the first 50 ms where one of `x`'s populations fires over `above` Hz, or None."""
    from .protocol import _first_above

    t0, t1 = _window(t0, t1)
    times = [t for n in _names(x) if (t := _first_above(_now["bench"], n, t0, t1, above)) is not None]
    return min(times) if times else None


def sequence(x, above=50.0, t0=None, t1=None, bin=50.0) -> list[tuple[float, int]]:
    """The populations of a stem that held in turn: (start, index) each time the most active over `above` Hz, by
    bins of `bin` ms, changes (`current`: the tokens the walk went through)."""
    t0, t1 = _window(t0, t1)
    names = _names(x)
    edges = np.append(np.arange(t0, t1 - 1e-6, bin), t1)
    if len(edges) < 2:
        return []
    bench = _now["bench"]
    r = np.array([np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / (np.diff(edges) / 1000)
                  for n in names])
    out, last = [], None
    for b in range(r.shape[1]):
        k = int(np.argmax(r[:, b]))
        k = k if r[k, b] > above else None
        if k is not None and k != last:
            out.append((float(edges[b]), k))
        last = k if k is not None else last
    return out


class StoredMap:
    """Tokens holding a pattern each and storing bound links (`lib/map/bound_links`), decoded from the rates of their
    stored units: each token's object, and the token each key reads from it, as the walk would read them."""

    def __init__(self, units, links, keys, ids, codes, lit=LIT, full=FULL):
        self.keys, self.ids, self.codes, self.lit, self.full = keys, ids, codes, lit, full
        self.units, self.links = units, links  # [token][unit] and [token][link unit], Hz
        self.objects = [self._object(u) for u in units]
        self.reads = [[self._read(k, r) for r in range(len(keys))] for k in range(len(units))]

    def _object(self, u):
        lit = {i for i, hz in enumerate(u) if hz >= self.lit}
        found = [o for o, code in enumerate(self.codes) if set(code) == lit]
        return found[0] if found else None

    def _read(self, k, r):
        """(token read or None, the identities that got all their units, the best partial: (token, units lit,
        of which half lit))."""
        key, link = self.keys[r], self.links[k]
        hz = [link[key[u]] for u in range(len(key))]  # identity unit u is stored at link unit key[u]
        whole = [q for q, ident in enumerate(self.ids) if all(hz[u] >= self.lit for u in ident)]
        partial = max(((q, sum(hz[u] >= self.lit for u in ident), sum(self.lit <= hz[u] < self.full for u in ident))
                       for q, ident in enumerate(self.ids)), key=lambda p: (p[1], -p[2]))
        return (whole[0] if len(whole) == 1 else None), whole, partial

    def linked(self, k, r):
        """The token key `r` reads from token `k`, or None."""
        return self.reads[k][r][0]

    def describe(self, k, r) -> str:
        read, whole, (q, lit, half) = self.reads[k][r]
        if read is not None:
            return f"token {k} key {r} -> token {read}"
        if len(whole) > 1:
            return f"token {k} key {r} reads {len(whole)} tokens ({', '.join(map(str, whole))})"
        n = len(self.ids[q])
        return (f"token {k} key {r}: token {q} half written ({lit} of {n} units lit"
                + (f", {half} of them half lit" if half else "") + ")") if lit else f"token {k} key {r}: nothing"

    def way(self, start, goal, excluded=()) -> list[int] | None:
        """The tokens from `start` to the first token holding object `goal`, by links read whole (breadth first), or
        None; `excluded`: tokens not to go through."""
        if start is None:
            return None
        before, todo = {start: None}, [start]
        while todo:
            k = todo.pop(0)
            if self.objects[k] == goal:
                path = [k]
                while before[path[-1]] is not None:
                    path.append(before[path[-1]])
                return path[::-1]
            for r in range(len(self.keys)):
                q = self.linked(k, r)
                if q is not None and q not in before and q not in excluded and q < len(self.units):
                    before[q] = k
                    todo.append(q)
        return None

    def reachable(self, start) -> list[int]:
        seen, todo = {start}, [start]
        while todo:
            k = todo.pop()
            for r in range(len(self.keys)):
                q = self.linked(k, r)
                if q is not None and q not in seen and q < len(self.units):
                    seen.add(q)
                    todo.append(q)
        return sorted(seen)

    def broken(self, tokens) -> list[str]:
        """Each link of these tokens that a key does not read whole (and does not read as nothing)."""
        out = []
        for k in tokens:
            for r in range(len(self.keys)):
                read, whole, (q, lit, half) = self.reads[k][r]
                if read is None and (whole or lit >= 2):
                    out.append(self.describe(k, r))
        return out


def stored_map(keys, ids, codes, tokens, unit="unit", link="link", lit=LIT, full=FULL, t0=None, t1=None):
    """The map the tokens store (`StoredMap`), from the rates of `unit_k_u` and `link_k_j` over the window: `tokens`
    is how many there are, `keys` the permutations of the relations, `ids` the tokens' identities, `codes` the
    objects' patterns (a library's `KEY`, `IDS`, `CODES`)."""
    units = [rates(f"{unit}_{k}", t0, t1) for k in range(tokens)]
    links = [rates(f"{link}_{k}", t0, t1) for k in range(tokens)]
    return StoredMap(units, links, keys, ids, codes, lit, full)


def window() -> tuple[float, float]:
    """The cause's window (ms): from its `over` before the line, or from the question's start, to the line."""
    return _now["window"]


HELPERS = {"window": window, "rate": rate, "rates": rates, "top": top, "onset": onset, "first": first, "sequence": sequence,
           "stored_map": stored_map}


# ---- the causes of a run's questions

def snapshot(env: dict) -> dict:
    """The schedule's variables as the line saw them: lists and dicts copied (a list grown later is not seen)."""
    return {k: (_copy.copy(v) if isinstance(v, (list, dict, set)) else v) for k, v in env.items()
            if not k.startswith("__")}


def evaluate(cause: dict, bench, populations: dict):
    """A cause's condition on a run: None, or (time, detail)."""
    from .protocol import FUNCTIONS, _Names

    scope, env = cause["scope"], cause["env"]
    tree = ast.parse(cause["expr"], mode="eval")
    known = set(scope) | set(env) | FUNCTIONS | set(HELPERS) | {"np"}
    code = compile(ast.fix_missing_locations(_Names(known).visit(tree)), f"<cause line {cause['line']}>", "eval")
    _now.update(bench=bench, window=cause["window"], populations=populations)
    try:
        got = eval(code, scope, dict(env))
    except Exception as e:  # a condition that fails is shown, not hidden: the triage must be trusted
        return cause["window"][1], f"(condition failed: {type(e).__name__}: {e})"
    finally:
        _now["bench"] = None
    end = cause["window"][1]
    if isinstance(got, np.bool_):
        got = bool(got)
    if got is None or got is False or (isinstance(got, (int, float, np.number)) and not isinstance(got, bool)
                                       and np.isnan(got)):
        return None
    if got is True:
        return end, ""
    if isinstance(got, str):
        return end, got
    if isinstance(got, tuple):
        t, detail = got
        return (end if t is None else float(t)), str(detail)
    if isinstance(got, (int, float, np.number)):
        return float(got), ""
    return (end, str(got)) if got else None


def _fault_time(e: dict) -> float:
    """When a failed expectation went wrong: a `silent` one when its population first fired, else its window's end."""
    if e["how"] == "silent" and (m := re.search(r" from (\d+) ms", e["detail"])):
        return float(m.group(1))
    return float(e["window"][1])


def questions(spec, bench, info: dict, results: list, checked: list) -> list[dict]:
    """Each question of a run: its label, kind, whether it failed, the judged reads that went wrong ([kind, expected,
    got]), and its causes in order of time ({"cause", "time", "detail"}), the first where it broke."""
    reads = info["reads"]
    judged = set(spec.judged) if spec.judged else None
    found = []  # (q, seq, time, order, cause, detail)
    for order, (e, c) in enumerate(zip(info.get("expects", []), checked)):
        if not c["ok"]:
            text = e.get("cause") or f"line {e['line']}: {e['text']}"
            found.append((e.get("q", 0), e.get("seq", 0), _fault_time(c), order, text, c["detail"]))
    for order, cause in enumerate(info.get("causes", []), len(found) + 1000):
        got = evaluate(cause, bench, spec.populations)
        if got is not None:
            found.append((cause["q"], cause["seq"], got[0], order, cause["text"], got[1]))
    asked = [q for q in info.get("questions", [])]
    if asked:  # by `question`: each read, expectation and cause to the question it followed
        groups = {i + 1: {"label": q["label"], "reads": [], "causes": [], "span": [q["t"], q["t"]]}
                  for i, q in enumerate(asked)}
        for i, q in enumerate(asked[1:], 1):
            groups[i]["span"][1] = q["t"]  # to the next question; the last, to the last thing it reads
        for read, result in zip(reads, results):
            if read.get("q", 0) in groups:
                groups[read["q"]]["reads"].append(result)
        for record in [*reads, *info.get("expects", []), *info.get("causes", [])]:
            if record.get("q", 0) == len(asked) and "window" in record:
                groups[len(asked)]["span"][1] = max(groups[len(asked)]["span"][1], record["window"][1])
        before = [f for f in found if f[0] == 0]
        for f in found:
            if f[0] in groups:
                groups[f[0]]["causes"].append(f)
    else:  # each read a question, with what came between it and the one before
        seqs = [read.get("seq", 0) for read in reads]
        ends = [read["window"][1] if "window" in read else None for read in reads]
        groups = {i: {"label": result[3], "reads": [result], "causes": [],
                      "span": [next((e for e in reversed(ends[:i]) if e is not None), 0.0), ends[i]]}
                  for i, result in enumerate(results)}
        before = []
        for f in found:
            later = [i for i, s in enumerate(seqs) if s > f[1]]
            if groups:
                groups[later[0] if later else len(seqs) - 1]["causes"].append(f)
    out = []
    for g in groups.values():
        mine = [r for r in g["reads"] if judged is None or r[0] in judged]
        wrong = [[kind, expected, got] for kind, expected, got, _ in mine if got != expected]
        causes = sorted(before + g["causes"], key=lambda f: (f[2], f[3]))
        label = g["label"]
        out.append({"label": None if label is None else str(label), "kind": mine[0][0] if mine else None,
                    "failed": bool(wrong), "wrong": wrong,
                    "causes": [{"cause": f[4], "time": round(f[2]), "detail": f[5]} for f in causes],
                    "window": None if g["span"][1] is None else [round(g["span"][0]), round(g["span"][1])]})
    return out


# ---- the report

UNEXPLAINED = "(no cause found)"


def _wrong(q: dict) -> str:
    """What a question's judged reads gave, where they went wrong: `pick: 5, not 12`."""
    return "; ".join(f"{kind}: {'nothing' if got is None else got}, not {'nothing' if expected is None else expected}"
                     for kind, expected, got in q.get("wrong", []))


def earlier(qs: list[dict], i: int) -> dict | None:
    """What went wrong before a seed's question `i`: the first question with a cause, or that failed, since the last of
    the same kind (but for its last number), or None."""
    def stem(q):
        return re.sub(r"\s*\d+$", "", q["kind"]) if q["kind"] else None

    first = 0
    if stem(qs[i]) is not None:
        first = next((j + 1 for j in range(i - 1, -1, -1) if stem(qs[j]) == stem(qs[i])), 0)
    return next((q for q in qs[first:i] if q["causes"] or q["failed"]), None)


def reason(qs: list[dict], i: int) -> str:
    """What a seed's failed question `i` is counted under: its first cause, else what went wrong earlier, else none."""
    if qs[i]["causes"]:
        return qs[i]["causes"][0]["cause"]
    q = earlier(qs, i)
    if q is None:
        return UNEXPLAINED
    return "earlier: " + (q["causes"][0]["cause"] if q["causes"] else f"{q['kind']} wrong")


def histogram(rows: list[dict], seeds: list[int], width: int = 46) -> list[str]:
    """A condition's failed questions by their first cause: how many, by kind, and on how many questions that did
    not fail the same cause was seen (a cause seen as often on successes explains little); then the seeds that hold a
    failed question, with how many."""
    qs = [q for row in rows for q in row.get("questions", [])]
    if not qs:
        return []
    failed = [q for q in qs if q["failed"]]
    reasons = [(q, reason(row["questions"], i)) for row in rows for i, q in enumerate(row.get("questions", []))
               if q["failed"]]
    first = Counter(why for _, why in reasons)
    kinds = sorted({q["kind"] for q in failed if q["kind"] is not None})
    on_ok = Counter(c for q in qs if not q["failed"] for c in {c["cause"] for c in q["causes"]})
    out = [f"    triage: {len(failed)} of {len(qs)} questions failed" + (", first cause of each:" if failed else "")]
    for cause, n in first.most_common():
        by = Counter(q["kind"] for q, why in reasons if why == cause)
        split = ", ".join(f"{k} {by[k]}" for k in kinds if by[k]) if len(kinds) > 1 else ""
        also = f"; seen on {on_ok[cause]} that did not fail" if on_ok.get(cause) else ""
        out.append(f"      {n:4d}  {_cut(cause, width):<{width}}  {split}{also}")
    seen = Counter(c for q in failed if q["causes"]
                   for c in {c["cause"] for c in q["causes"][1:]} - {q["causes"][0]["cause"]})
    if seen:
        out.append("      also found after the first: " + ", ".join(f"{c} {n}" for c, n in seen.most_common(6)))
    if failed:
        of = [(seed, sum(q["failed"] for q in row.get("questions", []))) for seed, row in zip(seeds, rows)]
        out.append("      on seeds " + ", ".join(f"{seed} ({n})" if n > 1 else f"{seed}" for seed, n in of if n))
    return out


def lines(rows: list[dict], seeds: list[int], every: bool = False, again: str | None = None) -> list[str]:
    """A line per failed question (`every`: per question): seed, label, kind, its causes in order of time. With
    `again` (a `timeline` command for the folder and the condition), under each failed question the command that
    runs its seed again alone, every population recorded, to the end of the question, and shows its window: a run
    is the same to the bit, so the trace is the failed question's own."""
    out = []
    for seed, row in zip(seeds, rows):
        qs = row.get("questions", [])
        for i, q in enumerate(qs):
            if not (q["failed"] or every):
                continue
            head = f"      seed {seed:<4} {q['label'] or '':<6} {q['kind'] or '':<8} {'FAIL' if q['failed'] else 'ok  '}"
            gave = f" ({_wrong(q)})" if q.get("wrong") else ""
            if not q["causes"]:
                before = earlier(qs, i) if q["failed"] else None
                text = reason(qs, i) + (f", question {before['label']}" if before and before["label"] else "")
                out.append(head + "  " + (text + gave if q["failed"] else ""))
                continue
            for n, c in enumerate(q["causes"]):
                text = f"{c['cause']} at {c['time']} ms" + (f": {c['detail']}" if c["detail"] else "")
                out.append((head + "  " if n == 0 else " " * len(head) + "  then ") + text + (gave if n == 0 else ""))
        for q in qs if again else []:
            if q["failed"] and q.get("window") and q["window"][1] > q["window"][0]:  # none lasts nothing: a tally
                out.append(f"        again, seed {seed} {q['label'] or ''}: {again} --seed {seed} "
                           f"--window {q['window'][0]}:{q['window'][1]}")
    return out


def timeline_of(folder: str) -> str:
    """`lines`' command that runs a failed question's seed again (a `timeline`), but for the condition."""
    return rf'.venv\Scripts\python -m proto.lif.lang timeline {folder} --condition "{{condition}}" --gpu'


def _cut(text: str, width: int) -> str:
    return text if len(text) <= width else text[:width - 3] + "..."


def main(argv: list[str] | None = None) -> None:
    """`python -m proto.lif.lang triage FOLDER [--gpu] [--only C] [--all] [--ok] [--save F]`, or `--from F [--only C] [--ok]`."""
    import argparse
    import os
    from pathlib import Path

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang triage")
    parser.add_argument("folder", nargs="?")
    parser.add_argument("--gpu", default=None, nargs="?", const="auto")
    parser.add_argument("--only", default=None, help="conditions, comma-separated")
    parser.add_argument("--report", action="store_true", help="allow the report seeds (100 to 139); refused without it")
    parser.add_argument("--all", action="store_true", help="the protocol's extra conditions too")
    parser.add_argument("--ok", action="store_true", help="a line per question, not only those that failed")
    parser.add_argument("--save", default=None, help="the file of the rows, for --from (by default one in results/rows/)")
    parser.add_argument("--from", dest="source", default=None, help="print the triage of the rows a run kept, without a run")
    args = parser.parse_args(argv)
    from .rows import Rows, load

    if args.source:
        saved = load(args.source)
        print(saved["header"] + "\n")
        if saved.get("commit"):
            print(f"  {saved['date']}, commit {saved['commit']}"
                  + (f" and {len(saved['changed'])} files not committed ({', '.join(saved['changed'][:4])})"
                     if saved["changed"] else "") + f"\n  {saved['circuits']}\n")
        for condition, rows in saved["rows"].items():
            if args.only and condition not in args.only.split(","):
                continue
            seeds = [row["seed"] for row in rows]
            print(f"  {condition}" + (f" ({len(rows)} of {len(saved['seeds'])} seeds)"
                                      if len(rows) < len(saved["seeds"]) else ""))
            again = saved["again"].format(condition=condition) if saved.get("again") else None
            print("\n".join(histogram(rows, seeds) + lines(rows, seeds, args.ok, again)))
        return
    if not args.folder:
        parser.error("a folder to run, or --from the rows of a run")
    from ..experiments.ids import label
    from ..viewer.page import resolve
    from .protocol import experiment

    again = timeline_of(args.folder)
    args.folder = str(resolve(args.folder))
    e = experiment(args.folder)
    for key, value in (("GPU", args.gpu), ("ONLY", args.only), ("ALL", "1" if args.all else None)):
        if value is not None:
            os.environ[f"{e.name}_{key}"] = value
    from .run import asked_for

    asked_for(e.seeds, args.report)
    seeds = list(e.seeds)
    header = f"{label(Path(args.folder))}: {len(seeds)} seeds ({min(seeds)} to {max(seeds)}), {Path(args.folder).as_posix()}"

    keep = Rows(e.name, header, seeds, e.keys, again, args.save)

    def after(condition, rows):
        print("\n".join(histogram(rows, seeds) + lines(rows, seeds, args.ok, again.format(condition=condition))),
              flush=True)

    e.main(header, width=12, after=after, keep=keep)
    print(f"\nrows kept: {keep.shown()}")
