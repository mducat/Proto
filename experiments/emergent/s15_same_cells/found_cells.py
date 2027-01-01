"""Whose cells a fact written again stands on, in runs of S15C (3_found_again) kept cell by cell by S11's cells.py. No run here.

    python experiments/emergent/s11_ready_to_choose/cells.py FOLDER CONDITION SEEDS PREFIX      (a GPU; one prefix a condition)
    python experiments/emergent/s15_same_cells/found_cells.py PREFIX[:SEED,SEED] [...] [--each]      (each PREFIX a condition)

A note is found by the end of its read "new" (its label: which writing of the store's fact, the errand's kind, the round, the store).
written       cells of link_on firing 5 spikes or more from the pool's opening, or from the write if none opens, to the write's end
stand         cells firing 3 or more from 150 to 450 ms after the write's end; `own`: of them, those of the fact's earlier writings
others        the most cells written that belong to one other store's fact, as last written
token         cells of the store's token in `current` at the write; `shared`: of them, those of the first writing
lights        ms from the last spike of the links' wipe to 40 cells of link_on firing within 50 ms, before anything new (none: it did not)
Forecast 3 of the doc: own / stand at least 0.8 at later writings with the piece, where S11.3's lives give a fifth."""
import glob, json, re, sys
import numpy as np


def notes(prefix, seed):
    z, info, spikes = np.load(f"{prefix}_{seed}.npz"), json.load(open(f"{prefix}_{seed}.json")), {}

    def between(name, t0, t1):   # the spikes of a population in a window: times (ms), cells
        if name not in spikes:
            t = z["steps_" + name] * float(z["dt"])
            order = np.argsort(t, kind="stable")
            spikes[name] = t[order], z["cells_" + name][order]
        t, c = spikes[name]
        lo, hi = np.searchsorted(t, [t0, t1])
        return t[lo:hi], c[lo:hi]

    def cells(name, t0, t1, least):
        return set(np.flatnonzero(np.bincount(between(name, t0, t1)[1]) >= least).tolist())

    def edge(name, t0, t1, which):   # its first (0) or last (-1) spike there
        t = between(name, t0, t1)[0]
        return float(t[which]) if len(t) else None

    facts, tokens, out = {}, {}, []   # store -> the cells of each writing; the token's cells at the first
    for kind, label, (_, end), _ in sorted(info["reads"], key=lambda r: r[2][1]):
        if kind != "new":
            continue
        nth, errand, _, store = label.split()
        begins = between("note_0", end - 6000, end)[0]
        row = {"seed": seed, "store": int(store), "nth": int(nth), "errand": errand}
        # the note's last start before the read: note_0 fires in one burst a note
        start = float(begins[np.flatnonzero(np.r_[True, np.diff(begins) > 60])[-1]]) if len(begins) else None
        links = edge("note_13", start, end, 0) if start is not None else None
        w0 = edge("write_link", links, end + 300, 0) if links is not None else None
        if w0 is None:
            out.append(row | {"fault": "no write found"})
            continue
        w1, new = edge("write_link", links, end + 300, -1), edge("new_link", links, w0 + 300, 0)
        wiped = edge("wipe_links", links - 30, new or w0, -1)
        t = between("link_on", wiped, new or w0)[0] if wiped is not None else np.zeros(0)
        lit = np.flatnonzero([len(np.unique(between("link_on", x, x + 50)[1])) >= 40 for x in t])
        written, stand = cells("link_on", new or w0, w1 + 20, 5), cells("link_on", w1 + 150, w1 + 450, 3)
        token = cells("current", w0, w1, 3)
        before = set().union(*facts.get(store, []))
        out.append(row | {"opened": new is not None, "written": len(written), "stand": len(stand), "own": len(stand & before),
                          "others": max((len(written & f[-1]) for s, f in facts.items() if s != store), default=0),
                          "token": len(token), "shared": len(token & tokens.get(store, token)),
                          "lights": float(t[lit[0]] - wiped) if len(lit) else None})
        facts.setdefault(store, []).append(written)
        tokens.setdefault(store, token)
    return out


def shown(values):
    v = np.array([x for x in values if x is not None], float)
    if not len(v):
        return "none"
    return f"{v.mean():.2f}" + (f" ± {v.std(ddof=1) / len(v) ** 0.5:.2f}" if len(v) > 1 else "")


def main():
    for arg in (a for a in sys.argv[1:] if not a.startswith("--")):
        m = re.fullmatch(r"(.*):([\d,]+)", arg)   # a drive's colon is not followed by digits alone
        prefix = m[1] if m else arg
        seeds = [int(s) for s in m[2].split(",")] if m else sorted(
            int(f[1]) for p in glob.glob(glob.escape(prefix) + "_*.npz") if (f := re.search(r"_(\d+)\.npz$", p)) and len(p) == len(prefix) + len(f[0]))
        rows = [r for s in seeds for r in notes(prefix, s)]
        print(f"{prefix}: seeds {seeds}, {len(rows)} notes (mean ± standard error over the notes)")
        for r in rows if "--each" in sys.argv else [r for r in rows if "fault" in r]:
            print("   ", r)
        good = [r for r in rows if "fault" not in r]
        for name, mine in (("first writings", [r for r in good if r["nth"] == 1]), ("later writings", [r for r in good if r["nth"] > 1])):
            if not mine:
                continue
            print(f"  {name} ({len(mine)}): pool opened in {sum(r['opened'] for r in mine)}; lit before in {sum(r['lights'] is not None for r in mine)}, "
                  f"after {shown([r['lights'] for r in mine])} ms")
            print("    " + "; ".join(f"{k} {shown([r[k] for r in mine])}" for k in ("written", "stand", "own", "others", "token", "shared"))
                  + f"; own / stand {shown([r['own'] / r['stand'] if r['stand'] else None for r in mine])}; nothing stands in {sum(not r['stand'] for r in mine)}")


if __name__ == "__main__":
    main()
