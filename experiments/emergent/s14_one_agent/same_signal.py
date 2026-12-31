"""S13's signal as wired in S14.1's agent against S13's bench and S13's agent, projection by projection (after S13's own `same_signal.py`). No run.

    python same_signal.py [CONDITION of S14.1]"""
import os, re, sys
from pathlib import Path
os.environ.update(ETA_V="0.0002", ETA="0.00033", DIP="0.00066", COST="0.000033", COST_V="0.00005")   # the bench's steps are given to its runs
from proto.lif.lang.compiler.compile import compile_net

ROOT = Path(r"D:\dev\Proto\experiments\emergent")
NAMES = {"worth_now": "now", "under_floor": "low", "was_under_floor": "was_low", "over_floor": "enough", "was_over_floor": "was_enough", "nothing_new": "at_rest", "no_situation": "nowhere",
         "from_none": "from_nowhere", "pattern_new": "strange", "unit_answer": "answer"}
SIGNAL = ("worth", "now", "lately", "better", "worse", "low", "was_low", "enough", "was_enough", "at_rest", "nowhere", "from_nowhere", "from_strange", "just_changed", "changed_lately", "held_in", "sight",
          "sit_old", "sit_new", "outdone")

def edges(folder, condition, names):
    def plain(n):
        for a, b in sorted(names.items(), key=lambda x: -len(x[0])):
            n = re.sub(rf"(?<![a-z_]){a}(?![a-z])", b, n)
        return n
    _, net, _ = compile_net(folder, condition)
    c = net.circuit()
    size = {plain(p.name): p.size for p in c.populations}
    mine = lambda n: re.sub(r"(_\d+)+(_[a-z]+)?$|_(off|on|inh|relay|slow|hold|veto)$", "", n) in SIGNAL
    out = {}
    for p in c.projections:
        s, t = plain(p.source), plain(p.target)
        if mine(s) or mine(t):
            out.setdefault((s, t), []).append(plain(f"w {p.weight} p {p.p} {p.connect} {p.synapse}"))
    return {k: sorted(v) for k, v in out.items()}, size

def compare(name_a, a, sa, name_b, b, sb):
    both = [k for k in a if k in b]
    print(f"{name_a} against {name_b}: {len(a)} pairs of populations joined in the first, {len(b)} in the second, {len(both)} in both; of these {sum(a[k] != b[k] for k in both)} differ")
    for k in [k for k in both if a[k] != b[k]][:14]:
        print("  differ", k, "\n     ", name_a, a[k], "\n     ", name_b, b[k])
    for name, some in ((name_a + " only", [k for k in a if k not in b]), (name_b + " only", [k for k in b if k not in a])):
        print(f"  {name}: {len(some)}", sorted({(re.sub(r'_\d+', '_*', s), re.sub(r'_\d+', '_*', t)) for s, t in some})[:40])
    print("  sizes that differ:", {n: (sa[n], sb[n]) for n in sa if n in sb and sa[n] != sb[n] and any(n in k for k in both)})

if __name__ == "__main__":
    condition = (sys.argv[1:] or ["one agent"])[0]
    mine, sm = edges(ROOT / "s14_one_agent" / "1_agent", condition, NAMES)
    bench, sb = edges(ROOT / "s13_steady_signal" / "1_bench", "recruited", {})
    agent, sa = edges(ROOT / "s13_steady_signal" / "2_agent", "recruited", NAMES)
    compare("S14.1", mine, sm, "S13 bench", bench, sb)
    compare("S14.1", mine, sm, "S13.2", agent, sa)
