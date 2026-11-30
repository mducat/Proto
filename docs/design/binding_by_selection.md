# Design: the three times of binding cued by the network (roadmap item 5)

A plan for the experiment after L51 (control by selection, `docs/design/control_by_selection.md`), to agree on
before it is built. Base circuit: L42's storage (L36's recruited units, L42's wave learned per unit), as L45 and
L50 inherit it, and L51's loop. Nothing here is run.

## The problem

L51 took the clock out of the walk: after `start`, nothing is given. Storing a fact still runs on a schedule given
from outside. For each fact "A r B" (L42, `phases_of`):

| time | inputs given | ms | what it does |
|---|---|---:|---|
| the cues | A as agent, r, B as patient | 200 each | the roles held |
| rest | | 100 | |
| recruit | `store` | 300 | a residual fires if no unit holds the pair; one unit wins and is marked fresh (L34) |
| first time | `bind`, `teach`, `see_patient`, learning on | 300 | the unit fires its comparator; the patient's place is seen and binds to it |
| refresh | `bind`, A again, learning off | 100 | the agent, faded on some draws (49 to 14 Hz), shown again (L42) |
| second time | `bind`, `teach`, `see_agent`, learning on | 200 | the agent is seen by its climb: the comparator binds to it |
| third time | `bind`, `teach_self`, `see_self` | 200 | the unit fires its inhibition; the agent's place is seen and binds to it |
| rest | learning off | 200 | |

Six cue inputs, a learning switch and seven durations, all set by hand. Each link binds because its two ends fire
together in its time only; a time too short leaves a link weak, one too long or overlapping binds the wrong ends
(crossed 0.71 when the agent was shown within the times, not 0.06). The roadmap puts this debt first among those
left ("the clock, `explore` and the three times"): it is the nearest to how a fact is learned, and the unit's fresh
latch, or the pair's own arrival, could cue it.

## The idea in one paragraph

Each time becomes a channel of L51's loop: a candidate driven by detectors of state, one winner, its command the
cue inputs it used to be given, held until its effect is seen. What is new is the effect. A walk's command changes
activity (a role filled, a result held), which a detector sees. A binding changes weights, which no spike shows
while the time runs. So each time is followed by a **check**: its two ends' link tried alone, the teacher off.
The patient's place is lit with `teach` off, and the time is done if the comparator fires from it. The first time
is then repeated if the check fails, up to a few times, and the fact is marked stored once its three checks pass.
This is rehearsal until the link works, and it gives what L51 used for its stops: a done seen, a stall that fails.

## The parts

### What starts it

A **fact present** detector: the agent, relation and patient registers all held (L51's `ag_on`, `rel_on`, and a
`pat_on` over the patients) while no unit is fresh and the loop is armed for storage. It plays `start`'s part: it
sets a latch `storing`, which arms the storage loop as L42's `run` armed L51b's walk.

### The channels

