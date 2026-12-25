# Experiment S06: a sequence of choices learned from one late reward (`experiments/emergent/s06_learned_sequence/`)

S04 learned one decision from a reward that comes after the answer. The reward paid every choice still marked, so a useless
step before a success was paid too, and the rules added against it worked in some lives only. Here the network has to learn four
choices in a row, paid once at the end.

## The question, the prediction and the bar (written on 2026-12-25, before any run)

*Left as written. What was added after the first runs is in the next section.*

**The task.** The order of acts the wired agent has written in its circuit (L128, L129: `fetching`, `grasping`, `homing`,
`applying`). A key lies somewhere and a door is shut. Four acts are always possible: go to the key, grasp, go to the
door, apply. Four situations: away from the key with empty hands; at the key; holding it, away from the door; holding it at the
door. In each, one act leads on. The others change nothing, or undo: leaving the key for the door goes back to the first situation.
The reward comes 1 s after the door opens, and nothing else tells the network how it did.

**The mechanism.** The reward no longer pays the marks itself. A group of cells (`value`) learns what each situation is
worth; two groups fire when that worth rises (`better`) or falls (`worse`), a reward counting as a rise. `better` pays the marks and
`worse` takes from them, for the choices and for `value` alike. This is the temporal-difference account of dopamine (Schultz, Dayan and
Montague 1997; a spiking actor and critic: Frémaux, Sprekeler and Gerstner 2013; both from memory).
Marks last 1 s in place of S04's 5: a choice is paid by the situation it leads to, not by the reward.

**What is given:** the situations, the channels, the wiring that turns `value` into its change. **What is learned:** 16 weights
(situation to act) and what each situation is worth.

**Predictions**

1. With `value`, a life ends opening the door in four acts. With S04's rule (`marks alone`, 5 s) fewer lives do, since it pays the useless acts
   too; with marks as short as here and no `value` (`short marks`), the last choices are learned and the first are not.
2. The sequence is learned from its end: the last choice settles first, the first one last.
3. The signal moves: `better` fires at the reward in the first episodes, and at the start of the episode in the last ones.
4. In L69's circuit, where S04's reward pays the vain ask and the climb alike, the same rule removes the useless step in every life:
   asking again in vain leads nowhere better, so nothing pays it.

**The bar.** Values are chosen on tuning seeds 0 to 7. The report seeds are run once, and only if on seeds 12 to 19 at least 7 lives of 8 end
*settled* (over the last ten episodes, less than half an act more than four on average) and the rule beats `marks alone` by over 2 standard errors, seed
by seed. For the fourth prediction the bar is S04.5's: 15 lives of 16 without the useless step, and none whose weights die out.

**What would count against it.** `marks alone` does as well: then four choices do not need a value. Or the lives stay as different as S04.3's:
then the prediction error does not cure what S04 found.

## Added after the first runs (2026-12-25): the length of the sequence

Two tuning seeds of eight episodes showed S04's rule coming down to four or five acts already: four choices may not need a value, which would fail the
first prediction above. The question becomes how long a sequence each rule can learn, so chains of N situations are added to the door:
four acts possible in each, one leads on, the others only lose time.

**Prediction, before any run on a chain.** Under S04's rule a choice gains weight only if what the reward pays, fading with the mark (5 s), is more than the
mark's cost: about 8 s before the reward with S04's values (5 s x ln(20 spikes x 0.0001 / 0.0004)). A step takes about 0.85 s and the reward comes 1 s after the last, so its reach is about
8 choices: chains of 4 are learned, of 8 barely, of 12 not from their start. With `value` the reach has no such bound: a chain of 12 is learned, in more
episodes than one of 4.

**What would count against it.** The plain rule learns 12 as well as 4; or `value` fails at 12 as well.
