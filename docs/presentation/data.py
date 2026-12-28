"""The recorded runs the French pages of `docs/presentation/` replay, written to `data.js` from the files the experiments kept.

    .venv/Scripts/python docs/presentation/data.py

- L84: the replay of one session (tuning seed 0, condition "seen"): the world's events and the images shown to the eye.
- L104: the share of rounds right for the 12 report seeds (GPU report), and every round of seeds 103 and 101 (the object
  shown, the sign, the object pointed to). The report kept only whether a round was right; the signs come from the same
  protocol run again as its gates, and the script stops unless its 100 outcomes are the report's.
- S08.3: the acts of every need for the 12 report seeds, and the acts themselves in one life (seed 140).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results"
SIGNS = """
import re, sys
import proto
import proto.lif.lang.runner.protocol as protocol
from proto.lif.lang.__main__ import main
kept, plain = [], protocol._plain
def noted(x):
    if isinstance(x, str) and x.startswith("round "):
        kept.append(x)
    return plain(x)
protocol._plain = noted
proto.parallel_map = lambda f, xs: [f(x) for x in xs]   # in this process, so that the notes are heard
sys.argv = ["lang", "run", "L104", "--gates", "--report"]
main()
print("NOTES " + "|".join(kept))
"""


def rows(name: str) -> dict:
    return json.loads((RESULTS / name).read_text(encoding="utf8"))["rows"]


def mean_se(lines: list[list[float]]) -> list[list[float]]:
    n = len(lines)
    out = []
    for column in zip(*lines, strict=True):
        m = sum(column) / n
        out.append([round(m, 3), round((sum((x - m) ** 2 for x in column) / (n - 1) / n) ** .5, 3)])
    return out


def session() -> dict:
    d = json.loads((RESULTS / "traces/lif/12_rules/l84.2_seen_0_replay.json").read_text(encoding="utf8"))
    pixels = next(x for x in d["displays"] if x["stem"] == "pixel")["changes"]
    images = [[t, "".join("1" if v > 50 else "0" for v in image)] for t, image in pixels if image and any(image)]
    return {"end": d["end"], "images": images,
            "world": [w for w in d["world"] if w["kind"] != "place" or w["fields"]]}


def signs(seed: int, right: list[int]) -> list[list]:
    env = os.environ | {"L104_SEEDS": f"report:{seed}:{seed + 1}", "L104_ONLY": "agreed"}
    out = subprocess.run([sys.executable, "-c", SIGNS], cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf8", errors="replace")
    line = next((x for x in out.stdout.splitlines() if x.startswith("NOTES ")), None)
    if line is None:
        raise SystemExit(out.stdout + out.stderr)
    got = [[None if v == "None" else int(v) for v in re.match(r"round \d+: shown (\w+), sign (\w+), pointed (\w+)", x).groups()]
           for x in line[6:].split("|")]
    if [int(o == p) for o, _, p in got] != right:
        raise SystemExit(f"L104, seed {seed}: the gates do not give the report's rounds")
    return got


def game() -> dict:
    kept = rows("l104_signs_agreed_gpu.json")
    right = {c: {r["seed"]: [int(t[3]) for t in r["trace"] if t[0] == "success"] for r in lives} for c, lives in kept.items()}
    tens = {c: mean_se([[sum(x[i:i + 10]) / 10 for i in range(0, 100, 10)] for x in lives.values()]) for c, lives in right.items()}
    return {"tens": tens, "rounds": {s: signs(s, right["agreed"][s]) for s in (103, 101)}}


def errand() -> dict:
    lives: dict = {}
    for f in sorted(RESULTS.glob("s08_3_agent_report_*_gpu.json")):
        for condition, kept in rows(f.name).items():
            lives.setdefault(condition, {}).update({r["seed"]: r for r in kept})
    acts = {c: mean_se([[float(t[3]) for t in r["trace"] if t[0] == "acts"] for r in kept.values()]) for c, kept in lives.items()}
    needs, now, aim = [], [], None     # a need: its acts, each (the want chosen, what the body's senses said before it)
    for t in lives["recruited"][140]["trace"]:
        if t[0] == "choice":
            aim = t[3]
        elif t[0] == "pattern":
            now.append([aim, t[3]])
        elif t[0] == "acts":
            needs.append(now)
            now = []
    return {"acts": acts, "lives": {c: len(x) for c, x in lives.items()}, "life": needs}


if __name__ == "__main__":
    data = {"session": session(), "game": game(), "errand": errand()}
    out = Path(__file__).with_name("data.js")
    out.write_text("// Written by data.py from the runs the experiments kept: do not edit.\nconst DATA = "
                   + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf8")
    print(out, out.stat().st_size, {c: x[-1] for c, x in data["game"]["tens"].items()}, data["errand"]["lives"],
          {c: x[-1] for c, x in data["errand"]["acts"].items()}, data["errand"]["life"][-1], len(data["session"]["images"]))
