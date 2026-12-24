# Experiment S02: the tone learned, context by context (`experiments/emergent/s02_tone_learned/`)

In S01 one column is an AND, a timer, a latch or a gate according to its **tone**, a steady drive onto its SOM cells
that the protocol gives. For the AND and the timer that drive had to be right within about 10 %. Here the protocol only
names the situation, and the column learns for itself what the tone was.

## What changes from S01

The excitatory cells, PV and VIP cells, and the weights between them are S01's. Two things are added:

- **Contexts.** Three signals, each exciting its own group of 40 SOM cells. All three have the same rate (50 Hz) and
  the same weights, and all three groups the same values. A context says *which* situation this is, not what to do in it.
  Its synapses depress, so the drive levels off when the signal's rate rises.
- **What each group inhibits is learned**, from zero, by the rule S01 used for its one SOM group. The target rate is the
  same for the three groups: 1.3 Hz of the excitatory cells while the group fires.

The column lives 400 episodes, each in one of four situations drawn at random:

| Situation | What happens in it | Bench then run in it |
|---|---|---|
| Context 0 | inputs come alone or together, for 200 to 650 ms | AND |
| Context 1 | inputs come alone only, for 200 to 650 ms | timer |
| Context 2 | a source is always on, of varying strength; at times the modulator calls for it | gate |
| no context | a cue, then later a stop | latch |

The weights are then kept and S01's four benches run, with S01's criteria.

**Why one rule can give several operators.** The rule raises the inhibition until the column fires at the same low mean
rate everywhere. What it takes depends on what is lived. Where inputs come together, it rises until one alone no longer
crosses: an AND. Where they come only alone, it stops lower, where one crosses late: a timer. Where a source never
stops, it rises until the source is shut: a gate, which VIP opens.

Values were chosen on tuning seeds 0 to 11. Seeds 12 to 19 were looked at for three successive versions; the last, the
one reported, passes all four on 8 of 8, with the signal at x0.8 and x1.2 too.

## Results (GPU, 12 report seeds, 100 to 111; `results/s02_tone_learned_gpu.txt`; mean ± standard error over seeds)

| Share of seeds that pass | AND | latch | gate | timer | all four |
|---|---|---|---|---|---|
| **column** | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | **1.00 ± 0.00** |
| lives swapped (contexts 0 and 1) | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| wrong context (AND's bench in context 1, timer's in 0) | 0.58 ± 0.15 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| one context for every situation | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| one weight given to the three groups, 3 mV | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| the same, 4.5 mV | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| the same, 6.5 mV | 0.08 ± 0.08 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| the same, 12 mV | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.58 ± 0.15 | 0.00 ± 0.00 | 0.00 ± 0.00 |

The three groups learn 4.1 ± 0.1 mV (AND), 2.5 ± 0.1 mV (timer) and 10.5 ± 0.2 mV (gate). With the lives of contexts 0
and 1 swapped, the weights swap too (2.4 ± 0.1 and 4.2 ± 0.1) and each context gives the other operator: what a context
makes of the column comes from what was lived in it. No weight tried serves the three groups at once.

### The signal moved after the life

This is S01's weak point. The signal is moved in the benches only, so that learning cannot make up for it:

| Signal | | x0.6 | x0.8 | x1 | x1.2 | x1.5 |
|---|---|---|---|---|---|---|
| **S02**, the contexts' rate | AND | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| | timer | 1.00 ± 0.00 | 0.92 ± 0.08 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| | gate | 0.58 ± 0.15 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| | all four | 0.58 ± 0.15 | 0.92 ± 0.08 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| S01, the drive in mV | AND | | 0.25 ± 0.13 | 1.00 ± 0.00 | 0.17 ± 0.11 | |
| | timer | | 0.08 ± 0.08 | 1.00 ± 0.00 | 0.00 ± 0.00 | |

The two rows of signals are not the same quantity: S01 moves a drive in mV, S02 the rate of a population, as a signal
from elsewhere in a network would vary.

**The tolerance comes from the depression, the operator from the learning.** With contexts whose synapses do not depress
(`plain contexts`, their weight chosen on tuning seeds for about the same rate of the SOM cells;
`results/s02_plain_contexts_gpu.txt`, same seeds), the operators are still learned, but the signal has to be exact again:

