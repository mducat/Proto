# Experiment L52a: the three times of binding cued by the network (`l52_lif_selected_binding.py`)

Roadmap item 5, design `docs/design/binding_by_selection.md`. L42 stores a fact "A r B" on one of L36's recruited
units in three times given from outside (`store`, then `bind`, `teach`, `see_patient`; `see_agent`; `teach_self`,
`see_self`), each with its duration and the learning switch set by hand. L52a drives those cue inputs from inside, by
the channels of L51's loop of selection: after a fact's cues, nothing is given but a window of 3000 ms with learning on.
Since a binding changes weights, which no spike shows while it runs, each time is followed by a **check**: one end of
the link lit alone, the time done if the other end fires. No questions are asked (storage alone; L52b, the storage
before L51b's walk, is to come).

## The circuit

L42's circuit, unchanged, with L51's detectors, latches, counters, selector, timers and gates (`l51.SEL`, `l51.LATCH`,
`l51.GATE`, `l51.CMD`, ...) on its registers: `ag_on`, `pat_on`, `rel_on` over the roles and relations, `fresh_on`
over the pool's fresh latches; `x_seen`, `h_seen` the fresh unit's comparator and inhibition (each through a gate
by its fresh latch), `climb_on` the agent's own climb (through a gate by the agent's item).

`storing` is a latch set by the fact held (agent, patient and relation all on) and reset by the next fact's clear,
and while the roles are empty. Per time t (patient, agent, self): `tried_t`, set when its bind ends; `t_bound`, set
when its check sees its effect.

| channel | wins when | drives | done when |
|---|---|---|---|
| recruit | storing, no unit fresh | `store` | fresh_on seen |
| bind_patient | a unit fresh, not tried_patient | `bind`, `teach`, `see_patient` | its timer (sets tried) |
| bind_agent | tried_patient, not tried_agent | `bind`, `teach`, `see_agent` | its timer |
| check_patient | tried_patient and tried_agent, not patient_bound | `see_patient` | the fresh comparator seen (x_seen) |
| check_agent | patient_bound and tried_agent, not agent_bound | `teach`, the places shut | the agent's climb seen |
| bind_self | agent_bound, not tried_self | `bind`, `teach_self`, `see_self` | its timer |
| check_self | tried_self, not self_bound | `see_self` | the fresh inhibition seen (h_seen) |

The two binds of the patient and the agent run back to back before their checks, as in L42 (`teach` on through both).
A check ended by its timer fails: it resets its time's `tried` mark, so that the time is bound again, and moves a
counter of rehearsals; after REHEARSE = 3 the fact is given up. `self_bound` or `given_up` vetoes every candidate and
channel. Each channel silences the cues it does not drive.

What L42's circuit asked for beyond L51's loop (each found on the tuning seeds, below):

- **The cues driven near L42's rates.** At 20 mV the commands drove them at 250 Hz against L42's 50: `bind` hushed
  the fresh comparator past its teacher, and the link from the patient's place was never learned. At 5.5 mV they run
  at 60 to 85 Hz (at 4 the channels chopped).
- **The marks reset while the roles are empty**, not only by the clear (400 mV): their slow recurrence outlasted its
  100 ms and they came back together, so the next fact was taken as stored.
- **Every other unit hushed through the whole storing** (its own fresh latch vetoing its hush at 150 mV), and every
  unit once the fact is stored or given up (`rest`, as L42's rest has learning off). Without them the patient's place
  woke the unit of an earlier fact with the same patient, whose agent's climb the fresh comparator learned (crossed 0.36
  on 8 seeds, on the out links), and stored units fired in later facts.
- **check_agent drives the teacher without `bind`**, whose hush outweighed the teacher, depressed by the two binds
  before: the fresh comparator fired at 1 to 6 Hz and the check looped with bind_agent to the window's end.
- **A check given time for its cues to rise** (its timer about 200 ms): at 100 ms it ran out before them.
- **The candidates of the two later checks on firmer gates** (hold 50 mV): a mark held at 300 Hz passed the 30 mV hold
  alone, and a failed check_patient stayed wanted and held the selection.
