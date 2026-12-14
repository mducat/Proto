# Experiment L78: what is left to do, kept (`experiments/lif/11_puzzles/l78_what_is_left/`)

L77 predicted the cost of keeping no list: with one barring token, two doors in a row take six attempts, because
once key B is held the network has no trace of why it had left door A and goes back there. L78 gives the network
that trace and measures the attempt it saves. L77's puzzle and L77's worlds, seed by seed; 523k neurons.

## What is kept

L77 kept a flag (`need`) and one barring token, replaced at each wall. Here:

- `barring`, a state on every token: this token still shuts a way. Several can hold at once.
- `latest`, a state on every token: the last one met. `blocked` clears it, and the token then shown takes it.
- `need` is no longer a state: it is on while any token bars.
- An attempt recalls the last one met if there is one, else the one still barring, else the goal's object.
- `recalled` marks the token the attempt is about, and what the world gives (`gained`) clears `barring` and
  `latest` on that token and on no other. So when key B is taken, door A still bars, and the next attempt asks for
  its key at once.

With nothing lost there are five attempts:

| attempt | asked by the network | answer | the world |
|---|---|---|---|
| 1 | door A: `at` (the goal) | door A's place | shut by door A |
| 2 | door A: `new` (computed) | the centre | shut on the way by door B |
| 3 | door B: `new` (computed) | key B's place | key B taken |
| 4 | door A: `new` (retrieved) | the centre | key A taken |
| 5 | door A: `at` | door A's place | through |

It is a list of two, not a stack: the order beyond the last one met is not kept, so with three doors in a row the
two older ones would be recalled together once the newest is dealt with.

Conditions: `whole`; `no last one` (the barring tokens are kept, not which was met last); `no goal kept`;
`no rule` (extra).

## Results (report seeds 100 to 119, GPU, `results/l78_what_is_left_gpu.txt`)

Means over the seeds with their standard errors; the times in ms, over the questions answered right.

| condition | solved | goal | fetch | attempts | name computed | name retrieved | puzzle |
|---|---|---|---|---|---|---|---|
| whole | 0.95 ± 0.05 (19 of 20) | 0.95 ± 0.05 | 0.96 ± 0.03 | 5.00 ± 0.00 | 2274 ± 18 | 1011 ± 11 | 107.0 ± 4.4 s |
| no last one | 0.50 ± 0.11 | 0.95 ± 0.05 | 0.49 ± 0.07 | 6.00 ± 0.00 | 1986 ± 72 | 1030 ± 25 | 133.8 ± 10.5 s |
| no goal kept | 0.00 ± 0.00 | 0.00 ± 0.00 | | | | | |

L77 on the same twenty worlds: solved 0.75 ± 0.10 in 6.07 ± 0.07 attempts, 127.6 ± 7.2 s. Of the 118 questions of
`whole`, 5 failed (2 of the goal, 2 where the loop did not end, the puzzle lost once).

## Predictions

- **One attempt less than without the list, on every seed**: 5.00 ± 0.00 attempts against L77's 6.07 ± 0.07 on
  the same worlds, and 107 ± 4 s against 128 ± 7 s. What a kept list buys is the return to the first door, which
  costs one question and one walk; the number of attempts is 2n + 1 for n doors in a row with the list and 3n
  without (n = 2 here: 5 and 6), up to the list's size of two.
- **The second ask of a name is a retrieval whatever came between**: 1011 ± 11 ms against 2274 ± 18 ms the first
  time, though door B's name was computed and key B fetched in between (L77: 1047 and 2250).
- **Without which was met last, the two are recalled together and the fetch is a coin's toss**: fetch 0.49 ± 0.07,
  solved 0.50 ± 0.11 in six attempts; the goal's question is untouched (0.95). The lesion leaves the list and
  removes its order: an agent that knows what is left but not what comes first.
- More puzzles are solved than in L77 (0.95 against 0.75), not a claim of this experiment: one attempt less is one
  occasion less to fail, and the two runs are not paired on anything but the worlds.

## What was traced on the way

- **Every token taken as the one recalled.** `recalled <- recall_new & latest` is a gate whose source is fast:
  the thirteen tokens were marked, and a key taken cleared them all, so the fourth attempt went back to door A as
  in L77. Seen at once on the replay (the display of `recalled` wandering over the tokens). By vetoes now.
- **The last one met that came back**: a `blocked` of 200 ms cleared it and it rose again 250 ms later, so two
  tokens were the last one met; 400 ms holds (the same as L76's `got`).

## Limits

- A list of two. The order of three or more is not kept.
- The world shows what bars the way, as in L77.
- The report is on the twenty report seeds L77 ran; tuned on eight tuning seeds (7 of 8 solved, each in five
  attempts, the 44 questions right). Not checked on Brian2.
