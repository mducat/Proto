# S11: the moment to choose, learned

**State (2026-12-30): step 1 (a bench) reported on 40 report seeds (100 to 139, GPU; not checked on Brian2), the five
bars passed: a choice is taken with no clock, when one option stands alone; how long the network waits is learned from
its errors and from the time it spends, to the same point from too little and from too much caution (2.89 ± 0.05 and
3.03 ± 0.05 mV, started at 2.5 and 5.0); errors twice as long make it more cautious (3.41 ± 0.05) and slower (1129 ms
against 960). Not in the agent yet.**

Folder: `experiments/emergent/s11_ready_to_choose/1_bench` (id S11A). Results: `results/s11a_*.txt`.

## Question

In S04 to S10 the agent chooses when a wired clock opens its choice: the window is a time. Mathias's direction
(2026-12-30): it chooses *when it is ready*, as soon as one option leads clearly, and the reward sets how clearly: too
early it errs, too late it loses time. Can a spiking circuit take its choice at a moment nothing gives it, and learn
how long to wait from its errors and from the time it spends?

## The bench

Two options. Each is backed by 20 lines of evidence of 5 neurons at 20 Hz; a trial lights 10 + d lines of the right
option and 10 - d of the other (d = 1 hard, 2, 4 easy), drawn again at each trial. The trial lasts until an option is
taken, or 3 s. A wrong choice is answered by the world's no (`erred`, 200 ms); a right one by nothing. 400 trials a
life. Nothing in the circuit or the protocol says when to choose: there is no clock and no beat.

## The circuit

- The options compete (`go = wta(base)`), each driven by its lines; the one that leads silences the other, slowly.
- An option is taken when it stands alone (`ready[i] = go[i] & !any(go[!=i])`).
- Caution is a population of 100 cells driven by the evidence being in view, which brakes both options
  (`go[i] until caution`). The more it fires, the slower the options climb and the longer the lines are summed.
- Its drive is learned by the language's three-factor rule (`caution += present rewarded by erred`): each of its
  spikes marks its synapses and costs them a little (the time spent holding back), each spike of the world's no pays
  the marks still there (1.5 s). So errors raise caution and time lowers it; where they balance is not written
  anywhere.

A first circuit held back only the reading of the choice: the choice came later and no more often right (0.90 to
0.93 at every strength), since the competition had already settled. Caution has to weigh on the competition itself.

## Development (tuning seeds 0 to 3)

Caution frozen at a strength (80 trials, 6 seeds), to see that waiting buys accuracy:

| strength (mV) | right | right, hard | ms | no choice in 3 s |
|---|---|---|---|---|
| 2.5 | 0.93 ± 0.01 | 0.82 ± 0.04 | 871 ± 12 | 0.01 |
| 3.0 | 0.95 ± 0.01 | 0.87 ± 0.04 | 961 ± 19 | 0.00 |
| 3.5 | 0.95 ± 0.01 | 0.87 ± 0.02 | 1140 ± 16 | 0.02 |
| 4.0 | 0.99 ± 0.00 | 0.96 ± 0.02 | 1287 ± 15 | 0.17 |
| 5.0 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1528 ± 41 | 0.58 |

Learned, from too little (2.5) and from too much (5.0), 400 trials, 4 seeds, at three costs of a mark (the one value
searched; the payment of an error is 0.0004):

| cost | ends at, from 2.5 | ends at, from 5.0 | no choice | errors twice as long (`harsh`), from 2.5 |
|---|---|---|---|---|
| 0.00008 | 4.32 ± 0.12 | 4.39 ± 0.26 | 0.23, 0.19 | 4.45 ± 0.38 |
| 0.0002 | 3.22 ± 0.07 | 3.69 ± 0.19 | 0.04, 0.05 | 3.95 ± 0.18 |
| 0.0004 (kept) | 2.93 ± 0.08 | 2.89 ± 0.11 | 0.01, 0.00 | 3.37 ± 0.11 |

At the cheapest time the balance sits where a fifth of the trials end with no choice. 0.0004 is kept.

## Predictions and bars (written 2026-12-30 after seeds 0 to 3, before any other seed)

