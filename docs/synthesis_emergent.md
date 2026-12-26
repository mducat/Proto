# Synthesis: from a wired circuit to one that learns its wiring (S01 to S07)

Written 2026-12-25, S07 added on 2026-12-26, for a prospective supervisor. It stands alone; `docs/synthesis.md` gives the wired work it starts
from, `docs/design/emergent_circuits.md` the theory behind it, and `docs/experiments/emergent/` one file per experiment.
Numbers are means with standard errors over 12 seeds never used to tune the circuit they report, unless said otherwise. Outputs are
functional markers; nothing here bears on experience.

## In short

The project has a spiking network that stores facts in one showing, reasons over them, plans and acts. Its control is wired by hand: every
population has a role someone gave it. This raises a fair objection: the function sits in the wiring diagram, and
the neurons only carry it out.

These experiments take the objection as a question. Which of those capacities can come from unnamed cells, local plasticity and one broadcast
signal, and what is lost? The wired circuit gives something rare: a known answer, on the same questions and the
same seeds.

- **What came through:** the four operators the circuits are made of, facts and things with no place of their own, one decision of the control, the order of
  an agent's four acts, and plans one or two steps long.
- **What did not:** plans three steps long or more, and, in L69's circuit, a second decision learned reliably beside the first.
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
| S06 | Can a sequence be learned from one late reward? Twelve choices, on a small circuit | 12 lives of 12, after 12.8 ± 0.3 episodes (a learned worth); none of 12 with the reward withheld | not wired | 0 of 12 with the learned worth frozen. The reward alone: 0 of 12 with S04's rule and values, 4 of 4 with marks set for the length (tuning seeds) |
| S07 | Can the agent's own circuit learn the order of its acts from the need being met? | 12 lives of 12, from need 7.8 ± 0.3 on; then 4.00 ± 0.00 acts a need. Over 48 needs, 12 of 12 learn it and 2 lose it again | 4 acts; 0.07 ± 0.05 s a need less | 0 of 12 with nothing learned, 0 of 12 with the reward withheld. The reward alone, without a learned worth: 6 of 12 |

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
- **A sequence can be learned from its end (S06).** The network learns what each situation is worth, and a choice is paid by the rise it brings and by standing in a situation worth much. Each choice added costs about one episode.
  With the reward withheld nothing is learned; the first version of the rule did learn then, and its result was withdrawn.
  The value is not shown to be needed: the reward alone also learns twelve, when its marks are set for that length.
- **The order holds in the agent (S07).** In a circuit of some 264,000 neurons, with walks of 0.5 to 6 s between acts, the agent comes to go, take, come back and use as the one wired by hand. Here the learned worth does better than the reward alone, 12 lives against 6. **It is not kept for good**: on 12 other lives three times as long, a useless want climbs at the store in 7, and 2 make useless acts again.

![Acts a need along the life, and seconds a need once learned](experiments/emergent/s07_learned_errand.png)

*S07, 12 lives a line, mean and standard error.*

## What it costs

The losses are the useful part: a wired circuit cannot show them, and each can be tested.

1. **Silence is lost first.** Asked for a fact that does not exist, the recruited store answers 0.11 ± 0.05 of the time; the
   wired one never does. In S04 the loss is also where nothing is to be found (0.75 ± 0.13 against 1.00), there by a question given up.
2. **Overload answers wrongly.** Past 18 things and 18 facts the store does not fall silent: at 48, it names another thing 0.34 ± 0.04 of
   the time. Old facts are not lost before new ones.
3. **A useless step is kept if a success follows it.** The network asks again in vain before it climbs, since the reward
   pays both choices: about 2.0 s a level against 1.15 s. Making each choice pay for its wait removes the step in 7 lives of 12, punishing a
   vain choice in 13 of 16, S06's first rule in 10 of 16 (both on tuning seeds; this rule was later found to learn in part without the reward, and was not run again there).
4. **A plan has a short reach.** Places light in the order of their distance for three steps (20, 70, 97 ms), then nearly together. Slowing
   the wave was predicted to lengthen its reach, with a bar set beforehand; over 190 settings it did not. The cause is not known.
5. **Lives differ.** With S04's added rules the result is bimodal: a life learns fully or fails. A wired circuit fails at a line one can
   name; a learned one fails in some lives.
6. **A signal can teach without a reward.** A cell that fires when "something changed" teaches a chain in one or two passes, with no reward, where only the right act changes anything; where a wrong act changes things too, it locks
   most lives in a loop (S06). So a learned rule is judged beside the same life with the reward withheld.

