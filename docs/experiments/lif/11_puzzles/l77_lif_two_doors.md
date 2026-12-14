# Experiment L77: a puzzle two deep (`experiments/lif/11_puzzles/l77_two_doors/`)

L76's puzzle with the key behind a second door. The network keeps one goal, one flag and the token of what bars the
way, and no list of what it has left to do: the rest is found again by acting. L76's world and circuit, 519k neurons.

## The task

Door A stands on the ring, and the goal is told once: door A, `at`. Key A lies on the centre, which is reached from
the junction alone, and door B shuts that move. Key B lies on the ring. The definition is told once with no object,
as in L76: `new` = `opened by`, `at`.

The world lets the agent through a door only if it holds that door's key. When a way is shut it says `blocked`,
then shows what shuts it (`barrier`: that object's token made the current one, as an object seen is). The network
keeps that token (`barring`, one at a time, the last met), and while its `need` holds, an attempt recalls it in
place of the goal's object and asks the name `new` of it. So the rule is applied to whatever bars the way, door B
included, of which nothing was said beyond the facts.

Attempts are all alike, as in L76 (nine at most). With nothing lost there are six:

| attempt | asked by the network | answer | the world |
|---|---|---|---|
| 1 | door A: `at` (the goal) | door A's place | shut by door A |
| 2 | door A: `new` (computed) | the centre | shut on the way by door B |
| 3 | door B: `new` (computed) | key B's place | key B taken |
| 4 | door A: `at` (the goal again) | door A's place | shut by door A |
| 5 | door A: `new` (retrieved) | the centre | key A taken |
| 6 | door A: `at` | door A's place | through |

Attempt 4 is the cost of keeping no list: once key B is held the need is over, the goal comes back, and the network
has no trace of why it had left door A. It finds out by going there.

Conditions: `whole`; `nothing seen to bar` (the token of what bars the way is not kept); `no goal kept`; `no rule`
(extra).

## Results (the first 20 report seeds, one puzzle a seed, GPU, `results/l77_two_doors_gpu.txt`; mean ± standard error over seeds)

| condition | solved | goal (door A's place) | fetch (the key's place) | attempts |
|---|---|---|---|---|
| whole | 0.75 ± 0.10 | 0.95 ± 0.05 | 0.92 ± 0.04 | 6.07 ± 0.07 |
| nothing seen to bar | 0.00 ± 0.00 | 0.95 ± 0.05 | 0.04 ± 0.02 | |
| no goal kept | 0.00 ± 0.00 | 0.00 ± 0.00 | | |

15 of the 20 puzzles are solved, 14 in six attempts and one in seven. On the six tuning seeds: 5 of 6, the 33
questions right.

Time (ms): the question of an attempt, from the start of the loop to its end; a wave; a walk; a puzzle solved.

| condition | goal | name computed | name retrieved | wave | walk | puzzle |
|---|---|---|---|---|---|---|
| whole | 1048 ± 35 | 2250 ± 40 | 1047 ± 40 | 17493 ± 838 | 1998 ± 146 | 127577 ± 7229 |

Without the token of what bars the way the first attempt is intact and the question at the wall has nothing to be
asked of (0.04).

## Predictions

- **Without a list, depth costs a return.** Six attempts for two doors, where three do for one (L76): the fourth
  goes back to door A to find again that its key is missing. With one goal, one flag and one barring token, n doors
  in a row take 3, 6, 10 attempts (each key found sends the agent back to the first door); a list of what is left
  to do would take 3, 5, 7. Only the first two are measured.
- **The second time, the name is retrieved**: key A is asked for twice in a puzzle, 2250 ± 40 ms the first time
  and 1047 ± 40 ms the second, the time of a question of one relation (the goal's: 1048 ms), as in L73 and L75.
- **The rule applies to what was never named with it**: door B is met on the way, shown by the world, and its key
  is fetched by the same definition (`fetch` 0.92 over the three asks).
- **A lesion of the barring token leaves the goal and removes the detour**: the first attempt is right 0.95, the
  wall is met, and nothing is fetched.

## What was traced on the way (and corrected here, not in L76)

- **One unit of an address reached a token.** A move asked at a wall, of a token whose store holds three links,
  reads one or two units of another identity; lib/map's decoding has no floor and a token was reached, marked by
  the wave, and the walk went there. A floor under the decoding (12, a little over one unit) shuts it.
- **A link read too weakly to mark a token**: the read's veto let a strong unit through before the others; the
  veto is 600 here (300 in L76).
- **The current token cleared a second time after a copy.** `fresh` outlasts the copy by 50 to 100 ms with the new
  current token on, so the clearing is asked again; at times the new token let go and the walk stood still to the
  end of its window. The clearing channel is shut while `moved` holds. On four tuning seeds this was both puzzles
  lost (2 of 4 solved before, 5 of 6 after).

## Limits

- The world shows what bars the way (`barrier`): the network does not find it by itself.
- One barring token at a time: two doors on one way would need the second to be met again, as attempt 4 does.
- The report is on the first twenty report seeds (a night's budget); tuned on six tuning seeds. Not checked on
  Brian2.