Conditions: `learned` (starts at 2.5), `learned cautious` (starts at 5.0), `frozen` and `frozen cautious` (the same
starts, nothing learned), `harsh` (as `learned`, the world's no twice as long); extra, the two halves of the rule
lesioned: `unpaid` (errors pay nothing) and `free cautious` (time costs nothing, from 5.0). Measures over the last 100
trials of 400, means over seeds with standard errors.

1. **One balance from both sides.** `learned` and `learned cautious` end with strengths within 0.5 mV of each other
   (they start 2.5 apart), each having moved toward the other by more than 2 standard errors.
2. **Too much caution is unlearned.** `learned cautious` against `frozen cautious`: no choice in 3 s under 0.10 where
   the frozen one stays over 0.30; time shorter by 2 standard errors.
3. **What an error costs sets the moment.** `harsh` ends more cautious than `learned` and takes longer, each by 2
   standard errors; it is not less often right.
4. **Each half of the rule is needed.** `unpaid` ends under its start (2.5) and not more often right than `frozen`;
   `free cautious` does not come down (stays over 4.8, no choice over 0.30).
5. **Laws.** (a) In every learning condition a hard trial takes longer than an easy one by over 2 standard errors, and
   is less often right: the time of a choice tells its difficulty. (b) Measured without a bar: the choice after an
   error against the choice after a right one (the rule raises caution at once after an error, so it should be
   slower; on seeds 0 to 3 the difference is within the noise).

Not claimed: that the balance is the best one for the reward (it is where the two halves of the rule balance, set by
one value, the cost of a mark); a comparison with a choice at a fixed time.

## Seeds 4 to 15 (tuning seeds not read before the bars; `results/s11a_tune.txt`)

The five bars pass: `learned` 2.75 ± 0.08 and `learned cautious` 3.02 ± 0.09; no choice 0.01 against 0.57 frozen;
`harsh` 3.47 ± 0.16, 1120 ± 37 ms against 919 ± 19; `unpaid` 1.89, `free cautious` 5.08 ± 0.06. Nothing was changed.

## Report: seeds 100 to 139 (`results/s11a_report.txt`, 40 lives a condition, last 100 trials of 400)

| condition | caution at the end (mV) | right | right, hard | ms | ms, hard | ms, easy | no choice in 3 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| `learned` (from 2.5) | 2.89 ± 0.05 | 0.94 ± 0.00 | 0.85 ± 0.01 | 960 ± 14 | 1187 ± 23 | 701 ± 9 | 0.01 ± 0.00 |
| `learned cautious` (from 5.0) | 3.03 ± 0.05 | 0.95 ± 0.00 | 0.85 ± 0.01 | 990 ± 12 | 1239 ± 20 | 722 ± 7 | 0.01 ± 0.00 |
| `harsh` (from 2.5) | 3.41 ± 0.05 | 0.96 ± 0.00 | 0.88 ± 0.01 | 1129 ± 17 | 1435 ± 26 | 806 ± 13 | 0.06 ± 0.01 |
| `frozen` (2.5) | 2.50 | 0.93 ± 0.00 | 0.82 ± 0.01 | 874 ± 6 | 1062 ± 10 | 670 ± 4 | 0.00 ± 0.00 |
| `frozen cautious` (5.0) | 5.00 | 1.00 ± 0.00 | 0.98 ± 0.01 | 1586 ± 11 | 1949 ± 29 | 1468 ± 13 | 0.55 ± 0.01 |
| `unpaid` (from 2.5) | 1.90 ± 0.00 | 0.93 ± 0.00 | 0.82 ± 0.01 | 809 ± 5 | 959 ± 9 | 633 ± 3 | 0.00 ± 0.00 |
| `free cautious` (from 5.0) | 5.23 ± 0.06 | 1.00 ± 0.00 | 0.95 ± 0.02 | 1623 ± 15 | 1961 ± 34 | 1550 ± 23 | 0.62 ± 0.02 |

1. **One balance from both sides: passed.** 2.89 and 3.03, 0.14 apart where they started 2.5 apart.
2. **Too much caution is unlearned: passed.** No choice in 3 s: 0.01 against 0.55; 990 ms against 1586.
3. **What an error costs sets the moment: passed.** `harsh` 3.41 against 2.89, 1129 ms against 960, right 0.96
   against 0.94.
4. **Each half of the rule is needed: passed.** With errors unpaid caution falls to 1.90 and the choices are those of
   the frozen circuit (0.93); with time free it does not come down (5.23, no choice 0.62).
5. **Laws.** (a) Passed: a hard trial takes 1187 ± 23 ms and is right 0.85 of the time, an easy one 701 ± 9 ms and
   1.00; the same order in every condition. (b) No slowing after an error is found: 936 ± 13 ms after an error against
   957 ± 14 after a right choice (`learned`), 1154 ± 21 against 1127 ± 17 (`harsh`). One error pays about 0.03 mV,
   too little to show on the next choice.

What the bench says beside its bars: the learned balance buys little here (0.94 right against 0.93 at the starting
strength, for 86 ms more), because the start of `learned` was close to it; the gain is in not having to be set
(from 5.0, a choice missed in two becomes one in a hundred) and in following what errors cost.
## Not yet

- A comparison with a choice taken at a fixed time, at the same mean time.
- Slowing after an error (not found at this size of a payment).
- The same caution on the agent's choice of an act (S10.4's `go`), in place of its window.
- A Brian2 check.