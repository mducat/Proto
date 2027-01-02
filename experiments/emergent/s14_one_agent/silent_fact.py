"""A key's fact that does not answer, cell by cell, in lives of S14.2 kept by S11's cells.py (docs/experiments/emergent/s14_one_agent.md, step 2). No run.

    python silent_fact.py PREFIX SEED...

Every naming of `opened by`, in a question for a key and in a note: how many cells of `current` stand, how many of them the fact was written from
(its last writing), how many of the fact's own cells fire, whether its pool lights, what stands in `shown` after."""
import json
import sys

import numpy as np

OPENED = "relation_2"


class Life:
    def __init__(self, prefix, seed):
        self.z, self.seed = np.load(f"{prefix}_{seed}.npz"), seed
        j = json.load(open(f"{prefix}_{seed}.json"))
        self.reads, self.trace, self.dt, self.sp = j["reads"], j.get("trace") or [], float(self.z["dt"]), {}
        self.met = sorted((w[1], str(label)) for kind, label, w, _ in self.reads if kind in ("sent", "proposed"))

    def spikes(self, a, t0, t1):
        if a not in self.sp:
            t, c = self.z["steps_" + a] * self.dt, self.z["cells_" + a]
            o = np.argsort(t, kind="stable")
            self.sp[a] = t[o], c[o], int(self.z["n_" + a])
        t, c, n = self.sp[a]
        lo, hi = np.searchsorted(t, (t0, t1))
        return t[lo:hi], c[lo:hi], n

    def cells(self, a, t0, t1, least=3):
        _, c, n = self.spikes(a, t0, t1)
        return np.flatnonzero(np.bincount(c, minlength=n) >= least)

    def rate(self, a, t0, t1):
        t, _, n = self.spikes(a, t0, t1)
        return 1000 * len(t) / n / (t1 - t0)

    def bursts(self, a, gap=60.0, least=10):
        t, _, _ = self.spikes(a, 0, 1e12)
        cuts = np.flatnonzero(np.diff(t) > gap)
        return [(t[i], t[j]) for i, j in zip(np.r_[0, cuts + 1], np.r_[cuts, len(t) - 1]) if j - i + 1 >= least] if len(t) else []

    def lit(self, a, t0, t1, least=40, win=50.0):
        """ms until `least` cells of the area fire within `win` ms."""
        for x in np.arange(t0, t1 - win, 10):
            if len(self.cells(a, x, x + win, 1)) >= least:
                return x - t0


def main(prefix, seeds):
    for seed in seeds:
        L = Life(prefix, seed)
        needs, at = [t[3] for t in L.trace if t[0] == "seconds"], 0.0
        ends = sorted((w[1], int(str(label))) for kind, label, w, _ in L.reads if kind == "met") or None
        print(f"\nseed {seed}: needs of {np.round(needs, 1).tolist()} s")
        notes = {round(t0): t1 for t0, t1 in L.bursts("naming_note")} if "steps_naming_note" in L.z else {}
        named = L.bursts(OPENED)
        last = {}                                                   # the cells each fact was last written from and onto, by the token it comes from
        for t0, t1 in named:
            note = L.rate("naming_note", t0 - 50, t1) > 5
            write = [b for b in L.bursts("write_link") if t0 <= b[0] <= t1 + 300] if note else []
            cur = L.cells("current", t0, t0 + 250)
            kind = max(last, key=lambda k: len(np.intersect1d(last[k][0], cur)), default=None)
            src, own = last.get(kind, (np.array([], int),) * 2)[:2]
            fired = L.cells("link_on", t0, t1 + 60, 1)
            lit = L.lit("link_on", t0, t1 + 100)
            line = (f"  {t0 / 1000:8.2f} s {'note    ' if note else 'question'} named {t1 - t0:4.0f} ms | current {len(cur):2d} cells at {L.rate('current', t0, t0 + 250) * L.z['n_current'] / max(len(cur), 1):3.0f} Hz, "
                    f"{len(np.intersect1d(src, cur)):2d} of the {len(src):2d} written from (fact {kind}) | its cells firing {len(np.intersect1d(own, fired)):2d} of {len(own):2d}, in all {len(fired):3d} | lights {'never' if lit is None else f'{lit:.0f} ms'}"
                    f" | pool {L.rate('on_pool', t0, t1 + 60):4.1f} Hz")
            if write:
                w0, w1 = write[0]
                stood = L.cells("current", w0 - 50, w1 + 20)
                onto = L.cells("link_on", w1 + 50, w1 + 350)
                new = kind if kind is not None and len(np.intersect1d(src, stood)) >= 8 else len(last)
                line += f" | WRITTEN from {len(stood)} cells onto {len(onto)} ({len(np.intersect1d(onto, own))} its own before), fact {new}"
                last[new] = stood, onto
            print(line)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1], [int(s) for s in sys.argv[2:]])
