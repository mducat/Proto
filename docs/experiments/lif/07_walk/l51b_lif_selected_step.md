# Experiment L51b: L50's step run by control by selection (`l51b_lif_selected_step.py`)

Roadmap item 4, design `docs/design/control_by_selection.md`. L51a showed on a bench of one relation that a loop of
selection runs a walk with no times given, as surely as the clock and faster. L51b puts the same loop on L50's step
itself, on L45's circuit with no setting of it changed: each tick input of L50's clock (`t_clear_agent`, `t_restore`,
`t_rel1`, `t_clear`, `t_ask2`, `t_take`, `t_copy`) is driven from inside by the command of a channel. Every T gate,
and all that L42 to L45 wired onto them, stays as it is. After `start` nothing is given until `found` or `exhausted`.

## The circuit

The detectors, latches, counters, selector and timers are L51a's (`l51.SEL`, `l51.LATCH`, `l51.COUNTER`, ...), on
L45's role registers: `ag_on/off` over the agents, `rel_on/off` over the relations, `res_on/off` over the result,
`roles_off` silenced by every agent, patient and relation item.

| channel | wins when | done when | drives |
|---|---|---|---|
| clear | walk or carry, the roles or relation not empty | roles_off seen | t_clear_agent, t_clear_rel |
| restore | walk, the roles empty | ag_on seen | t_restore |
| choose | agent held, relation empty, not fresh, walk or carry | rel_on seen | t_rel1 (the relation the pointers at the agent lead to) |
| clear_res | agent and relation held, not `cleaned`, not fresh | its own timer (sets `cleaned`) | t_clear |
| ask | agent and relation held, `cleaned`, not fresh | res_on seen (sets fresh) | t_ask2, t_take |
| go_on | a fresh result, no hit, depth left, not carry | carry set | carry |
| copy | carry, the roles empty | ag_on seen | t_copy |
| back | dead, or fresh at the last depth | walk set | walk |

The stop is L39's: the hit read while T_ask2 is on sets `found`, which resets L42's `run` and so shuts every T gate.
`choose` stalls when no pointer leads from the agent: `dead`, then `back`, which restores the origin and walks again
(no mark of what failed, as L51a); after BACKS = 2 backs, `exhausted`. DEPTH = 3 copies: walks of up to 4 steps.

What L50's circuit asked for beyond L51a's loop (each found on the tuning seeds, below):

