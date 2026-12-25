# Synthesis: from a wired circuit to one that learns its wiring (S01 to S06)

Written 2026-12-25, for a prospective supervisor. It stands alone; `docs/synthesis.md` gives the wired work it starts
from, `docs/design/emergent_circuits.md` the theory behind it, and `docs/experiments/emergent/` one file per experiment.
Numbers are means with standard errors over 12 seeds never used to tune the circuit they report, unless said otherwise. Outputs are
functional markers; nothing here bears on experience.

## In short

The project has a spiking network that stores facts in one showing, reasons over them, plans and acts. Its control is wired by hand: every
population has a role someone gave it. This raises a fair objection: the function sits in the wiring diagram, and
the neurons only carry it out.

These five experiments take the objection as a question. Which of those capacities can come from unnamed cells, local plasticity and one broadcast
signal, and what is lost? The wired circuit gives something rare: a known answer, on the same questions and the
same seeds.

- **What came through:** the four operators the circuits are made of, facts and things with no place of their own, one decision of the control, and plans
  one or two steps long.
- **What did not:** plans three steps long or more, and a second decision learned reliably beside the first.
- **What is still given:** the situations, the moment to write, the areas, the signals that start a mode.

![Wired, learned, and learned without its mechanism](experiments/emergent/synthesis_emergent.png)

*Drawn by `experiments/emergent/figure.py`. Same questions and same seeds within a row.*

## What was shown

| | Question | Learned | Wired, or given | Without the mechanism |
|---|---|---|---|---|
| S01 | Can one column be an AND, a gate, a latch and a timer? | all four on 12 seeds of 12, its inhibition learned from zero | motifs by hand: 0.92 to 1.00 each | 0 of 12 with no plasticity |
| S02 | Can it learn which one to be from what it lives? | 12 of 12; swap the lives, the operators swap | | 0 of 12 with one context for all |
| S03 | Do facts survive with no assigned place? | 0.924 ± 0.022 of L68's questions | 0.977 ± 0.023 | 0.053 ± 0.018 |
| S04 | Can one control decision be learned from a late reward? | 12 lives of 12; 0.900 ± 0.044 on L69's test | 0.975 ± 0.013 | 0.59 ± 0.05 |
| S05 | Does a plan come from learned links? Near goals | 0.96 ± 0.04 | 0.88 ± 0.07 | 0.29 ± 0.10 |
| | Far goals | 0.50 ± 0.09 | 0.88 ± 0.07 | 0.12 ± 0.09 |
| S06 | Can a sequence be learned from one late reward? Twelve choices, on a small circuit | 12 lives of 12, after 15.4 ± 0.4 episodes | not wired | 0 of 12 in 60 episodes with S04's rule and values; 4 of 4 with marks set for the length (tuning seeds) **The value's result is withdrawn (2026-12-25)**: with the reward withheld, the same circuit still learns part of the chain, because its signal of a rise fires at any new situation and only the right act brings one. The reward alone is not touched. Controls are running. |

- **The balance sets itself (S01, S02).** One local rule, inhibition that grows until the cells fire at a target rate, sets
  the two inhibitions that a motif by hand needs tuned. Which operator results depends on what is lived: inputs that meet give an AND, inputs that
  come alone give a timer.
- **A token need not be a place (S03).** A new thing recruits some 30 to 50 cells among 800 alike, and one write binds them. One
  fact is recalled at the wired rate (0.97 ± 0.03 for both).
- **A decision can be learned from the reward alone (S04).** Six groups of synapses, equal at the start, come to ask the
  relation first and climb to the type if it fails; median three to four questions. Reward the other order and, on
  the decision alone, that one is learned.
- **A plan can be a wave over learned links (S05).** Nothing says when to pass to the next place. It takes about 0.1 s of simulated time, against 15.5 s
  for the wired stages.
- *(The next point is withdrawn, as is S06's part of the thesis questions below: The value's result is withdrawn (2026-12-25): with the reward withheld, the same circuit still learns part of the chain, because its signal of a rise fires at any new situation and only the right act brings one. The reward alone is not touched. Controls are running.)*
- **A sequence can be learned from its end (S06).** The network learns what each situation is worth, and each choice is paid by the rise it brings, not by the
  reward itself. The signal of a rise moves from the reward to the start of the episode, as dopamine's does in a trained animal. Each choice added costs about 1.4 episodes.
  The value is not shown to be needed: the reward alone also learns twelve, and faster, when its marks are set for that length.

## What it costs

The losses are the useful part: a wired circuit cannot show them, and each can be tested.

1. **Silence is lost first.** Asked for a fact that does not exist, the recruited store answers 0.11 ± 0.05 of the time; the
   wired one never does. In S04 the loss is also where nothing is to be found (0.75 ± 0.13 against 1.00), there by a question given up.
2. **Overload answers wrongly.** Past 18 things and 18 facts the store does not fall silent: at 48, it names another thing 0.34 ± 0.04 of
   the time. Old facts are not lost before new ones.
3. **A useless step is kept if a success follows it.** The network asks again in vain before it climbs, since the reward
   pays both choices: about 2.0 s a level against 1.15 s. Making each choice pay for its wait removes the step in 7 lives of 12, punishing a
   vain choice in 13 of 16, S06's rule in 10 of 16 (both on tuning seeds).
