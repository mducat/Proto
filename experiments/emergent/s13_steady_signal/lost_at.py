"""Where a learned order goes wrong (`1_bench`): of the needs from `FROM` on not met in the four right acts, the situation of the first act that is not the right one, the start of an errand on.

    python lost_at.py ROWS.json [FROM]"""
import json
import sys
from collections import Counter, defaultdict

RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
AT = {0: "at the start", 1: "at the thing", 2: "at the empty store", 3: "with the thing", 4: "with the thing", 5: "at the store with the thing"}

if __name__ == "__main__":
    since = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    for condition, rows in json.load(open(sys.argv[1], encoding="utf8"))["rows"].items():
        lost, wanted, extra, needs = Counter(), Counter(), Counter(), 0
        for r in rows:
            acts = defaultdict(list)
            for kind, label, _, value, *_ in r["trace"]:
                if kind == "choice":
                    acts[int(label.split()[0])].append([value, None])
                elif kind == "pattern":
                    acts[int(label.split()[0])][-1][1] = value % 6
            met = [not q["failed"] for q in r["questions"] if q["kind"] == "met"]
            for n in range(since, len(met)):
                wrong = [(at, want) for want, at in acts[n] if at is not None and RIGHT[at] != want]
                for at, _ in wrong:
                    extra[AT[at]] += 1
                if wrong:
                    needs += 1
                    lost[AT[wrong[0][0]]] += 1
                    wanted[AT[wrong[0][0]], ("go", "take", "back", "use")[wrong[0][1]]] += 1
        print(f"== {condition}: {needs} needs of {len(rows) * (48 - since) if len(met) == 48 else len(rows) * (len(met) - since)} from need {since} on with a wrong act; the first one " + ", ".join(f"{k} {v}" for k, v in lost.most_common()))
        print("   wrong acts in all: " + ", ".join(f"{k} {v}" for k, v in extra.most_common()) + "; the first one's want: " + ", ".join(f"{a}: {w} {v}" for (a, w), v in wanted.most_common(5)))