- **The loop armed by L42's `run`.** Unarmed, it ran during the wave: the origin lit `choose`, whose t_rel1 kept the
  wave from spreading, and no pointer was learned (map 0.0 against L50's 1.0). A latch of its own faded within a
  second and stopped the walks still going, so `disarmed` (tonic minus run) vetoes every candidate and channel.
- **The result is never seen empty.** L45's result register reads the facts with no ask as soon as the agent is held
  (the agent itself, from the restore) and once the relation is (its patient), at 40 to 80 Hz. `clear_res` therefore
  runs once between choose and ask and ends on its own timer, like the clock's tick; `res_on` is read through deafer
  detectors (3 and 2 mV, `DETECT_RES`), so that only an answer asked for (95 to 125 Hz) counts as one. It is the one
  command not ended by its effect.
- **Every other tick silenced while a channel is on.** T_ask2 and T_take outlived the ask by 80 ms, into go_on and
  clear, and a hit read then reset run.
- **The effect seen through stronger holds** (`SEEN`, 50 mV against L51a's 30): `ag_on` at 110 to 135 Hz leaked through
  seen_restore and seen_copy while other channels ran; the false dones reset carry and fresh and copied the backs.
- **A channel held only while wanted** (`unwanted_x`, tonic minus want_x, on the channel and its selector output): a
  selector output came back after clear ended and asked with nothing wanting the ask.
- **The counters' transitions shut while their first place is set**, and their gates held harder (40 against 25 mV):
  start drove backs_0 hard enough to leak through the transition's hold, and one back counted for two.
- **carry's own inhibition weaker** (`CARRY_IE` 8 against 16): its set lasts 20 ms (carry ends go_on at once).
- **A slow clear is no dead end**: with carry held the roles took 150 to 180 ms to be seen empty, the timer set dead,
  and a back undid the step about to be copied.
- The commands drive the tick inputs at 8 mV (at 20 the T gates ran at 270 Hz against the clock's 50; at 4 fewer
  paths were found, 0.04 against 0.12 at that stage).

## Conditions

- **selection**: as above.
- **no teacher**: L42's lesion, no pointer is set: `choose` always stalls, every walk ends on nothing.
- **no completion**: every channel ended by its timer alone (L51a's clock weights), never by its effect.

## Measures

L50's (linked, wrong, unlinked, farther, steps, loops, map, crossed, extra), from the relation held at each `ask`
since the last `restore` up to `found` held (a 100 ms mean above 50 Hz), plus *time* (ms from start to found, on the
paths found) and *backs* per question. Means over seeds with standard errors. Through the suite on "as tuned",
"mirror" and "three steps", paired against L50 by seed.

## On the tuning seeds

Selection, linked (paths of the fewest steps found), on tuning seeds 0 to 3 unless said, on the GPU:

| version | change | linked |
|---|---|---|
| 48ceb73 | first run | 0.00 (no relation written: the loop ran during the wave) |
| b091ec2 | armed at start, ticks at 8 mV | 0.00 (map 1.00; clear_res never ended) |
| 0986191 | deafer result detectors | 0.12 ± 0.07 |
| c7fbaa4 | result emptied before choose | 19 of 68 questions |
| 3d3c3d7 | clear_res between choose and ask, on its timer | 0.51 ± 0.15 |
| 917545e | armed by run; counters' first place | 0.58 ± 0.13 |
| eadc008 | other ticks silenced; stronger seen holds | 0.60 ± 0.10 |
| f2f0cb2 | channels held only while wanted | 0.80 ± 0.08; on 20 seeds 0.78 ± 0.05 |
| 86042d5 | selector released too; carry_ie 8 | 0.53 ± 0.09 (a slow clear set dead) |
| 421ad5f | clear's timer sets no dead | 0.88 ± 0.07; on 20 seeds 0.84 ± 0.03 |
| cb5759f | run reset by exhausted held, not its remains | 0.90 ± 0.05 |

On the 20 tuning seeds at 421ad5f: selection 0.84 ± 0.03 (farther 0.78 ± 0.06, wrong 0.04 ± 0.01, 1863 ± 47 ms,
0.51 ± 0.09 backs), no teacher 0.00 ± 0.00, no completion 0.13 ± 0.03 (2729 ± 282 ms, 4.25 ± 0.82 backs).

## Results

Through the suite on the 40 report seeds (100 to 139), on the GPU in batches of 8, at cb5759f: 2 h 47 min for the
three tasks and three conditions. Means over seeds with standard errors; `none` is the linked questions per seed that
end on nothing.

| task | condition | linked | wrong | farther | loops | time (ms) | backs | none |
|---|---|---|---|---|---|---|---|---|
| as tuned | selection | 0.78 ± 0.03 | 0.06 ± 0.01 | 0.70 ± 0.05 | 0.01 ± 0.00 | 1822 ± 35 | 0.65 ± 0.15 | 3.02 ± 0.42 |
| | no teacher | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | 4.09 ± 0.35 | 17.62 ± 0.15 |
| | no completion | 0.12 ± 0.02 | 0.08 ± 0.01 | 0.03 ± 0.02 | 0.11 ± 0.02 | 3088 ± 303 | 4.35 ± 0.52 | 14.32 ± 0.41 |
| mirror | selection | 0.82 ± 0.02 | 0.06 ± 0.01 | 0.74 ± 0.05 | 0.01 ± 0.00 | 1877 ± 57 | 0.63 ± 0.12 | 2.48 ± 0.37 |
| | no teacher | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | 4.03 ± 0.36 | 17.55 ± 0.15 |
| | no completion | 0.16 ± 0.02 | 0.08 ± 0.01 | 0.00 ± 0.00 | 0.11 ± 0.02 | 3131 ± 267 | 4.47 ± 0.56 | 13.80 ± 0.43 |
| three steps | selection | 0.69 ± 0.05 | 0.11 ± 0.04 | – | 0.01 ± 0.01 | 2763 ± 90 | 0.94 ± 0.24 | 0.70 ± 0.16 |
| | no teacher | 0.00 ± 0.00 | 0.00 ± 0.00 | – | 0.00 ± 0.00 | – | 4.20 ± 0.47 | 3.10 ± 0.31 |
| | no completion | 0.04 ± 0.02 | 0.09 ± 0.04 | – | 0.15 ± 0.03 | 5354 ± 1012 | 4.74 ± 0.68 | 2.73 ± 0.31 |

The map is 1.00 ± 0.00 (0.00 with no teacher), crossed 0.08 to 0.09 and extra 0.00 to 0.02 in every row: the wave is
L50's. The unlinked column is empty: the suite's questions are all linked.

**Systematicity** (mirror against as tuned, question by question, 692 pairs): selection +0.035 ± 0.021, agreement
0.73 ± 0.03 against 0.70 ± 0.02 by chance (L50: 0.73 against 0.70); no completion +0.037 ± 0.020, 0.80 against 0.80.

**Against L50** (its suite run, condition "repeated step", paired by seed; linked questions L50 found and lost here,
and the reverse):

| task | selection | no teacher | no completion |
|---|---|---|---|
| as tuned | −0.016 ± 0.020 (lost 82, gained 78) | −0.798 ± 0.029 | −0.676 ± 0.033 |
| mirror | +0.002 ± 0.019 (lost 62, gained 66) | −0.815 ± 0.024 | −0.656 ± 0.031 |
| three steps | +0.053 ± 0.057 (lost 14, gained 23) | −0.634 ± 0.053 | −0.594 ± 0.055 |

## What it shows

- **The loop runs L50's step with no times given, as well as the clock.** Paired by seed, the paths found differ from
  L50's by −0.016, +0.002 and +0.053, each within its standard error, on the three tasks; L50's clock gave every tick
  its time, here nothing is given after `start`. It is wrong about as often on two steps (0.06 against L50's 0.07
  and 0.08) and somewhat less on three (0.11 ± 0.04 against 0.16 ± 0.04), and loops far less (0.01 against L50's
  0.07 to 0.10; not traced).
- **It is not faster here.** 1.8 s for paths of two steps and 2.8 s for three: L51a's gain in time (1.2 s against
  2.0) does not carry over, since L45's registers are slower to be seen in their state than the bench's (a clear with
  the carry held takes 150 to 180 ms to be seen) and clear_res runs on a time.
- **Completion by the effect seen is what makes it work.** With every channel on its timer (L51a's clock weights),
  0.12, 0.16 and 0.04 of the paths, 11 to 15 % of the walks looping, four to five backs a question.
- Which paths are missed agrees between the mirror and the task as tuned no more than chance allows, as L50's.

## Limits

- **A hit read before the ask.** At the goal the answer that leaks into the result is already the goal: `hit_sum` is
  on before any ask, `hit_now` leaks through its gate at 10 to 35 Hz, and L42's `found` flickers: too weak to latch,
  strong enough to reset `run` (15 mV in L42), which shuts the ask before T_ask2 fires. 2 of 68 questions on the
  tuning seeds. Mending it means changing L42's stop, left alone here.
- **clear_res ends on a time.** The one command not ended by its effect, since L45's result is never seen empty.
- The rest are L51a's: no mark of what failed (a back may walk the same way again), BACKS and DEPTH fixed.