| All four pass | x0.8 | x1 | x1.2 |
|---|---|---|---|
| column | 0.92 ± 0.08 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| plain contexts | 0.00 ± 0.00 | 0.83 ± 0.11 | 0.00 ± 0.00 |

At x0.8 the plain contexts lose the gate (0.00) and most timers (0.33 ± 0.14), at x1.2 the AND and the timer (0.00).

### Each other value moved by ±20 %, from the start of the life

42 settings: the column's ten values, the rule's four, the four added (the contexts' weight, their depression's two,
the size of a group) and three of the life (longest input, gap, strongest source).

- All four pass on every seed in 20 settings of 42, and on 0.90 of the runs. The AND never fails; the latch and the gate
  pass on 0.99 or more of the runs; **the timer on 0.91**.
- **One setting breaks the timer: inputs 20 % weaker (`W_IN` x0.8), 0.25 ± 0.13.** The next worst are 0.67 ± 0.14
  (`W_REC` x1.2, `USE` x0.8). The timer then mostly fails in the same way: its inhibition is learned so low (one input has
  little to be held back from) that the column goes on firing after its input ends.
- On the 28 settings S01 also has, all four pass on 0.896 ± 0.040 of the runs, against S01's 0.979 ± 0.009: -0.083 ±
  0.042 seed by seed. So the signal has become robust at some cost elsewhere.

### On Brian2

`column` on report seeds 100 to 107 (`results/s02_tone_learned_brian2.txt`): all four on 8 of 8, as on the GPU. No measure
is 2 standard errors apart; the learned weights differ by 0.00 ± 0.03, 0.00 ± 0.02 and 0.02 ± 0.02 mV.

## What it predicts

- **The delay follows the durations lived.** With inputs lasting up to 400, 500, 650, 800 and 1000 ms (rounded to 50),
  one input crosses after 333 ± 14, 413 ± 21, 521 ± 29, 675 ± 47 and 855 ± 37 ms (the last on the 11 seeds that cross).
  Nobody gives the delay. The bench's bounds only accept the middle of that range (0.08 pass at the shortest, 0.42 at
  the longest).
- **A context carries its operator.** Tested in the timer's context, the AND answers to one input alone (5.9 ± 1.8 Hz
  against 0.1 ± 0.0); in the AND's context, the timer never crosses (0.2 Hz at the end of its input).
- **Situations that share a name share an operator**, the strictest one: with one context for all, the group learns
  9.9 ± 0.2 mV, near the gate's, and the AND and the timer are lost.

## What was tried

- **Groups of 20 SOM cells**, as in S01: all four on 11 of 12 tuning seeds, but the gate leaked past its bound with the
  signal at x0.8 (0.67). With few cells firing slowly, the inhibition has gaps. Groups of 40 closed them.
- **A source always at 47 Hz in the life**: the gate then leaked 26 Hz at 83 Hz, a strength it had never met. The source
  now varies from 25 to 50 mV of drive, which brackets the bench's two.
- **200 episodes at twice the rate of learning**: all four on 8 tuning seeds of 12.

The other two ideas for this step, a VIP to SOM loop and adaptation of the SOM cells, were not tried: this one worked.

## Limits

- **The operator is now in the weights.** S01's claim, no weight differing between operators, no longer holds: each
  context has its own learned inhibition. What stays true is that no weight is *given* per operator.
- The column does not find out which situation it is in: the protocol names it, and each context is wired to a group
  of its own. Finding the situation, and recruiting a group for it, are left.
- The life is arranged so that each situation shows what its operator is for. An AND comes out of a life where inputs
  meet, not from a goal: nothing here is rewarded.
- The two target rates, the contexts' weight, the group size and the life's durations were chosen on tuning seeds for
  these benches; the timer's bench accepts only part of the delays the column can learn.
- Learning is off during the benches. Whether the operators last if it stays on was not tested.
- 120 SOM cells for 80 excitatory ones is not a cortical proportion; it comes from giving each context a whole group.
  They fire at 27 Hz, against some 170 Hz at S01's gate.
