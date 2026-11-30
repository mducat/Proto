# Experiment L52b: L52a's storage by selection before L51b's walk (`l52b_lif_selected_storage_walk.py`)

Roadmap item 5, design `docs/design/binding_by_selection.md`. L52a cued a fact's three times of binding by a loop
of selection, on L42's storage alone. L52b puts that loop on L51b's circuit (L50's step walked under L51b's loop,
on L45's registers): each fact stored by the loop from its cues and a window of 3000 ms with learning on, then L51b's
questions asked and walked as in L51b. Nothing of a fact's storage is given but its cues and the window, nothing of a
walk but its cues and `start`: what stays outside is the facts, the learning context and `explore`.

## The circuit

L51b's circuit (its "selection") with `l52.storage` on it: L52a's channels, detectors, marks and checks, its selector
`ssel`, its detectors of the agent and the relation L51b's own (the same items at the same weights). Beyond L52a:

- **The storage disarmed while questions are asked**: `asking`, a latch set by each question's `clear_prog`, resets
  `storing` and vetoes every storage candidate and channel; the hush of the other units through the storing would
  otherwise hold the wave down. L51b's loop is armed by L42's `run` (set by `start`) and off through the storage.
- **Every unit but the fresh one silenced through the storing**, outside the recruit, and every unit once the fact is
  stored (`quiet_j` onto the pools' units). With learning on through the window, a stored unit woken by an object it
  shares with the fact being stored, and the next unit to be recruited, learned that fact's roles on their readouts
  (`ag`, `pa`): by the last fact 2 to 5 objects a role a unit, and in the walk two units of an agent answered weakly
  where one should, so that no relation was chosen (paths 0.57 against L51b's 0.83 on 8 tuning seeds). Silencing only
  the committed units left 7 units of 12 with a readout too many.
- **`bind` driven at 4.5 mV**, the other cues at L52a's 5.5. At 5.5 it ran at 60 to 100 Hz against L42's 33 to 56, its
  hush held the fresh comparator under its teacher through much of bind_patient (3 to 34 Hz against 77 to 256), and on
  some units the link from the patient's place reached 3 to 5 mV (L42's 15): the wave stopped there and set no pointer.
  At 4.5, 35 Hz, the links are distributed as with the given times (0.15 under 10 mV in both).

## Conditions

- **selection**: both loops.
- **given times**: L42's schedule for the storage (L52a's `storing` lesioned), L51b's walk: the storage loop removed,
  its circuit present and unarmed. L51b's own lesions of its "selection" (its timers' links) are kept under this
  condition too: dropped at first, clear_res's timer set `dead` on every walk and no path was found.

## Measures

L51b's (linked, wrong, farther, steps, loops, time, backs, map, crossed, extra, from the relations held at each ask
since the last restore), and L52a's per fact: *store ms* (from `storing` on to `self_bound` held) and *given up*. *Leaks*: the share of
facts whose unit, in either pool, has a second object above 5 mV on its readout (`pa` for `pu`, `ag` for `au`).
Through the suite on "as tuned", "mirror" and "three steps", paired by seed against L51b's suite run (its selection).

## On the tuning seeds

Selection, as tuned, 8 tuning seeds, on the GPU:

| version | change | linked | against given times |
|---|---|---|---|
| d0fe718 | first version | 0.57 ± 0.06 | (given times broken: 0.00) |
| 23713a3 | L51b's lesions kept under given times | | given times 0.76 ± 0.05 (L51b 0.83) |
| 7e04139 | committed units silenced through the storing | 0.58 ± 0.06 | −0.182 ± 0.093 |
| 48278e4 | every unit but the fresh one, and all once stored | 0.61 ± 0.08 | −0.154 ± 0.039 |
| 6070aa8 | `bind` at 4.0 mV | 0.64 ± 0.06 | −0.109 ± 0.079 |
| 1096b9a | `bind` at 4.5 mV | 0.68 ± 0.07 | −0.069 ± 0.033 |

