"""Is the act just made made again at once?     again.py [--needs 4] ROWS.json:CONDITION[+ROWS.json:CONDITION ...] ...

S07's habit: with nothing learned the want just made is made again more often than one choice in four. Over the first `needs` of each life, by what the body felt of the act:
nothing (`take` or `use` where there is nothing to take or open); something, and it stands elsewhere; something, and it stands where it stood. Choices of the same need only; the cells joined by "+" are counted together."""
import json
import sys
from collections import Counter, defaultdict

from kinds import kind, read

args = sys.argv[1:]
N = int(args.pop(args.index("--needs") + 1)) if "--needs" in args else 4
for group in (a for a in args if a != "--needs"):
    count, lives = defaultdict(Counter), 0
    for cell in group.split("+"):
        rows, condition = cell.rsplit(":", 1)
        for row in json.load(open(rows, encoding="utf8"))["rows"].get(condition, []):
            lives += 1
            acts, _ = read(row, N)
            for (n, want, pattern, _), (then, next_want, next_pattern, _) in zip(acts, acts[1:]):
                if n != then or n >= N:
                    continue
                place = pattern % 6
                felt = want in (0, 2) or (want == 1 and place == 1)
                count["nothing felt" if not felt else "felt, elsewhere" if next_pattern % 6 != place else "felt, the same place"][want == next_want] += 1
    print(f"{group.rsplit(':', 1)[1]}, {lives} lives, needs 1 to {N}: made again at once")
    for what, c in sorted(count.items()):
        n = c[True] + c[False]
        print(f"   {what:22s}{c[True] / n:.2f} ± {(c[True] * c[False] / n ** 3) ** .5:.2f} of {n}")
