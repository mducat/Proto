"""What fires around each unrewarded burst of `better` on S08's bench, on the GPU: python leak.py OUT.json SEEDS NEEDS SETTING...   (settings as ONE=1+MATCH=6.48)
OUT.json keeps, for each life, its bursts of `better` (s) and, for each pattern of senses held 100 ms or more, how many bins of 20 ms each set of units answered in:
    python leak.py read OUT.json      a line per life: patterns with two units or more (over 20 bins, 0.4 s), and the bursts."""
import os, sys, json, warnings; warnings.filterwarnings("ignore")
import numpy as np
from pathlib import Path
if sys.argv[1] == "read":
    for r in json.load(open(sys.argv[2], encoding="utf8")):
        two = [(p["pattern"], u, k) for p in r["patterns"] for u, k in p["answering"] if len(u) > 1 and k > 20]
        print(f"{r['setting']:24s} seed {r['seed']}, {r['seconds']:.0f} s: {len(r['bursts'])} bursts of better; {len({tuple(t[0]) for t in two})} of {len(r['patterns'])} patterns with two units", two)
    raise SystemExit
out, seeds, needs, *settings = sys.argv[1:]
kept = []
from proto.lif.lang.runner import protocol
from proto.lif.live import play_live
from proto.lif.sim.gpu import GpuBatch, listen
H = "experiments/emergent/s08_found_situations/1_bench"
jobs = []; old = dict(os.environ)
for st in settings:
    for s in map(int, seeds.split(",")):
        os.environ.update(old); os.environ.update({"NEEDS_MET": needs}); os.environ.update(dict(x.split("=") for x in st.split("+") if "=" in x))
        protocol._loaded.clear(); e = protocol.experiment(H); config, circuit = e.build("unpaid"); jobs.append((st, s, e, config, circuit, e.live(("unpaid", s))))
        for x in st.split("+"): os.environ.pop(x.split("=")[0], None)
net = GpuBatch([(j[4], j[1]) for j in jobs], jobs[0][3])
want = [f"{p}_{i}" for p in ("case", "answer", "held_in", "sit_new", "sit_old", "sight") for i in range(16)] + ["better", "worse", "just_changed", "worth", "lately", "before", "moving"] + [f"line_{i}" for i in range(6)]
for copy, j in zip(net.copies, jobs):
    copy.learning(False); copy.watch(sorted({n for n in list(j[2].reads) + want if n in copy.sizes}))
advance, times = listen(net.net, net.copies)
play_live([j[5] for j in jobs], net.copies, advance, times)
net.net._flush(only_if_full=False)
B = 20.0
for copy, j in zip(net.copies, jobs):
    sp = {n: copy.spike_times(n) for n in want if n in copy.sizes}
    def rate(n, a, b): return ((sp[n] >= a) & (sp[n] < b)).sum() / copy.sizes[n] * 1000 / (b - a)
    end = max(x.max() for x in sp.values() if len(x)); T = np.arange(0, end, B)
    h = np.histogram(sp["better"], np.append(T, end + B))[0] / copy.sizes["better"]
    on = [i for i in np.flatnonzero(h > .05) if not (h[max(0, i - 10):i] > .05).any()]
    print("=====", j[0], "seed", j[1], "bursts of better", len(on), "in %.0f s" % (end / 1000))
    active = [n for n in sp if n.startswith("case_")]
    for i in range(16):
        if len(sp[f"case_{i}"]):
            r = np.histogram(sp[f"case_{i}"], np.append(T, end + B))[0] / copy.sizes[f"case_{i}"] * 50; print(f"  case_{i} typical rate on {np.median(r[r > 40]) if (r > 40).any() else 0:.0f} Hz")
    two = np.zeros(len(T)); seen = {}
    H16 = np.array([np.histogram(sp[f"case_{i}"], np.append(T, end + B))[0] / copy.sizes[f"case_{i}"] * 50 for i in range(16)]) > 40
    L6 = np.array([np.histogram(sp[f"line_{i}"], np.append(T, end + B))[0] / copy.sizes[f"line_{i}"] * 50 for i in range(6)]) > 200
    for k in range(6, len(T)):
        if (L6[:, k - 5:k + 1].all(1) == L6[:, k]).all() and L6[:, k].sum() == 3 and not L6[:, k-5:k+1].any(1)[~L6[:, k]].any(): seen.setdefault(tuple(np.flatnonzero(L6[:, k])), []).append(tuple(np.flatnonzero(H16[:, k])))
    from collections import Counter
    for pat, us in seen.items(): print("   pattern", pat, "steady %.1f s, units answering:" % (len(us) * B / 1000), dict(Counter(us).most_common(4)))
    kept.append(dict(setting=j[0], seed=j[1], needs=int(needs), condition="unpaid", seconds=float(end / 1000), bursts=[float(T[i] / 1000) for i in on],
                     patterns=[dict(pattern=[int(x) for x in pat], answering=[[[int(x) for x in u], k] for u, k in Counter(us).most_common()]) for pat, us in seen.items()]))
    for i in on[:int(os.environ.get("BURSTS", 7))]:
        t = T[i]; print(f"  burst at {t/1000:.2f} s, {h[i:i+10].sum():.1f} spikes a cell in 200 ms; bins of 40 ms from -200 to +120")
        for n in sp:
            r = [rate(n, a, a + 40) for a in np.arange(t - 200, t + 120, 40)]
            if max(r) > 3 and (n.split("_")[0] in ("case", "answer", "held", "sit", "sight", "better", "just", "worse", "worth", "before", "lately", "moving") or max(r) - min(r) > 30): print(f"     {n:13s}", " ".join(f"{x:4.0f}" for x in r))
if out.endswith(".json"):
    Path(out).write_text(json.dumps(kept), encoding="utf8")