- **A fail's count moved once**: the move ended by its copy (`failed_end` inhibits `failed`), as one fail counted three.

## Conditions

- **selection**: as above.
- **given times**: L42's schedule (the loop's `storing` lesioned): the control with the times given.
- **no check**: each check passes on its timer, never on its effect, and resets nothing: one pass a time, cued.
- **no completion**: every channel on its timer (L51's clock weights), never on its effect, and no fail.

## Measures

L42's **map** (share of facts whose unit has its three links right) and **crossed** (share with another object's
weight above a fifth of the right one's), **units** (committed per pool per fact, L36), and per fact **ms** (from
`storing` on to `self_bound` held), **rehearsals** (a tried mark set again after 100 ms off) and **given up**. Means over
seeds with standard errors.

## On the tuning seeds

Selection, on the GPU, tuning seeds 0 to 3 unless said:

| version | change | map | crossed |
|---|---|---|---|
| 67a577f to fb86d1d | first version, timers charged | 0.00 to 0.04 | |
| 54a4a56 | marks emptied by the clear | 0.04 (they came back after it) | |
| 212a2e2 | binds before checks; marks reset while the roles are empty | 0.15 ± 0.02 | 0.33 ± 0.15 |
| 6d5a296 | bind_agent shorter; given up stops the loop | 0.00 (the in link never learned) | 0.17 ± 0.10 |
| bd16dc7 | cues at 5.5 mV (60 to 85 Hz) | 0.65 ± 0.05 | 0.42 ± 0.08 |
| 3199fdc | check_agent's hush; a failed check's mark reset | 0.83 ± 0.07 | 0.38 ± 0.13 |
| 077c849 | checks given time (8 seeds) | 0.88 ± 0.02 | 0.36 ± 0.05 |
| 144ad02 | rest once stored (8 seeds) | 0.88 ± 0.02 | 0.15 ± 0.05 |
| f2fc52b | others hushed through the storing (8 seeds) | 0.86 ± 0.03 | 0.00 ± 0.00 |
| af5d678 | hush vetoed harder, fail onto the count at 40 mV (8 seeds) | 0.82 ± 0.07 | 0.00 ± 0.00 |
| 4419903 | check_agent without `bind` (8 seeds) | 0.95 ± 0.02 | 0.00 ± 0.00 |
| f9d84c2 | the check candidates' gates firmer (20 seeds) | 0.94 ± 0.01 | 0.01 ± 0.01 |

A window of 4500 ms instead of 3000 (at f2fc52b) changed nothing (0.85 ± 0.04): the facts missed were looping, not
short of time. On the 20 tuning seeds at f9d84c2: given times 1.00 ± 0.00 (crossed 0.08 ± 0.02), no check
0.95 ± 0.02 (1745 ± 29 ms), no completion 0.93 ± 0.02 (1469 ± 40 ms), selection 1512 ± 31 ms.

## Results

On the 40 report seeds (100 to 139), on the GPU in batches of 8, at 37a1e54 (selection, no check, no completion: 43 min)
and 71a2b31 (given times, the circuit unchanged since: 61 min for the four conditions). 12 facts a seed. Means over seeds
with standard errors.

| condition | map | crossed | units | ms | rehearsals | given up |
|---|---|---|---|---|---|---|
| selection | 0.95 ± 0.01 | 0.01 ± 0.00 | 0.99 ± 0.00 | 1495 ± 28 | 0.51 ± 0.06 | 0.00 ± 0.00 |
| given times | 0.99 ± 0.00 | 0.08 ± 0.01 | 1.00 ± 0.00 | – | – | – |
| no check | 0.95 ± 0.01 | 0.01 ± 0.00 | 0.99 ± 0.00 | 1759 ± 25 | 0.47 ± 0.05 | 0.00 ± 0.00 |
| no completion | 0.93 ± 0.01 | 0.02 ± 0.01 | 0.99 ± 0.00 | 1405 ± 25 | 0.42 ± 0.04 | 0.00 ± 0.00 |

