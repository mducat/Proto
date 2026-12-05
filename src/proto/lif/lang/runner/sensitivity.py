"""Which knobs of a circuit matter: each `?NAME` of its values files moved by ±20 %, one at a time, against the values
as written (`sensitivity`); then the knobs that matter searched two at a time (`pairs`).

    .venv\\Scripts\\python -m proto.lif.lang sensitivity L65 --gpu 2
    .venv\\Scripts\\python -m proto.lif.lang pairs L65 --gpu 2 --top 3

`sensitivity` finds every knob the values files read (`x ?NAME`; a set's knob, `{...} ?NAME`, by each of its numbers:
`L53_LATCH.w_set`), moves each number by `--step` (0.2) down and up, and runs each setting and the base on the same
seeds (the search seeds), as `tune` does: each judged on its paired difference with the base, seed by seed, over
2 standard errors or noise (`runner.tune`, `docs/design/tuning.md`). The knobs are ranked by the larger of their two
differences in standard errors: what the objective feels, first. A knob the circuit does not read (the same
fingerprint as the base, both ways) is listed apart and costs no run. Each knob's shape: `flat` (noise both ways),
`slope` (a gain one way: the value as written is not the best of the three), `peak` (a loss both ways: a local
optimum along that knob), `edge` (a loss one way only).

`pairs` takes the knobs that matter (over 2 standard errors one way at least; the `--top` first, 3 by default, or
`--pair A,B` given) and runs each pair on the grid {-step, 0, +step}², the axes from `sensitivity` (kept), the four
corners new. For each corner: its difference with the base, and the interaction, the corner's difference less the
sum of its two axes', seed by seed: a knob that only gains with another moved too, which one knob at a time cannot
find (L65's search stalled so, `docs/design/tuning.md`). A corner over 2 standard errors is printed with the `tune`
line that confirms it on the validation seeds.

Every job is kept in `results/tuning/<folder>.jsonl` with `tune`'s keys: a setting run by one is not run again by
the other. `--dry` prints the knobs, their settings and what is left to run. Cost: a knob is two settings (with
twenty knobs, forty), each the search seeds times the conditions; a pair four more.
"""

from __future__ import annotations

import argparse
import itertools
import os
from pathlib import Path

import numpy as np

from . import tune
from .tune import Z, name_of, paired, verdict

STEP = 0.2
INTEGER_KEYS = {"size", "hold_size"}


# the knobs


def knobs(folder: Path, condition: str | None = None) -> dict[str, object]:
    """Every `?NAME` the folder's values files read (its `use`s too), with its value as written: a number or a set
    (`{key: value}`), in the order they are read. The environment is not read."""
    from ..compiler.compile import _values
    from ..compiler import values as values_module

    found: dict[str, object] = {}

    def record(value, name):
        found.setdefault(name, dict(value) if isinstance(value, dict) else value)
        return value

    saved = values_module._override
    values_module._override = record  # `read_values` takes it as the scope's `_override`
    try:
        _values(Path(folder), condition)
    finally:
        values_module._override = saved
    return found


def _number(v: float) -> str:
    return f"{v:.4g}"


def moves(found: dict[str, object], step: float = STEP, only: str | None = None) -> list[tuple[str, dict, dict]]:
    """Each number a knob gives, moved down and up: (label, setting down, setting up); `L53_LATCH.w_set` for a set's
    key (the override `key=value`). A zero, a size or a value not a number is not moved. `only`: a regular expression
    on the labels."""
    import re

    out = []
    for name, value in found.items():
        if isinstance(value, dict):
            items = [(f"{name}.{k}", k, v) for k, v in value.items()
                     if isinstance(v, (int, float)) and not isinstance(v, bool) and k not in INTEGER_KEYS]
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            items = [(name, None, value)]
        else:
            items = []
        for label, key, v in items:
            if v == 0 or (only and not re.search(only, label)):
                continue
            down, up = v * (1 - step), v * (1 + step)
            if key is None:
                out.append((label, {name: _number(down)}, {name: _number(up)}))
            else:
                out.append((label, {name: f"{key}={_number(down)}"}, {name: f"{key}={_number(up)}"}))
    return out


# describing many settings: a compile each (20 s for L65), in parallel processes, kept by what they were compiled from


ROOT = Path(__file__).resolve().parents[5]