| channel | wins when | command (inputs it drives) | done when |
|---|---|---|---|
| recruit | storing, no unit fresh | `store` | a fresh latch on (`fresh_on`, over the pool's fresh latches) |
| bind_patient | a unit fresh, not `patient_bound` | `bind`, `teach`, `see_patient` | its own timer (the link can't be seen while it binds) |
| check_patient | after bind_patient, not checked | the patient's place lit, `teach` off | the unit's comparator fires (`patient_bound`) or its timer (fail) |
| bind_agent | `patient_bound`, not `agent_bound` | `bind`, `teach`, `see_agent` | its timer |
| check_agent | after bind_agent | the comparator driven, `teach` off | the agent's climb fires (`agent_bound`) or fail |
| bind_self | `agent_bound`, not `self_bound` | `bind`, `teach_self`, `see_self` | its timer |
| check_self | after bind_self | the agent's place lit, `teach_self` off | the unit's inhibition fires (`self_bound`) or fail |
| done | `self_bound` | releases the roles; `storing` reset | the roles empty |

A failed check sets a latch `weak`, which makes the bind channel of the same time win again; a counter of
rehearsals (L51's position register) gives up after REHEARSE = 3, and marks the fact as not stored. The learning
switch stays on through the bind channels and off through the checks; in this first version it is given from
outside as "a fact is being learned" (below).

### The refresh

L42 showed the agent again because it faded before the third time. Here the check of the agent's place (before
bind_self) sees it: if `ag_on` is low, a `refresh` channel wins. What it drives is the open question: there is no
copy of the agent at storage time (L51b's restore copies from the origin, a question's register). The first
version keeps the refresh as an input the channel calls for (the outside world asked to show A again, which is
what a learner can do: look again), and counts how often it is called.

## What stays outside

- The facts themselves: the three cues, from the world.
- The learning switch, as one context ("learning") on for the whole storage of a fact, no longer one per time. To
  take it inside later, the bind channels could release a modulatory population whose spikes gate plasticity; the
  simulator's `learning` is a shared variable, not a population, so that is a change to the core, not to wiring.
- `explore`, which the walk's wave also takes from outside (the next debt).
- The order of the three times, which is wired into the candidates (patient, agent, self). It is L42's order,
  needed since each link uses the one before.

## The experiments

**L52a, the storage alone.** L42's circuit and facts, stored by the loop; no questions. Measures: L42's map (share
of facts whose unit has its three links right), crossed, units per pair (L36), the time a fact takes, rehearsals
and refreshes per fact, facts given up. Conditions, each with its lesion:

- **selection**: as above;
- **given times**: L42's schedule (the control: the loop removed);
- **no check**: each bind channel done on its timer and never checked, one pass a time (what rehearsal adds);
- **no completion**: every channel on its timer (L51's lesion).

Tuned on the tuning seeds, reported on the report seeds, on the GPU, with standard errors over seeds.

**L52b, the whole.** L52a's storage before L51b's walk, through the suite ("as tuned", "mirror", "three steps"),
paired by seed against L51b (the storage on L42's times). Then nothing of a question's storage or walk is timed
from outside but the facts, the learning context and `explore`.

## What success would show

That a fact's three links can be learned in the order and for the time the network sees it needs, with a check
standing for the effect a weight change does not show, as surely as the hand-set schedule (L52a's map against
L42's 1.00). Rehearsal until the link works is also a functional marker of learning by use (§9.3, §9.4: not
evidence of experience).

## Open questions

1. **The checks may teach.** A check lights one end with learning off. If learning must stay on through a fact
   (the switch as one context), the check's coincidence could strengthen or cross links. First version: learning
   off during the checks (a second outside switch, counted as debt), and a probe with it on.
2. **What a check reads.** The comparator firing from the patient's place alone needs a threshold between a link
   learned and none (L42's map uses 1 mV on the weight). It will be set on the tuning seeds, from the rates.
3. **The refresh** (above): an input called for, until there is a store to restore the agent from.
4. **Time.** L42 stores a fact in 1.4 s after its cues. Checks add about 100 ms each; rehearsals more. The run of a
   seed (12 facts on "as tuned") grows accordingly.

## References

- L34, L36: recruitment and the commitment while bound. L42: the three times, the map. L51: the loop of selection.

## Status

L52a built and reported (`docs/experiments/lif/07_walk/l52_lif_selected_binding.md`): map 0.95 ± 0.01 on the report
seeds against L42's given times 0.99. Departures from the plan above: the binds of the patient and the agent run back
to back before their checks (`teach` on through both, as in L42); check_agent drives `teach` alone, without `bind`;
the learning switch is on through the window, checks included, and the other units are hushed through the storing
instead (open question 1); the refresh was not built (the map is 0.95 without it).

L52b built and reported (`docs/experiments/lif/07_walk/l52b_lif_selected_storage_walk.md`): through the suite on the
report seeds, linked 0.71, 0.67 and 0.50 against L51b −0.074, −0.151 and −0.189, the given-times control as L51b.
Departures: `asking`, a latch set by the questions, disarms the storage; every unit but the fresh one is silenced
through the storing and every unit once stored (the readouts leaked, which the map does not see); `bind` is driven at
4.5 mV against the other cues' 5.5.
