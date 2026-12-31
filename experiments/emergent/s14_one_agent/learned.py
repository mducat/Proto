"""The learned synapses of the signal and of the choice of a want, in S14.1 and in S13.2: printed to compare (no run)."""
import re, sys
from pathlib import Path
from proto.lif.lang.compiler.compile import compile_net
ROOT = Path(r"D:\dev\Proto\experiments\emergent")
def show(folder, condition, pairs):
    _, net, _ = compile_net(folder, condition)
    c = net.circuit()
    seen = set()
    for p in c.projections:
        s, t = re.sub(r"(_\d+)+$", "", p.source), re.sub(r"(_\d+)+$", "", p.target)
        if (s, t) in pairs and (s, t) not in seen:
            seen.add((s, t))
            print(f"   {s} -> {t}: w {p.weight} p {p.p} {p.connect}\n      {p.synapse}")
print("S14.1 one agent"); show(ROOT / "s14_one_agent" / "1_agent", "one agent", {("fact", "go"), ("tested", "go"), ("sight", "worth"), ("wished", "hand")})
print("S14.1 as S11"); show(ROOT / "s14_one_agent" / "1_agent", "as S11", {("fact", "go"), ("tested", "go"), ("sight", "worth")})
print("S13.2 recruited"); show(ROOT / "s13_steady_signal" / "2_agent", "recruited", {("fact", "go"), ("sight", "worth")})
