"""What S08's signal writes with nothing earned, read in S11.3's kept report lives (no run): the paid weights of wants before the life's first reward, and the runs of one want repeated with nothing felt.

    python beside.py ROWS@condition"""
import json, sys, statistics as st
def se(xs): return (st.stdev(xs) / len(xs) ** 0.5) if len(xs) > 1 else 0.0
def ms(xs, f="%.2f"): return (f + " ± " + f) % (st.mean(xs), se(xs)) if xs else "-"
path, cond = sys.argv[1].split("@")
rows = json.load(open(path))["rows"][cond]
before, n_over, runs_all, rises = [], [], [], []
for r in rows:
    tr = r["trace"]
    met = [t[3] for t in tr if t[0] == "met"]
    first = met.index(True) if True in met else len(met)          # the need of the first reward
    worth = {}                                                    # (need, act) -> {c: paid weight}
    unit, choice, outcome = {}, {}, {}
    order = []
    for t in tr:
        k = t[0]
        if k.startswith("worth "):
            n, a = (int(x) for x in str(t[1]).split())
            worth.setdefault((n, a), {})[int(k.split()[1])] = t[3]
        elif k == "unit":
            n, a = (int(x) for x in str(t[1]).split())
            unit[(n, a)] = t[3]; order.append((n, a))
        elif k == "act ms":
            n, a, w, o = str(t[1]).split()
            choice[(int(n), int(a))] = int(w); outcome[(int(n), int(a))] = o
    top = max([max(w.values()) for (n, a), w in worth.items() if n <= first and not (n == first and False)] or [0.0])
    early = [max(w.values()) for (n, a), w in worth.items() if n < first or n == first]
    before.append(max(early) if early else 0.0)
    n_over.append(sum(1 for (n, a), w in worth.items() if n <= first and max(w.values()) > 0.5))
    # runs: the same want, on the same unit, with nothing felt, 10 times or more in a row within a need
    run = []
    def close(run):
        if len(run) >= 10:
            (n0, a0), (n1, a1) = run[0], run[-1]
            w = choice[run[0]]
            w0 = worth.get(run[0], {}).get(w); w1 = worth.get((n1, a1 + 1), worth.get(run[-1], {})).get(w)
            if w0 is not None and w1 is not None:
                runs_all.append((r["seed"], n0, len(run), w, w0, w1)); rises.append(w1 - w0)
    for key in order:
        if key in choice and outcome.get(key) == "nothing" and (not run or (run[-1][0] == key[0] and run[-1][1] == key[1] - 1 and choice[run[-1]] == choice[key] and unit.get(run[-1]) == unit.get(key))):
            run.append(key)
        else:
            close(run); run = [key] if key in choice and outcome.get(key) == "nothing" else []
    close(run)
print(f"{cond}: {len(rows)} lives")
print("  highest paid weight of a want read at a choice up to the first reward of the life, mV:", ms(before), " by life:", ["%.1f" % b for b in before])
print("  lives with one over 0.5 mV:", sum(b > 0.5 for b in before), "of", len(before))
print(f"  runs of one want repeated 10 times or more with nothing felt (same unit, same need): {len(runs_all)} in {len({x[0] for x in runs_all})} lives")
print("     its paid weight over the run, mV:", ms(rises), "; rising by over 0.3 mV:", sum(x > 0.3 for x in rises), "; falling:", sum(x < -0.05 for x in rises))
for x in sorted(runs_all, key=lambda x: -(x[5] - x[4]))[:8]:
    print("     seed %d need %d: %d times want %d, paid %.2f -> %.2f" % x)