A longer bind_patient (timer 0.055) brought the links from the patient's place back but broke the map (0.58); a
stricter check (seen 4 mV) weakened them (0.29 under 10 mV). Windows of 2000 ms stored a sixth of the facts less.

## Results

Through the suite on the 40 report seeds (100 to 139), on the GPU in batches of 8, at 1096b9a: 3 h 14 min for the
three tasks and two conditions. Means over seeds with standard errors; `none` the linked questions per seed that end
on nothing.

| task | condition | linked | wrong | farther | loops | map | crossed | time (ms) | backs | store ms | none |
|---|---|---|---|---|---|---|---|---|---|---|---|
| as tuned | selection | 0.71 ± 0.03 | 0.11 ± 0.01 | 0.53 ± 0.06 | 0.03 ± 0.01 | 0.98 ± 0.01 | 0.01 ± 0.00 | 1891 ± 39 | 0.81 ± 0.10 | 1411 ± 23 | 3.77 ± 0.39 |
| | given times | 0.79 ± 0.02 | 0.05 ± 0.01 | 0.69 ± 0.05 | 0.02 ± 0.01 | 0.99 ± 0.00 | 0.09 ± 0.01 | 1817 ± 38 | 0.72 ± 0.13 | – | 3.23 ± 0.34 |
| mirror | selection | 0.67 ± 0.03 | 0.13 ± 0.02 | 0.63 ± 0.05 | 0.04 ± 0.01 | 0.97 ± 0.01 | 0.01 ± 0.01 | 1997 ± 61 | 0.77 ± 0.12 | 1421 ± 26 | 3.67 ± 0.37 |
| | given times | 0.79 ± 0.03 | 0.07 ± 0.01 | 0.63 ± 0.06 | 0.02 ± 0.01 | 0.99 ± 0.00 | 0.11 ± 0.01 | 1855 ± 43 | 0.70 ± 0.11 | – | 2.90 ± 0.43 |
| three steps | selection | 0.50 ± 0.06 | 0.13 ± 0.05 | – | 0.06 ± 0.03 | 0.98 ± 0.01 | 0.01 ± 0.00 | 3013 ± 181 | 1.37 ± 0.25 | 1411 ± 23 | 1.20 ± 0.22 |
| | given times | 0.70 ± 0.04 | 0.05 ± 0.02 | – | 0.02 ± 0.02 | 0.99 ± 0.00 | 0.09 ± 0.01 | 3079 ± 237 | 1.31 ± 0.39 | – | 0.85 ± 0.18 |

No fact was given up in any task. Extra pointers: selection 0.15 to 0.26, given times 0.03 to 0.09.

**Against L51b** (its suite run, selection, paired by seed; linked questions L51b found and lost here, and the reverse):

| task | selection | given times |
|---|---|---|
| as tuned | −0.074 ± 0.031 (lost 146, gained 82) | +0.007 ± 0.025 (lost 99, gained 100) |
| mirror | −0.151 ± 0.036 (lost 180, gained 83) | −0.024 ± 0.026 (lost 101, gained 79) |
| three steps | −0.189 ± 0.063 (lost 38, gained 13) | +0.015 ± 0.063 (lost 23, gained 21) |

**Systematicity** (mirror against as tuned, 692 pairs): selection −0.043 ± 0.030, agreement 0.63 ± 0.03 against
0.59 ± 0.02 by chance; given times +0.003 ± 0.028, 0.70 against 0.67.

## Why the walk loses paths (tuning seeds)

Traced on the 16 tuning seeds, as tuned, on the GPU; paired by seed against the circuit reported above.

- **The readouts leak more after the selection**: 0.073 ± 0.015 of the facts have a unit that answers a second object,
  against 0.026 ± 0.016 with the given times (linked 0.67 ± 0.04 against 0.80 ± 0.04). The seeds with a leak lose
  about 0.22 of their paths.
