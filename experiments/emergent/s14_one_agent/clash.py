"""Names that S13's signal and S11.3's agent both use: constants, knobs (?NAME) and populations. No run.
usage: clash.py  (reads the circuits' files as text)"""
import re, pathlib
ROOT = pathlib.Path("experiments")
SETS = {
    "lib": ROOT / "lib/emergent/recruited_tokens",
    "S11.3": ROOT / "emergent/s11_ready_to_choose/3_agent",
    "S13.1": ROOT / "emergent/s13_steady_signal/1_bench",
    "S13.2": ROOT / "emergent/s13_steady_signal/2_agent",
}
CONST = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*=\s*(.*?)\s*(#.*)?$")
KNOB = re.compile(r"\(?\s*([^\s(,{:=]+)\s*\?([A-Z][A-Z0-9_]*)")
WORD = re.compile(r"\b([a-z][a-z0-9_]*)\b")
DECL = re.compile(r"^\s*(?:input|bus|state|register|ring)\s+(.*?)(?:\s+cleared by.*|\s+started by.*)?\s*(#.*)?$")
ASSIGN = re.compile(r"^\s*([a-z][a-z0-9_]*)(?:\[[^\]]*\])?\s*(?:=|\+=|<-|<~|until)\s")
consts, knobs, pops = {}, {}, {}
for name, folder in SETS.items():
    consts[name], knobs[name], pops[name] = {}, {}, set()
    for ext in ("consts", "params", "net"):
        f = folder / f"circuit.{ext}"
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            code = line.split("#")[0]
            m = CONST.match(code)
            if m:
                consts[name].setdefault(m.group(1), m.group(2).strip())
            for value, knob in KNOB.findall(code):
                knobs[name].setdefault(knob, set()).add(value)
            if ext == "net":
                d = DECL.match(code)
                if d:
                    for w in d.group(1).split(","):
                        w = w.strip().split(":")[0].strip().split()[0] if w.strip() else ""
                        if w:
                            pops[name].add(w)
                a = ASSIGN.match(code)
                if a:
                    pops[name].add(a.group(1))
signal_consts = set(consts["S13.1"]) | set(consts["S13.2"])
print("== constants of S13 (bench or agent) that the library or S11.3 also defines")
for c in sorted(signal_consts):
    for other in ("lib", "S11.3"):
        if c in consts[other]:
            s13 = consts["S13.2"].get(c, consts["S13.1"].get(c))
            same = "same" if s13 == consts[other][c] else "DIFFERS"
            print(f"  {c:12s} {other:6s} {same:8s} S13: {s13[:70]:70s} | {other}: {consts[other][c][:70]}")
print("== knobs (?NAME) of S13 that the library or S11.3 also reads, with the defaults on each side")
signal_knobs = {}
for n in ("S13.1", "S13.2"):
    for k, v in knobs[n].items():
        signal_knobs.setdefault(k, set()).update(v)
for k in sorted(signal_knobs):
    for other in ("lib", "S11.3"):
        if k in knobs[other]:
            a, b = sorted(signal_knobs[k]), sorted(knobs[other][k])
            print(f"  ?{k:12s} {other:6s} {'same' if set(a) == set(b) else 'DIFFERS':8s} S13: {a} | {other}: {b}")
print("== populations of S13's signal that the library or S11.3 also names")
for n in ("S13.1", "S13.2"):
    for other in ("lib", "S11.3"):
        both = sorted(pops[n] & pops[other])
        print(f"  {n} and {other}: {len(both)}: {' '.join(both)}")
print("== populations only in S13's bench (what the port brings):", " ".join(sorted(pops["S13.1"] - pops["S11.3"] - pops["lib"])))
print("== constants only in S13's agent:", " ".join(sorted(set(consts["S13.2"]) - set(consts["S11.3"]) - set(consts["lib"]))))
print("== knobs only in S13:", " ".join(sorted(set(signal_knobs) - set(knobs["S11.3"]) - set(knobs["lib"]))))