4. **A plan has a short reach.** Places light in the order of their distance for three steps (20, 70, 97 ms), then nearly together. Slowing
   the wave was predicted to lengthen its reach, with a bar set beforehand; over 190 settings it did not. The cause is not known.
5. **Lives differ.** With S04's added rules the result is bimodal: a life learns fully or fails. A wired circuit fails at a line one can
   name; a learned one fails in some lives.

**A reading, not a result.** What is stored, and one choice at a time, come through local learning with small losses. What must be
*ordered in time*, several choices paid by one reward or several steps of a wave, is where it breaks. S06 was aimed there. On a small circuit the order
of choices no longer breaks, up to twelve, once the network also learns what each situation is worth, or once the marks the reward pays are set for the length. In L69's circuit it still does in 6 lives of 16, and the
wave of S05 was not touched.

## What is still designed

| | Learned | Given |
|---|---|---|
| S01 | two mean inhibitions | the column, its target rates, the drive that picks the operator |
| S02 | the operator of each context | which situation this is; a group of cells for each |
| S03 | which cells stand for what, and their links | four areas, novelty, when to write, the relation asked |
| S04 | which of two operations in each of three situations (5 % of the decision's synapses) | the situations, the two channels, the rest of L69 |
| S06 | what each situation is worth, which act in each | the situations, the acts, when a choice is wanted, when the episode ends |
| S05 | places, links, the direction at each place | the tour, the signal that starts the wave and its duration, the pace of the walk |

So the control is not learned: one decision of it is, and a sequence on a small circuit apart. On the ladder of the design document, S03 and S05 stand at level 2 (a generic
pool, contents that find their cells), S04 at the foot of level 3.

## How far it can be trusted

- **Seeds and controls.** Tuning, validation and report seeds are kept apart, and each result has its lesion. Exceptions are in the files: S04's longer life
  is a second look at its report seeds.
- **±20 % of the values, one at a time.** S01 keeps its four operators on 0.98 of the runs, but not when the drive that picks
  the AND or the timer moves. S02 keeps all four on 0.90 of the runs, and its timer falls to 0.25 ± 0.13 with inputs 20 % weaker. S03 loses clearly on 5 settings of 46, S05 on 3 of 54. S04's rule, on the decision alone, learns the useful order in 96 lives of 96 and the reverse one in 85.
- **A second simulator.** On Brian2 (8 seeds), S01 and S02 give the same verdicts. S03 gives 0.885 ± 0.044 against 0.952 ± 0.020 on the GPU, and
  S05's far goals 0.31 ± 0.13 against 0.44 ± 0.11: not told apart, but both lower. S04 was checked on the decision alone; its life in the full circuit
  is **owed**, and so is S05's control without a wave.
- **Scale.** 6 to 48 things and as many facts (13 and 15 on L68's questions), 2 channels, 9 places.
- **Several results failed and are kept**: S04's two attempts to remove the useless step in every life, S05's reading of the wave as a race, and its slowed wave.

## Owed before it is shown

- Brian2: S04's life in L69's circuit (over 5 h as it stands, so to cut down or leave owed); S05's controls; and a word on S03 and S05, which
  both lean lower there on 8 seeds.
- The references below, to be read, and a search for earlier work of this form.
- The share of designed synapses, defined and reported for each experiment: only S04 has a number.
- Where on the map S05's errors fall.

## Against the literature

Every reference here is cited from memory or from an abstract (`docs/positioning.md` marks which), and is to be read before a claim rests on it.

No mechanism is new: inhibitory plasticity (Vogels et al. 2011), assemblies (Papadimitriou et al. 2020; Müller et al.
2020), eligibility traces with a reward (Izhikevich 2007; Frémaux and Gerstner 2016), a planning wave that leaves a direction
(Ponulak and Hopfield 2013), the reward's error of prediction as the one broadcast signal (Schultz, Dayan and Montague 1997; as a spiking actor and
critic, Frémaux, Sprekeler and Gerstner 2013), marks that count only after a while (Yagishita et al. 2014). Learned gating is the subject of PBWM (O'Reilly and Frank 2006).

What may be ours is the comparison: the same capacity wired and learned, on the same questions, so that the price of learning it is measured
capacity by capacity. No search was made for earlier work of this form.

- **For Eliasmith's group:** the SPA solves its weights offline from the function wanted. The question here is which of them
  a local rule can find online, and what is lost.
- **For Dehaene's group:** the developmental reading of the workspace (Volzhenin, Changeux and Dumas 2022) combines local Hebbian learning with a global
  reward. S04 is one operation of a chain learned in that way.

## What a thesis would ask

1. **A sequence of choices in the full circuit.** S04 gave the obstacle in its smallest form: a reward that pays every recent choice does not say which
   one mattered. S06 answers it on a small circuit: twelve choices in a row, 12 lives of 12. Two things are left: the same in the circuit and the world of the
   wired agent, and a rule that holds in every life in L69's circuit, where 6 lives of 16 still go wrong.
2. **Situations found, not named.** S02 and S04 are told which situation this is. Can the recruitment of S03 find it?
3. **A store that knows when it does not know.** Silence is the first thing lost, in two experiments of different kinds.
4. **What ends the order of a wave.** Shared cells, ignition without a goal and speed are ruled out.
5. **The parts together**, in the world the wired agent lives in, with the share of designed synapses reported.
