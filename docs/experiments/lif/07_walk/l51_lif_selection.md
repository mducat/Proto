# Experiment L51a: control by selection, the loop alone on a bench (`l51_lif_selection.py`)

The first half of roadmap item 4 (`docs/design/control_by_selection.md`). From L39 to L50 every command of a walk is
a gate the clock opens at a fixed time for a fixed time, whatever the roles hold, and L46 traced most of the linked
questions ending on nothing to that. Here the commands are chosen by a loop of selection, after the basal ganglia
(Redgrave, Prescott and Gurney 1999), on a bench that stands for L50's step with one relation. L51b puts the loop
on L50's step itself.

## The circuit

**The registers** (L44's, held by firing): the agent, OBJECTS = 6 items; the result, written by `ask`, the agent's
item k answering k + 1 (one fact per object, wired), the last object answering nothing (a dead end). The origin and
the goal are inputs held while a question is on, standing for L45's registers. The hit is L39's: a gate per item,
the result's item released by the goal's.

**The channels.** Each command is a channel: a candidate (`want_x`), driven by its conditions; the candidates in one
winner-take-all (`motifs.selector`, through the new `Net.selector`), the striatum's part; the winner relayed as
`ch_x`, which releases its command's gate from a tonic hold (`cmd_x`, `motifs.gated` on a tonic input), the
pallidum's part. The winner holds by its own excitation (`w_self` 1.0) until a detector of its command's effect,
seen while it is on (`seen_x`, a gate), resets it (`done_x`); a timer per channel (slow synapses from the channel,
about 300 to 400 ms) gives up on it and sets `dead`; an idle timer (`quiet`, fired while no channel is, onto `idle`
through slow synapses) sets `dead` when no channel has been on for about 400 ms.

| Channel | Wins when | Done when | Drives |
|---|---|---|---|
| clear | (walk or carry), and the agent not empty | `ag_off` | the agent's items inhibited |
| restore | walk, the agent empty | `ag_on` | the origin written as agent |
| clear_res | agent and result held, not fresh, walk or carry | `res_off` | the result's items inhibited |
| ask | agent held, result empty, not fresh, walk, carry or dead | `res_on`, which sets `fresh` | the recall gates opened |
| stop | fresh and hit | - | `found`, which shuts every channel |
| go_on | fresh and the result held, no hit, depth left, not carry | `carry` set | `carry` |
| copy | carry, the agent empty | `ag_on`, which resets `carry` and `fresh` | the result written as agent |
| back | dead, or fresh with no depth left | `walk` set | `walk`, one more back |

**The state** the conditions read: detectors of each register whole (`ag_on`, `res_on` excited by every item;
`ag_off`, `res_off` driven by a tonic input and silenced by every item, as L32's detectors of silence); five latches
(`walk`, `fresh`, `carry`, `dead`, `found`); two counters (L21's position registers): the depth, moved by `go_on`
and copied by `copy` done, reset by `restore` done, and the backs, moved by `back` and copied by `restore` done.
At depth DEPTH = 3 (three copies, so paths of up to four steps), `go_on` is shut and a fresh result that isn't the
goal goes to `back`; at BACKS = 2, `exhausted` shuts every channel.

**Not here, left to L51b:** the choice of the relation (one relation on the bench), the marks of what failed (the
bench goes back to the origin and walks the same way again), and loops (a chain can't loop).

A question: `clear_prog` (100 ms), the origin and goal on, `start` (150 ms), then 5 s with nothing from outside.
Six questions a seed: four with a path (C ahead of A by one to four steps) and two without (C behind A, or five
ahead).

## Conditions

| Condition | What changes |
|---|---|
| selection | as above |
| no competition | the winner-take-all's inhibition cut (`w_ie` 0): every candidate whose conditions hold opens its gate |
| no completion | the channels done by their timers alone, tuned to the clock's times (100 ms for the clears, 200 for restore and copy, 300 for ask), whatever the registers hold |
| clock | the reference: the commands given at L50's times by ticks from outside (the relation's ticks left out): clear 100 ms, restore 200, clear the result 100, ask 300, then three times clear, copy 200, clear the result, ask, 50 ms between ticks; the hit still sets `found`, which shuts the ticks |

## Measures

- **linked**: share of the questions with a path that end on `found` held (above 50 Hz over 100 ms), the result read
  at its onset the goal;
- **none**: share of the questions without a path that end without `found`;
- **time**: ms from `start` to `found`, on the linked questions found;
- **overlap**: share of the 10 ms bins before `found` in which two commands or more fire above 30 Hz;
- **stalls**: timers that fired, per question; **backs**: backs per question.

## Results

40 report seeds on the GPU (`L51_GPU=10`, 1 min 58 s for the four conditions on an RTX 4070), six questions a
seed, with standard errors over seeds:

| Condition | Linked | None | Time (ms) | Overlap | Stalls | Backs |
|---|---:|---:|---:|---:|---:|---:|
| selection | 0.99 ± 0.01 | 0.99 ± 0.01 | 1208 ± 48 | 0.05 ± 0.00 | 0.00 ± 0.00 | 0.88 ± 0.07 |
| no competition | 0.06 ± 0.02 | 0.90 ± 0.04 | 508 ± 34 | 0.15 ± 0.02 | 16.48 ± 3.92 | 2.02 ± 0.17 |
| no completion | 0.03 ± 0.01 | 1.00 ± 0.00 | 4002 ± 63 | 0.17 ± 0.01 | 4.76 ± 0.39 | 0.03 ± 0.01 |
| clock | 0.99 ± 0.01 | 1.00 ± 0.00 | 1959 ± 68 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |

Selection is as sure as the clock (0.99 and 0.99 of the paths; not paired, each condition draws its own synapses)
and 0.62 times as slow to the answer (1.2 s against 2.0). The backs, 0.88 a question, are about those needed: a
question without a path (one in three) takes two to stop. Misses: selection one linked question (seed 125, 2 → 5,
nothing found) and one unlinked answered (seed 133, 0 → 5: a walk of five steps, past the depth, the signature of a
depth reset during a walk); the clock one linked question answered with the wrong object (seed 134, 1 → 4: 3).

**The first version** (00ee911, tuned on four seeds), run on Brian2 on the same 40 report seeds, found 0.93 ± 0.02
against the clock's 0.99 ± 0.01. Its misses were then traced on the tuning seeds 0 to 19 (below); the report seeds
were run again only once the tuning seeds gave 0.99 (selection) and 0.97 (clock).

## On the tuning seeds

The first settings were found on tuning seeds 0 to 3 (`L51_SEEDS=tuning L51_N=4`), with a probe of every population in
50 ms bins. What had to change from the motifs' defaults:

- **The latches** (`motifs.latch`): set by pulses of 50 ms, at L32's halt settings (self-excitation 0.6, its
  inhibition 16 mV) they don't hold; with more self-excitation they run up to 300 Hz and a reset of 100 ms at 40 mV
  leaves enough slow excitation to reignite them. A set of 60 mV and a reset of 150 mV both work in 50 to 100 ms.
- **The gates** leaked when a register's item, freshly written at 32 mV, fired at 250 Hz: the copy gate passed the
  result back into the agent and the ask gate the agent into the result, a chain run in one go. A write of 20 mV
  and gates held at 30 mV (relay 8) stop it.
- **The depth counter** moved once and then stuck: its transition gates (L32's pointer, relay 7 mV, hold 10, release
  10) didn't pass an item held at 37 Hz; relay 12, hold 25, release 30, self-excitation 0.7 move it each copy.
- **go_on** first took a slow input from `fresh` so that the hit would come first; its slow excitation outlasted
  `fresh` and copied the same result twice. It now reads `fresh` through a gate released by `res_on`, with the hit's
  inhibition alone keeping it off when the result is the goal.
- **A weak clear** (`L51_WEAK=1`, the clear at 0.4 of its weight) was meant to plant L46's lingering B. On the
  bench it changes nothing, for the clock as for the selection (1.00 against 1.00 and 0.94 on four seeds): the copy's
  write at 20 to 32 mV wins the agent's own competition and silences the old item. L46's lingering B needs more than
  a short clear: in L45's role register the item is held by its read and write gates as well; it is for L51b to show.

**Four rounds on the twenty tuning seeds** (on the GPU, a minute a round, each miss probed on Brian2):

| Round | Selection, linked | What the probe found | The change |
|---|---:|---|---|
| first version | 0.91 ± 0.05 | a spurious back at nearly every step: `fresh`'s onset burst (400 Hz) leaked through the gate meant to pass it only at the last depth; `exhausted` came back at 30 to 45 Hz after `clear_prog` and shut the next question; a walk stuck with no channel on, seen by no timer | the gate read the other way round; the latches reset by `start` too; an idle timer (`quiet`, `idle`) that sets `dead` |
| 2 | 0.95 ± 0.02 | the misses all at the last depth: the depth's own onset burst leaked through the reversed gate, and one back moved the backs' counter two places | the gate held harder; the hit vetoes `back`; the counters' copies shut while their move is on |
| 3 | 0.94 ± 0.02 | `found` never latched, on the questions found as on the others: it vetoed its own setter (`want_stop`, the selector's output, `ch_stop`) before its slow recurrence took, and flickered at 20 to 50 Hz, which the measure (one 10 ms bin above 20 Hz) counted or not | `found` shuts every channel but stop, `clear_prog` every selector output; the measure asks `found` held above 50 Hz over 100 ms; the last depth's gate relays `fresh` held to a result, released by the depth |
| 4 | 0.85 ± 0.04 (clock 0.86) | the measure read the result 90 ms before `found`'s onset, an empty register: most misses "answered 0" | the result read at the onset; the last depth's gate shut by `carry` and `go_on`, while the depth's next place lights early |
| final | 0.99 ± 0.01 (clock 0.97 ± 0.02) | one linked miss left (seed 7, 0 → 4) | |

## What it shows

- **The loop runs a walk with no times given, as surely as the clock.** From `start` alone, with nothing from
  outside for 5 s, the network clears, restores, asks, checks the hit, copies and asks again until the goal, and stops:
  0.99 of the paths of one to four steps found, and 0.99 of the questions without a path left unanswered, after its
  backs. The clock, at L50's times, also finds 0.99.
- **It is faster**: each command lasts as long as its effect takes, 1.2 s to the answer against 2.0 s.
- **Both parts are needed.** Without the competition (0.06), several channels open at once, the timers fire (16 a
  question) and walks break. Without completion (0.03), the channels end at the clock's times but nothing marks a
  result as just taken: `fresh` is set only by the end of `ask`, and the conditions themselves switch `ask` to
  `clear_res` as soon as a result appears; the walk loops between the two.
- **What the bench doesn't test**: none of L46's failures is on it. One relation, registers that silence an old item
  when a new one is written (the weak clear changes nothing), times matched to the commands. Whether selection
  removes the misses L46 traced to fixed times is L51b's question, on L50's step.
- **The loop is fragile in the way L45's circuit was**: four rounds of tuning, each finding a latch or gate that leaked
  on an onset burst or shut itself. Every fix is a wire set by hand.

## Limits

- **A bench, not L50's step**: one relation, facts wired, the origin and goal given as inputs, registers of six
  items. What the loop does to L46's misses is L51b's question.
- **The conditions are wired by hand**, as the clock's times were; learning them (reward-modulated STDP on the
  candidates' inputs) is not tried.
- **The timers are noisy**: one slow synapse each, so a stall comes after 200 to 400 ms depending on the channel's
  rate and the noise. On the bench no timer fired in "selection"; in "no completion" they are the whole mechanism.
- **Checked on Brian2 over 8 report seeds** (100 to 107; the statistical check of `docs/tools.md`, Brian2 with MSVC
  2 min 28 s, the GPU 20 s), paired by seed, Brian2 less the GPU:

  | Condition | Linked, Brian2 | Linked, GPU | Linked, difference | Time, difference (ms) |
  |---|---:|---:|---:|---:|
  | selection | 1.00 ± 0.00 | 1.00 ± 0.00 | +0.000 ± 0.000 | +37 ± 43 |
  | clock | 1.00 ± 0.00 | 1.00 ± 0.00 | +0.000 ± 0.000 | −1 ± 2 |

  The clock gives the same 48 outcomes on both, to the millisecond or nearly; selection 47 of 48, three questions
  differing by more than 200 ms with a different number of backs. The one outcome that differs is the known rare
  fault: on Brian2 seed 103 answers an unlinked question (0 → 5) by a walk of five steps, past the depth, as the GPU
  did on seed 133. It is the circuit's, not the simulator's: about one unlinked question in 40 to 80.
- **Tuned on the twenty tuning seeds in four rounds**, after a first version tuned on four that the report seeds
  contradicted (0.93).
