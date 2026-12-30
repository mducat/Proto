"""The signal's wiring in the agent (`2_agent`) against the bench's (`1_bench`), projection by projection.

    python same_signal.py [CONDITION]

A name of the libraries' can take the place of a constant without a word (`SHUT` did, 2026-12-30): every projection onto or from the signal's populations is compared, by its source, its target, its weight and
its synapse, the learning steps apart (the bench's are given to its runs, the agent's are written)."""
import os
import re
import sys
from pathlib import Path

os.environ.update(ETA_V="0.0002", ETA="0.00033", DIP="0.00066", COST="0.000033", COST_V="0.00005")
from proto.lif.lang.compiler.compile import compile_net

AGENT = {"worth_now": "now", "under_floor": "low", "was_under_floor": "was_low", "over_floor": "enough", "was_over_floor": "was_enough", "nothing_new": "at_rest", "no_situation": "nowhere", "from_none": "from_nowhere",
         "pattern_new": "strange", "unit_answer": "answer"}
SIGNAL = ("worth", "now", "lately", "better", "worse", "low", "was_low", "enough", "was_enough", "at_rest", "nowhere", "from_nowhere", "from_strange", "just_changed", "changed_lately", "held_in", "sight", "sit_old", "sit_new", "outdone", "go", "fact")


def edges(folder, condition, names):
    def plain(n):
        for a, b in sorted(names.items(), key=lambda x: -len(x[0])):
            n = re.sub(rf"(?<![a-z]){a}(?![a-z])", b, n)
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


if __name__ == "__main__":
    here, condition = Path(__file__).parent, (sys.argv[1:] or ["recruited"])[0]
    (a, sa), (b, sb) = edges(here / "1_bench", condition, {}), edges(here / "2_agent", condition, AGENT)
    both = [k for k in a if k in b]
    print(f"{condition}: {len(a)} pairs of populations joined on the bench, {len(b)} in the agent, {len(both)} in both; of these {sum(a[k] != b[k] for k in both)} differ")
    for k in [k for k in both if a[k] != b[k]][:12]:
        print("  differ", k, "\n     bench", a[k], "\n     agent", b[k])
    for name, some in (("bench only", [k for k in a if k not in b]), ("agent only", [k for k in b if k not in a])):
        print(f"  {name}: {len(some)}", sorted({(re.sub(r'_\d+', '_*', s), re.sub(r'_\d+', '_*', t)) for s, t in some})[:20])
    print("  sizes that differ:", {n: (sa[n], sb[n]) for n in sa if n in sb and sa[n] != sb[n] and any(n in k for k in both)})