def source_print(folder: Path) -> str:
    """A hash of everything a circuit's compilation reads: the folder's `circuit.*`, the libraries and the pinned
    copies, and the simulator's code (`src/proto/lif`). A description kept under another print is not used."""
    import hashlib

    h = hashlib.sha256()
    files = sorted(Path(folder).glob("circuit.*"))
    for where in (ROOT / "experiments" / "lib", ROOT / "experiments" / ".pins"):
        files += sorted(where.rglob("circuit.*"))
    files += sorted((ROOT / "src" / "proto" / "lif").rglob("*.py")) + sorted((ROOT / "src" / "proto").glob("*.py"))
    for f in files:
        if "__pycache__" in f.parts:
            continue
        h.update(f.as_posix().encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


def _describe_one(job) -> dict:
    folder, setting, conditions = job
    from ...circuit import fingerprint
    from ..compiler.compile import build

    saved = {k: os.environ.get(k) for k in setting}
    os.environ.update(setting)
    try:
        prints = {}
        for condition in conditions:
            c, circuit = build(folder)(condition)
            prints[condition] = fingerprint(circuit, c)
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    return {"prints": prints}


def describe(folder: str, settings: list[dict[str, str]], conditions: list[str]) -> list[dict]:
    """Each setting's circuit prints, per condition (`tune`'s description): from `results/tuning/<folder>.prints.jsonl`
    where compiled before from the same sources (`source_print`), else compiled in parallel processes and kept."""
    import json

    from ....parallel import parallel_map

    store = tune.STORE / f"{Path(folder).name}.prints.jsonl"
    source = source_print(Path(folder))
    kept = {}
    if store.is_file():
        for line in store.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["source"] == source:
                    kept[json.dumps(r["knobs"], sort_keys=True), r["condition"]] = r["print"]

    def key(setting, condition):
        return json.dumps(setting, sort_keys=True), condition

    todo = [s for s in {json.dumps(s, sort_keys=True): s for s in settings}.values()
            if any(key(s, c) not in kept for c in conditions)]
    if todo:
        print(f"  compiling {len(todo)} settings ...", flush=True)
        got = parallel_map(_describe_one, [(folder, s, conditions) for s in todo])
        tune.STORE.mkdir(parents=True, exist_ok=True)
        with store.open("a", encoding="utf-8") as f:
            for s, d in zip(todo, got):
                for c in conditions:
                    kept[key(s, c)] = d["prints"][c]
                    f.write(json.dumps({"source": source, "knobs": s, "condition": c, "print": d["prints"][c]}) + "\n")
    return [{"prints": {c: kept[key(s, c)] for c in conditions}} for s in settings]


# what a run says


def shape(down: str, up: str) -> str:
    """A knob's shape from its two verdicts against the base."""
    if "gain" in (down, up):
        return "slope"
    if down == "loss" and up == "loss":
        return "peak"
    if "loss" in (down, up):
        return "edge"
    return "flat"


def ranked(rows: list[tuple]) -> list[tuple]:
    """The knobs, the one the objective feels most first: by the larger |difference| / error of the two moves."""
    def strength(row):
        zs = [abs(d) / se for d, se in (row[1], row[2]) if not np.isnan(d) and not np.isnan(se) and se > 0]
        zs += [np.inf for d, se in (row[1], row[2]) if se == 0 and d != 0]
        return max(zs, default=0.0)

    return sorted(rows, key=strength, reverse=True)


def interaction(base, a, b, ab) -> tuple[float, float, int]:
    """The corner's difference with the base less the sum of its axes', seed by seed: (mean, error, seeds)."""
    base, a, b, ab = (np.asarray(x, float) for x in (base, a, b, ab))
    return paired(np.zeros_like(base), (ab - base) - (a - base) - (b - base))


# the commands


def _common(parser):
    parser.add_argument("folder")
    parser.add_argument("--step", type=float, default=STEP, help="the move, a share of the value (0.2)")
    parser.add_argument("--knob", default=None, help="only the knobs whose label matches (a regular expression)")
    parser.add_argument("--condition", default=None, help="conditions, comma-separated (the protocol's first)")
    parser.add_argument("--objective", default=None, help="measure, condition:measure, or a sum or difference")
    parser.add_argument("--seeds", default="search", help="search (0 to 11), validation (12 to 19), a:b, or a list")
    parser.add_argument("--gpu", default=None, help="copies at a time on the GPU; Brian2 without")
    parser.add_argument("--z", type=float, default=Z, help="standard errors a difference must pass (2)")
    parser.add_argument("--dry", action="store_true", help="print the settings and what is left to run")


class Session:
    """A folder's knobs, conditions, objective and store, and the settings run so far."""

    def __init__(self, args):
        from ..viewer.page import resolve

        self.args = args
        self.folder = resolve(args.folder)
        self.seeds = tune.seeds_of(args.seeds)
        self.protocol = tune.protocol_print(self.folder)
        self.store = tune.STORE / f"{self.folder.name}.jsonl"
        self.known = tune.load(self.store)
        first = tune._call(str(self.folder), {}, [], [], None, True)
        self.conditions = args.condition.split(",") if args.condition else first["conditions"][:1]
        self.keys = first["keys"]
        self.terms = tune.objective_terms(args.objective or self.keys[0], self.conditions, self.keys)
        self.found = knobs(self.folder, self.conditions[0])
        self.moves = moves(self.found, args.step, args.knob)
        self.base_print = describe(str(self.folder), [{}], self.conditions)[0]

    def rows(self, settings: list[dict]) -> list[dict]:
        """Each setting's measures, run where missing (`tune.gather`); one description per setting, in this
        process. A setting with the base's circuit is the base's rows."""
        described = describe(str(self.folder), settings, self.conditions)
        same = [d["prints"] == self.base_print["prints"] for d in described]
        todo = [(s, d) for s, d, x in zip(settings, described, same) if not x]
        got = tune.gather(self.folder, [{}] + [s for s, _ in todo], [self.base_print] + [d for _, d in todo],
                          self.conditions, self.seeds, self.args.gpu, self.protocol, self.store, self.known,
                          self.args.dry)
        if self.args.dry:
            return None
        base, mine = got[0], iter(got[1:])
        return [base if x else next(mine) for x in same], same

    def objective(self, rows: dict) -> list[float]:
        return tune.objective(rows, self.terms, self.seeds)


def sensitivity(args) -> tuple[Session, list[tuple]]:
    """The knobs' table rows: (label, (diff, se) down, (diff, se) up, verdicts, shape, read), ranked."""
    s = Session(args)
    settings = [{}] + [m for _, down, up in s.moves for m in (down, up)]
    print(f"{s.folder.name}: {len(s.found)} knobs, {len(s.moves)} numbers moved by ±{args.step:.0%}, "
          f"{len(s.seeds)} seeds ({min(s.seeds)} to {max(s.seeds)}), {', '.join(s.conditions)}, "
          f"on {'gpu' if args.gpu else 'brian2'}; kept in {s.store.as_posix()}\n")
    result = s.rows(settings)
    if args.dry:
        return s, []
    rows_of, same = result
    base = s.objective(rows_of[0])
    out = []
    for n, (label, _, _) in enumerate(s.moves):
        down_rows, up_rows = rows_of[1 + 2 * n], rows_of[2 + 2 * n]
        d = paired(base, s.objective(down_rows))[:2]
        u = paired(base, s.objective(up_rows))[:2]
        words = (verdict(*d, args.z), verdict(*u, args.z))
        read = not (same[1 + 2 * n] and same[2 + 2 * n])
        out.append((label, d, u, words, shape(*words), read))
    return s, ranked(out)


def _cell(diff_se: tuple[float, float]) -> str:
    d, se = diff_se
    return "same circuit" if np.isnan(d) and np.isnan(se) else f"{d:+.2f} ± {se:.2f}"


def table(rows: list[tuple], z: float) -> str:
    shown = [r for r in rows if r[5]]
    width = max([len(r[0]) for r in shown] + [5]) + 2
    lines = [f"  {'knob':<{width}}{'-step':>16}{'':<7}{'+step':>16}{'':<7}  shape"]
    for label, d, u, words, kind, _ in shown:
        lines.append(f"  {label:<{width}}{_cell(d):>16} {words[0]:<6}{_cell(u):>16} {words[1]:<6}  {kind}")
    unread = [r[0] for r in rows if not r[5]]
    if unread:
        lines.append(f"\n  not read by the circuit (the same fingerprint both ways): {', '.join(unread)}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang sensitivity", description=__doc__.split("\n\n")[0])
    _common(parser)
    args = parser.parse_args(argv)
    s, rows = sensitivity(args)
    if args.dry:
        return
    print(f"\n  objective: {args.objective or s.keys[0]}, against the values as written; "
          f"{', '.join(f'{k} {sum(1 for r in rows if r[5] and r[4] == k)}' for k in ('slope', 'peak', 'edge', 'flat'))}\n")
    print(table(rows, args.z))
    matter = [r[0] for r in rows if r[5] and r[4] != "flat"]
    if len(matter) >= 2:
        print(f"\n  Over {args.z:g} standard errors one way at least: {', '.join(matter)}. The first pairs of them, "
              f"two knobs at a time:\n    python -m proto.lif.lang pairs {args.folder}"
              + (f" --gpu {args.gpu}" if args.gpu else "") + (f" --step {args.step:g}" if args.step != STEP else ""))


def pairs_main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang pairs",
                                     description="The knobs that matter, two at a time (`runner.sensitivity`).")
    _common(parser)
    parser.add_argument("--top", type=int, default=3, help="the pairs of the first n knobs that matter (3)")
    parser.add_argument("--pair", action="append", default=[], metavar="A,B", help="a pair of knob labels")
    args = parser.parse_args(argv)
    s, rows = sensitivity(args)
    if args.dry and not args.pair:
        print("  (pairs: run `sensitivity` first; the pairs come from what it ranks)")
        return
    by_label = {r[0]: r for r in rows}
    moves = {label: (down, up) for label, down, up in s.moves}
    if args.pair:
        chosen = [tuple(p.split(",")) for p in args.pair]
        for pair in chosen:
            for label in pair:
                if label not in moves:
                    raise SystemExit(f"no knob {label!r}; the knobs: {', '.join(moves)}")
    else:
        matter = [r[0] for r in rows if r[5] and r[4] != "flat"][:args.top]
        if len(matter) < 2:
            print(f"  {len(matter)} knob over {args.z:g} standard errors: no pair to search.")
            return
        chosen = list(itertools.combinations(matter, 2))
    for a, b in chosen:
        if a.split(".")[0] == b.split(".")[0]:
            print(f"  {a} and {b}: two numbers of one set, one override: searched with `tune --knob` "
                  f"(NAME=key=v;key=w)")
            continue
        corners = [(i, j, {**moves[a][i], **moves[b][j]}) for i in (0, 1) for j in (0, 1)]
        settings = [{}, moves[a][0], moves[a][1], moves[b][0], moves[b][1]] + [c for _, _, c in corners]
        result = s.rows(settings)
        if args.dry:
            continue
        rows_of, _ = result
        base = s.objective(rows_of[0])
        axes = {("a", 0): rows_of[1], ("a", 1): rows_of[2], ("b", 0): rows_of[3], ("b", 1): rows_of[4]}
        print(f"\n  {a} × {b}: the difference with the base (rows {a}, columns {b}), then the interaction")
        grid = {}
        for (i, j, setting), r in zip(corners, rows_of[5:]):
            grid[i, j] = (paired(base, s.objective(r)), interaction(base, s.objective(axes["a", i]),
                                                                    s.objective(axes["b", j]), s.objective(r)),
                          setting)
        header = f"    {'':<10}{'-step':>22}{'0':>22}{'+step':>22}"
        lines = [header]
        for i, name in ((0, "-step"), (None, "0"), (1, "+step")):
            cells = []
            for j in (0, None, 1):
                if i is None and j is None:
                    cells.append("base")
                elif i is None:
                    cells.append(_cell(paired(base, s.objective(axes["b", j]))[:2]))
                elif j is None:
                    cells.append(_cell(paired(base, s.objective(axes["a", i]))[:2]))
                else:
                    (d, se, _), _, _ = grid[i, j]
                    word = verdict(d, se, args.z)
                    cells.append(_cell((d, se)) + ("" if word in ("noise", "same") else f" {word}"))
            lines.append(f"    {name:<10}" + "".join(f"{c:>22}" for c in cells))
        print("\n".join(lines))
        best = None
        for (i, j), ((d, se, _), (x, xse, _), setting) in grid.items():
            word = verdict(x, xse, args.z)
            what = {"gain": "above the sum of its axes", "loss": "below the sum of its axes"}.get(word, "none")
            print(f"    corner {'-+'[i]}{'-+'[j]}: interaction {x:+.2f} ± {xse:.2f} ({what})")
            if verdict(d, se, args.z) == "gain" and (best is None or d > best[0]):
                best = (d, setting)
        if best is not None:
            flags = " ".join(f"--knob {k}={v.replace(',', ';')}" for k, v in best[1].items())
            print(f"    a gain over {args.z:g} standard errors at {name_of(best[1])}; confirm it on the validation seeds:\n"
                  f"      python -m proto.lif.lang tune {args.folder} {flags} --grid --seeds validation"
                  + (f" --gpu {args.gpu}" if args.gpu else ""))


if __name__ == "__main__":
    main()