**Paired by seed**, selection minus each (map): given times −0.037 ± 0.011 (selection better on 2 seeds, worse on 15,
equal on 23), no check −0.002 ± 0.010 (9, 8, 23), no completion +0.021 ± 0.018 (15, 10, 15).

- **Facts not stored at the window's end**: selection 13 of 480 (5 in check_patient, 3 in bind_patient, 2 in
  bind_agent, one each in check_agent and bind_self, one given up, the only one of the run); no check 16 (11 in
  bind_self or check_self); no completion 7.
- **Time to stored**: selection median 1370 ms, 90th percentile 1984, max 2970; no check 1660, 2190, 3030; no
  completion 1270, 1840, 2970. L42's given times take 1400 ms from the end of the cues.
- **Crossed**: selection 3 facts (two of them two facts recruited onto one unit, s121, in all four conditions); no
  check 4; no completion 12 (8 of them facts sharing a unit); given times 39, 37 on the out links.
- The rehearsals column does not separate the conditions: no check, which cannot rehearse, counts 0.47, so about half
  a set a fact is a mark's flicker, not a time bound again. The counter's `failed` moved on no fact of the run.

## What it shows

- **The network can cue a fact's three times of binding itself, nearly as surely as the hand-set schedule.** With
  nothing given after the cues but the window, 0.95 of the facts get their three links right, against 0.99 with L42's
  times (paired −0.037 ± 0.011), in 1.5 s a fact, and with fewer crossed links (0.01 against 0.08): the hush of the
  other units through the storing, and the rest after it, do what L42's rest with learning off did, and more.
- **The check is what ends a time, not what makes it right.** Ended by their effect, the checks take 260 ms less a fact
  than on their timer (no check, 1495 against 1759 ms), for the same map (−0.002 ± 0.010). A check that fails does reset
  its time, and a time is then bound again; but on these facts the first pass almost always works, and the loop gives
  up one fact in 480. What rehearsal would buy cannot be read here: its measure is noisy and few checks fail.
- **Completion by the effect seen is not needed here as it was for the walk** (L51b's 0.78 against 0.12): every channel
  on its timer stores 0.93 (+0.021 ± 0.018 for selection, within its errors), faster (1.4 s), but crosses more links
  (0.02 against 0.01, two units shared by several facts). The binds end on their timers in every condition, so what
  completion governs is only the recruit and the checks.
- Rehearsal until a link works is a functional marker of learning by use (§9.3, §9.4), not evidence of experience; here
  it is barely exercised.

## Limits

- **The binds end on their timers.** The weight a bind changes is not seen while it binds; its duration (about 300,
  280 and 170 ms) is set by hand, as L42's three times were, and the checks only catch a bind too short afterwards.
- **The learning switch stays outside**, one context on through the window (no longer one per time), and is on
  during the checks: the hush of the other units is what keeps them from learning, not the switch.
- **The order of the times is wired** into the candidates (patient, agent, self), as the design said.
- **13 facts of 480 are not stored in the window**, mostly a check_patient whose fresh unit is weak (its fresh latch
  at 36 Hz against 43 to 52, x_seen 14 to 16 Hz): its fail resets the mark but at 1 to 5 Hz moves no count, so the
  fact is neither stored nor given up.
- **The rehearsals measure counts the marks' flicker** (0.47 with no check), and the counter seldom moves: whether the
  loop gives up when it should is untested.
- Two facts recruited onto one unit (s121 and others) cross in every condition: L36's recruitment, not the loop.
- **The units' readouts are not measured, and they leak.** With learning on through the window, a unit already
  stored, woken by an object it shares with the fact being stored, and the next unit to be recruited, learn that fact's
  roles on their readouts (`ag`, `pa`): by the last fact 2 to 5 objects a role a unit. The map, which reads the wave's
  links only, does not see it; the walk does (L52b, where every unit but the fresh one is silenced through the storing
  and every unit once stored).
- Not checked on Brian2.
