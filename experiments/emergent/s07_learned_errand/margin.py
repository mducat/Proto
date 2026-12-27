"""The margin of the signal in lives already run: `better` (Hz, 300 ms) after an act that moves the errand forward (the right want), against after one that changes nothing.

    python margin.py FILE.json ...     files of a run (`--save`) or of moves.py; a line per condition and setting: mean over the lives ± standard error, by situation, and the highest after an act that changed nothing.
`--needs 24`: the first 24 needs of each life only. The margin grows as the worths do (some 0 Hz after `go` in the first 8 needs of S07's agent, 49 after the 24th): compare lives over the same needs.
Only the acts after the first need met are counted: before it no worth can have risen, and the signal has nothing to compare."""
import collections
import json
import sys

import numpy as np

NAMES = ["go", "take", "back", "use"]


def lives(f):
    d = json.load(open(f, encoding="utf8"))
    if isinstance(d, list):
        for r in d:
            yield json.dumps(r["setting"]), r["condition"], r["seed"], [(x["kind"], x["got"], x["label"]) for x in r["reads"]]
    else:
        for c, rows in d["rows"].items():
            for r in rows:
                yield "", c, r["seed"], [(x[0], x[3], x[1]) for x in r["trace"]]


def acts(reads, needs=None):
    """(situation, want, `better`) of each act after the first need met: the reads of an act follow one another.
    Where the situations are found (S08: the reads have a `pattern`), the unit's number says nothing: the situation is the one the world gives, in the choice's label."""
    found = any(kind == "pattern" for kind, *_ in reads)
    out, now, paid = [], {}, False
    for kind, got, label in reads:
        if needs and kind == "choice" and int(label.split()[0]) >= needs:
            break
        if kind == "met" and got:
            paid = True
        elif kind == "choice":
            now = {"choice": got, "case": int(label.split()[1])} if found else {"choice": got}
        elif kind == "case" and not found:
            now["case"] = got
        elif kind == "rise act" and now.get("case") is not None and now.get("choice") is not None:
            if paid:
                out.append((int(now["case"]), int(now["choice"]), got))
            now = {}
    return out


def table(files, needs=None):
    groups = collections.defaultdict(list)
    for f in files:
        for setting, condition, seed, reads in lives(f):
            groups[(f.split("/")[-1], condition, setting)].append((seed, acts(reads, needs)))
    for (f, condition, setting), rows in groups.items():
        cells = []
        for s in range(4):
            for forward in (True, False):
                per = [[x[2] for x in a if x[0] == s and (x[1] == s) == forward] for _, a in rows]
                per = [np.mean(v) for v in per if v]
                cells.append(f"{np.mean(per):.0f} ± {np.std(per, ddof=1) / len(per) ** .5:.0f}" if len(per) > 1 else f"{per[0]:.0f}" if per else "-")
        still = [x[2] for _, a in rows for x in a if x[0] != x[1]]
        print(f"{f[:34]} {condition} {setting} n {len(rows)} | " + " | ".join(f"{NAMES[s]}: {cells[2 * s]} / {cells[2 * s + 1]}" for s in range(4))
              + (f" | nothing changed: {len(still)} acts, over 50 Hz {np.mean(np.array(still) > 50):.2f}, highest {max(still):.0f}" if still else ""))


if __name__ == "__main__":
    given = sys.argv[1:]
    first = int(given.pop(given.index("--needs") + 1)) if "--needs" in given else None
    table([a for a in given if a != "--needs"], first)