- **Where**: with the selection, a second fresh latch lights in a fact's recruit 13 times in 192 facts, never with the
  given times: 6 times in the same millisecond as the first (the candidates' hold-off too late), 7 times 60 to 75 ms
  after it, while `store`, driven by the recruit's command, runs on until bind_patient silences it and the first
  fresh latch sags. The unit lit fires for 10 to 20 ms at 2 to 5 Hz and, learning on, takes the fact's patient (or
  agent) onto its readout at full weight; it is the next free unit, so the next fact's readout answers two objects.
- **Common to both conditions**: on two seeds (5 and 8) an `au` unit is not committed and is recruited again for two or
  three later facts.

What was tried, against the reported circuit (linked 0.672, leaks 0.073, extra 0.16):

| change | linked | leaks | extra | map |
|---|---|---|---|---|
| bind_self longer (its timer's weight halved) | +0.014 ± 0.034 | | | |
| recruitment (residuals, candidates) shut while storing, but in the recruit | +0.000 ± 0.050 | +0.008 ± 0.026 | +0.259 ± 0.123 | −0.036 ± 0.013 |
| shut by `store` after the recruit (vetoed by it) | +0.012 ± 0.012 | +0.000 ± 0.000 | +0.000 ± 0.000 | +0.000 ± 0.000 |
| fresh latch's hold-off `w_once` 160 (80) | +0.060 ± 0.039 | −0.010 ± 0.007 | +0.264 ± 0.161 | −0.016 ± 0.008 |
| fresh latch's recurrence 1.2 (0.8) | −0.639 ± 0.036 | +0.898 ± 0.019 | +0.081 ± 0.107 | −0.953 ± 0.017 |

Shut while storing, the recruitment, released at the recruit, lit two candidates at once; shut by `store`, it hardly
ever engaged on the selection and, with no recruit channel under the given times, shut all their recruitment (linked
about 0). The fresh latches at 1.2 hold for good and every fact crosses. None was kept: the circuit is the one reported.

## What it shows

- **Nothing of a question's storage or walk is now timed from outside but the facts' cues, the learning context and
  `explore`, and the walks still find most paths**: 0.71, 0.67 and 0.50 on the three tasks, with each fact stored in
  1.4 s and none given up.
- **But the storage by selection costs the walk**: against L51b, −0.074, −0.151 and −0.189, and it is wrong about twice
  as often (0.11 to 0.13 against 0.05 to 0.07). The map is intact (0.97 to 0.98) and links cross less than with the
  given times (0.01 against 0.09 to 0.11): what the map reads is right, what the walk also uses is not as good.
- **The control is clean**: with the storage loop present but its times given, L52b does as L51b on every task
  (+0.007, −0.024, +0.015).
- What the walk lost on the tuning seeds came from learning the map does not read: the readouts of units other than
  the fresh one (now silenced), and links from the patient's place strong enough to rank first but too weak for the
  wave to cross. The extra pointers (0.15 to 0.26 against 0.03 to 0.09) say that some of it remains.

## Limits

- **The walk after storage by selection is below L51b's**, by 0.07 to 0.19, with twice the wrong answers. On the
  tuning seeds, readouts leak three times as often as with the given times, from a second unit lit in the recruit;
  no change tried closed it. The map, L42's measure, does not see what is lost.
- **Learning is on through each fact's window**, the switch outside; what keeps the rest of the circuit from learning
  is silencing (the other units, every unit once stored), which grew with each leak found.
- `bind` is driven at its own weight (4.5 mV) against the other cues' 5.5, set by hand for L42's rates; the binds still
  end on their timers, as in L52a.
- `asking`, the storage's disarm, is a latch set by the questions' `clear_prog`: the storage must come before the
  questions, as in L42's runs.
- A batch of 8 copies peaks at 23.6 GB of host memory (every spike kept), so batches cannot grow on a 32 GB machine.
- Not checked on Brian2.