7. **Learning is paid in time.** S07's agent spends 114 ± 8 acts more than the wired one over 16 needs before it is as good, and gives up 3 needs of 192, all among the first two of a life.

**A reading, not a result.** What is stored, and one choice at a time, come through local learning with small losses. What must be
*ordered in time*, several choices paid by one reward or several steps of a wave, is where it breaks. S06 was aimed there. On a small circuit the order
of choices no longer breaks, up to twelve, once the network also learns what each situation is worth, or once the marks the reward pays are set for the length. In the agent's circuit it holds for four acts in every life (S07). In L69's circuit it still broke in 6 lives of 16 with S06's first rule, and the
wave of S05 was not touched.

## What is still designed

| | Learned | Given |
|---|---|---|
| S01 | two mean inhibitions | the column, its target rates, the drive that picks the operator |
| S02 | the operator of each context | which situation this is; a group of cells for each |
| S03 | which cells stand for what, and their links | four areas, novelty, when to write, the relation asked |
| S04 | which of two operations in each of three situations (9.6 % of the decision's synapses) | the situations, the two channels, the rest of L69 |
| S06 | what each situation is worth, which act in each | the situations, the acts, when a choice is wanted, when the episode ends |
| S07 | which of four acts in each of four situations, what each is worth | the situations, the acts, when to choose, the question that finds the store and its key |
| S05 | places, links, the direction at each place | the tour, the signal that starts the wave and its duration, the pace of the walk |

**The innate share** (`docs/design/innate_share.md`) is the share of synapses whose weight the designer set and no rule changes. It is 100 %
in the wired L67 to L69. With learned stores it falls to 21.5 % (S03) and 17.4 % (S05), mostly because whole areas are joined by synapses that may be
written. Where a choice is learned it hardly moves: 99.96 % for S04 in L69's circuit, and 86.8 % for S07's agent against 86.9 % for the wired one, whose
store was plastic already. Contents have left the wiring, control has not. The number does not count what the protocol gives.

So the control is not learned: one decision of it is (S04), and the order of an agent's four acts (S07). On the ladder of the design document, S03 and S05 stand at level 2 (a generic
pool, contents that find their cells), S04 at the foot of level 3.

## How far it can be trusted

- **Seeds and controls.** Tuning, validation and report seeds are kept apart, and each result has its lesion. Exceptions are in the files: S04's longer life
  is a second look at its report seeds.
- **±20 % of the values, one at a time.** S01 keeps its four operators on 0.98 of the runs, but not when the drive that picks
  the AND or the timer moves. S02 keeps all four on 0.90 of the runs, and its timer falls to 0.25 ± 0.13 with inputs 20 % weaker. S03 loses clearly on 5 settings of 46, S05 on 3 of 54. S04's rule, on the decision alone, learns the useful order in 96 lives of 96 and the reverse one in 85.
- **A second simulator.** On Brian2 (8 seeds), S01 and S02 give the same verdicts. S03 gives 0.885 ± 0.044 against 0.952 ± 0.020 on the GPU, and
  S05's far goals 0.31 ± 0.13 against 0.44 ± 0.11: not told apart, but both lower. S04 was checked on the decision alone; its life in the full circuit
  is **owed**, and so are S05's control without a wave, S06 (running) and S07 (its bench only: the agent's life is over 5 h).
- **Scale.** 6 to 48 things and as many facts (13 and 15 on L68's questions), 2 channels, 9 places.
- **Several results failed and are kept**: S04's two attempts to remove the useless step in every life, S05's reading of the wave as a race, and its slowed wave.

## Owed before it is shown

- Brian2: S06, 19 lives that end as on the GPU, its bar missed by one measure (five more lives owed); S07's bench; S04's life in L69's circuit (over 5 h as it stands, so to cut down or leave owed); S05's controls; and a word on S03 and S05, which
  both lean lower there on 8 seeds.
- The references below, to be read, and a search for earlier work of this form.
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
   one mattered. S06 answers it on a small circuit: twelve choices in a row, 12 lives of 12, none without the reward. S07 does it in the wired agent's own circuit, for its four acts: 12 lives of 12, two of 12 longer ones losing it later. What is left: an order that changes with the need or during a life, longer errands, and a rule that holds in every life in L69's circuit, where 6 of 16 went wrong with S06's first rule.
2. **Situations found, not named.** S02 and S04 are told which situation this is. Can the recruitment of S03 find it?
3. **A store that knows when it does not know.** Silence is the first thing lost, in two experiments of different kinds.
4. **What ends the order of a wave.** Shared cells, ignition without a goal and speed are ruled out.
5. **The parts together**, in the world the wired agent lives in, with the innate share reported.
