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

## 2. In L69's circuit (`2_types`): under way

L69's circuit and world, 223,760 neurons, with only `pick` (which relation next) replaced by the learned part. A life is
two worlds of 16 questions; then learning is switched off and L69's own test is run. Written before the report was run:

- **Criterion:** a life has learned at the first question that opens a run of eight right answers.
- **Controls:** the reward as often at the same moment whatever the answer (`shuffled`), as often at a random moment
  (`any moment`), weights fixed (`frozen`), and the wired L69 on the same seeds.
- **The reverse order is not asked here.** In L69's world it would need the level climbed in the situations.
