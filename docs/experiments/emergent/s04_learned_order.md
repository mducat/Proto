# Experiment S04: one decision of the control learned from a late reward (`experiments/emergent/s04_learned_order/`)

In L69 a question about an individual is answered by a loop that asks the relation first and climbs to the type
(`is a`) if the individual holds nothing under it. That order is written in the circuit: moves are tried in the order
of their index, and `is a` has the highest. This is experiment 3 of `docs/design/emergent_circuits.md`: can that one
decision be learned from a reward that only comes once the answer is known?

## The learned part (`experiments/lib/learned_order`)

- **Situations.** Three groups of cells fire while the loop wants its next operation, one a situation: both
  operations left to do, only the relation asked left, only the climb left.
- **Channels.** Two channels, "ask" and "climb", compete. Every situation drives both, with the same weight at the
  start, so the noise of the neurons picks.
- **Three factors.** A spike that precedes a channel's spike marks the synapse; a mark fades in 5 s and costs a little
  weight; a reward pays the marks still there. The reward is one signal, the same to every synapse, 1 s after the
  answer.
- **Letting go.** A channel opened on an operation that cannot be done tires, and the other has its turn.

**What is still given.** The situations, the two channels, the competition, the letting go, and which operations are left
(L69's own memory of what was tried). What is learned is six weights between groups: in which situation, which channel.

Values were chosen by hand on tuning seeds 0 to 3. Two attempts came first. With one group per operation free and one
per operation tried, the wrong channel was paid with the right one, because a group stayed on across situations.
With marks that fade in 2.5 s, the order of section 1 was learned, and not the reverse one: its reward comes later after
the first choice.

## 1. The decision alone (`1_bench`)

L69's questions with its delays, played by the protocol: 60 questions a life, half `own` (the individual's link
differs from its type's: climbing first gives the wrong answer), the rest one or two climbs up. GPU, 12 report seeds
(100 to 111), last 25 questions, mean ± standard error over seeds; `results/s04_1_bench_gpu.txt`, each question and
reward in `results/s04_1_bench_gpu.json`:

| Condition | Rewarded | Right | Asks first (`own`) | Lives that end asking first |
|---|---|---|---|---|
| **learned** | a right answer | **0.93 ± 0.06** | 0.92 ± 0.07 | 11 of 12 |
| **reversed** | the most general answer | **0.97 ± 0.01** | 0.00 ± 0.00 | 0 of 12 |
| shuffled | as often, same moment, whatever the answer | 0.74 ± 0.11 | 0.67 ± 0.14 | 8 of 12 |
| any moment | as often, at a random moment | 0.77 ± 0.11 | 0.75 ± 0.13 | 9 of 12 |
| frozen | (weights fixed) | 0.58 ± 0.03 | 0.49 ± 0.03 | (0.3 to 0.7 of the choices) |

- **What is rewarded decides the order.** The same circuit, from the same weights, ends asking first when the individual's own
  answer is paid and climbing first when the most general one is.
- **It is fast.** Right answers are 0.79 ± 0.05 over the first ten questions and 0.89 ± 0.05 over the next ten; `reversed`
  goes from 0.71 ± 0.09 to 0.92 ± 0.06.
- **A reward that says nothing also fixes an order**, an arbitrary one, and more often the useful one (17 lives of 24):
  whatever is done gets paid, and the asking comes last before the answer. So `learned` against `shuffled` is a weak
  comparison here (0.19 ± 0.14); `learned` against `reversed` is the one that carries the claim.
- **One life of 12 had not settled**: it hesitated, climbed first for some 18 `own` questions in a row, and asked first
  again on its last two.

## 2. In L69's circuit (`2_types`)

L69's circuit and world, 223,760 neurons, with only the rule that picks the next relation replaced by the learned part.
A life is two worlds of 16 questions; then learning is switched off and L69's own test is run, on L69's world for that
seed. The network gets 4 s a step before the protocol gives up, against 2.5 s for the wired L69: on tuning seeds, 2.5 s cut
some of its climbs short.

The criterion was written before the run: a life has learned at the first question that opens a run of eight right
answers. GPU, 12 report seeds (100 to 111), run once, mean ± standard error over seeds; `results/s04_2_types_gpu.txt`, each question and
reward in `results/s04_2_types_gpu.json`; wired L69 on the same seeds in `results/l69_types_individuals_s04_seeds_gpu.txt`.

**During the life** (questions right, by blocks of eight):

| Condition | 1 to 8 | 9 to 16 | 17 to 24 | 25 to 32 | Lives that met the criterion | Lives that end asking first |
|---|---|---|---|---|---|---|
| **learned** | 0.76 ± 0.09 | 0.86 ± 0.06 | 0.99 ± 0.01 | **1.00 ± 0.00** | **12 of 12**, at question 1 to 16, median 3.5 | **12 of 12** |
| shuffled | 0.62 ± 0.10 | 0.59 ± 0.11 | 0.64 ± 0.13 | 0.62 ± 0.12 | 6 of 12 | 7 of 12 |
| any moment | 0.64 ± 0.10 | 0.74 ± 0.11 | 0.79 ± 0.10 | 0.80 ± 0.09 | 9 of 12 | 9 of 12 |
| frozen | 0.53 ± 0.04 | 0.56 ± 0.06 | 0.54 ± 0.04 | 0.61 ± 0.06 | 3 of 12 | (chance) |

Over the last 16 questions, `learned` is above `shuffled` by 0.36 ± 0.12, above `any moment` by 0.20 ± 0.10 and above
`frozen` by 0.42 ± 0.04, seed by seed.

**On L69's test, learning off:**

| Questions right | own | inherited | second | none | new | the five kinds |
|---|---|---|---|---|---|---|
| wired L69 | 1.00 ± 0.00 | 0.92 ± 0.06 | 0.96 ± 0.04 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.975 ± 0.013 |
| **learned** | 1.00 ± 0.00 | 0.96 ± 0.04 | 0.96 ± 0.04 | 0.75 ± 0.13 | 0.83 ± 0.11 | **0.900 ± 0.044** |
| shuffled | 0.58 ± 0.15 | 0.46 ± 0.13 | 0.92 ± 0.06 | 0.75 ± 0.13 | 0.50 ± 0.15 | 0.64 ± 0.09 |
| any moment | 0.71 ± 0.13 | 0.67 ± 0.14 | 0.88 ± 0.09 | 0.75 ± 0.13 | 0.67 ± 0.14 | 0.73 ± 0.10 |
| frozen | 0.38 ± 0.12 | 0.17 ± 0.07 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.42 ± 0.15 | 0.59 ± 0.05 |

- **The decision is learned, from the reward alone, in every life**, and on the kinds it was rewarded for it answers as
  the wired circuit does.
- **It is worse where nothing is to be found** (`none`, never asked in the life): 0.25 ± 0.13 below the wired circuit.
  Over the five kinds it is 0.075 ± 0.043 below. The cause is not traced.
- **What the reward says is what counts.** A reward given as often whatever the answer leaves the
  order to chance. Three lives of `frozen` met the criterion by luck, so a run of eight is a weak criterion alone; the
  last block is the stronger evidence.

**How long it takes, and why.** From the start of the loop to the relation taken, ms:

| Climbs | 0 | 1 | 2 | per level |
|---|---|---|---|---|
| wired | 398 ± 2 | 1526 ± 38 | 2708 ± 45 | about 1150 |
| learned | 498 ± 2 | 2495 ± 61 | 4560 ± 141 | about 2030 |

The first choice costs 100 ms more. Each level costs about 0.9 s more, and the weights say why. With both operations left,
"ask" is favoured (7.8 against 3.4). Once the relation has failed and only the climb is left, the two channels weigh
the same (7.3 ± 0.5 against 7.1 ± 0.2): the network asks again in vain, tires, then climbs, and the reward pays both. So
**a useless step that always precedes a success is kept.** This is a prediction of the rule: such steps should disappear only
if the wait itself costs reward.

**With no climb allowed**, the lesion's profile is the wired one: `own` stays (0.92 ± 0.06 against 1.00 ± 0.00), `inherited`
and `second` fall to 0, `none` stays (0.83 ± 0.11 against 1.00 ± 0.00).

**What was designed.** The decision's part has about 50,600 synapses, of which 2,400 (5 %) are learned. The other
95 % (situations, competition, letting go, the link to the search) are drawn by hand, and so is the rest of L69.

**The rule's values moved by 20 %**, one at a time, on `1_bench` (six values up and down: gain, cost, fading of the
marks, delay of the reward, starting weight, tiring; seeds 12 to 19, on which nothing was tuned; last 25 questions; GPU, `results/s04_1_sweep_gpu.txt`,
written by `1_bench/sweep.py`):

- The useful order is learned in 96 lives of 96, 0.95 ± 0.01 right on average. The worst is 0.74 ± 0.07, with tiring 20 %
  weaker: the order is right, and what fails is probably a channel that lets go too late (not traced).
- The reverse order is less sure: 85 lives of 96, 0.88 ± 0.03 right, 0.76 ± 0.13 at worst.
- A reward 3 s after the answer in place of 1 s does as well (0.99 ± 0.01, and 0.96 ± 0.03 for the reverse order).

## What it shows, and what it does not

- One decision of a wired control can be replaced by a learned one, from a delayed scalar reward and a local rule, in a
  few questions, on the full circuit. That is the case experiment 3 was sized to test.
- It is a choice between two channels in three situations, named in advance. Finding the situations, or learning a longer
  sequence, is not shown.
- The reverse order was learned on the decision alone. In L69's world it would need the level climbed in the situations.
- The two simulators give the same spikes on the rule without noise (`tests/test_gpu.py`); S04 itself has not been run on
  Brian2.
