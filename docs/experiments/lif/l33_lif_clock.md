# Experiment L33: the clock inside the network (`l33_lif_clock.py`)

In L32 the network held the program of a chain and stepped through it, but the beat came from outside: eight
pulses per cycle (copy, clear the relation, the relation, clear, ask, take, next, settle), the same at every
step, with their lengths and the rests between them. Here the network makes them. A ring of phases, one at a
time, each lasting its own time and handing over to the next, and the pulses are read from the phases.

## The circuit (L32's, and)

- **The clock** (`clk`), a new motif, `phase_ring`: fourteen phases, the cycle of L32's clock. They are a
  rest, copy, a rest, clear the relation, the relation, a rest, clear, a rest, ask, ask and take, a rest,
  next, a rest, settle.
  - Each phase holds by slow self-excitation through **depressing synapses** (Tsodyks and Markram 1997). As
    their resources run down, the phase collapses by itself.
  - Its inhibitory population keeps its rate moderate, silences every other phase, and **holds the next one
    off**. The stronger that hold, the later the phase collapses: 4 mV gives about 100 ms, 16 mV about
    200 ms.
  - Its slow excitation of the next phase **outlasts that inhibition** when it collapses, and carries the
    next phase on as the inhibition lifts. The last phase carries the first on.
  - `start` sets the first phase; `clear_prog` stops the ring.

  No timer is coded: a phase lasts as long as its own synapses take to run down.
- **The pulses** (`t_*`): populations now, no longer inputs, each driven by its phases (`t_ask` by ask and by
  ask-and-take). They open L32's gates through `run`, as the inputs did. Three things make them look like the
  inputs L32 was tuned on, a square pulse near 47 Hz:
  - **Slow synapses** from the phase: a phase's rate falls as its synapses run down, and a fast relay went
    out halfway through it. With slow synapses the pulse holds, and starts about 50 ms after its phase.
  - **The next phase's inhibition** ends the pulse.
  - **An inhibition of its own** (`t_*_cap`) caps its rate, whatever its phase's.
- **One of L32's settings changes**: what should answer silences a detector of silence by 12 mV, against 8.

A chain is L32's, but the object is given before `start`, which now starts the clock as well as `run` and the
pointer:
- clear (100 ms), rest (50);
- each slot of the program (200), rest (100);
- the object given (200), rest (100);
- start (200), then the network runs for 10 s, until the next chain clears it.

L32's rests of 50 ms are 100 here, the shortest phase the ring gives well, and ask-and-take is 150 against
100: the slow pulse of `take` starts late.

## Trials and measures

The facts, the programs and the measures are L32's: twelve facts of two relations, then 36 chains per seed
(six programs from each of six objects). The cycles are found from the clock's own phases: the dominant phase
every 10 ms, above 15 Hz. While a phase hands over, the one before can lead again for a bin; that is not
counted as a step back.
- **An answer:** the object whose answer population fires most over the last 150 ms of the cycle's
  ask-and-take phase, above 5 Hz, counted only if the network asked.
- **The result:** read over the 150 ms after the fourth cycle's settle phase.

Of the clock:
- **Cycle:** the mean length of a cycle, from one copy phase to the next, over a chain's first four cycles.
- **Jitter:** the standard deviation of a phase's length across the cycles, averaged over the phases.
- **Clock ok:** the share of chains whose clock ran four cycles, every phase in order.

## Conditions

| Condition | What changes |
|---|---|
| clock | as above |
| no hold-off | no phase holds the next off (its hold removed) |
| open ring | the last phase doesn't carry the first on |
| no carry-on | no phase carries the next on (its forward excitation removed) |

## Results

20 seeds on the GPU (`L33_GPU=40`: the 80 runs as two networks of 40, 16 minutes), with standard errors over
seeds.

| Condition | One step | Mixed 2 | Mixed back 2 | There and back | Alternating 3 | Dead end |
|---|---:|---:|---:|---:|---:|---:|
| clock | 0.98 ± 0.01 | 0.89 ± 0.04 | 0.95 ± 0.02 | 0.93 ± 0.04 | 0.87 ± 0.04 | 0.93 ± 0.04 |
| no hold-off | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.01 ± 0.01 |
| open ring | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no carry-on | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |

| Condition | Step 1 | Later | Stopped | Kept | Invented | Nothing |
|---|---:|---:|---:|---:|---:|---:|
| clock | 0.98 ± 0.01 | 0.92 ± 0.02 | 0.99 ± 0.01 | 0.92 ± 0.02 | 0.03 ± 0.02 | 0.07 ± 0.02 |
| no hold-off | 0.02 ± 0.01 | 0.00 ± 0.00 | 0.99 ± 0.01 | 0.17 ± 0.01 | 0.00 ± 0.00 | 0.99 ± 0.01 |
| open ring | 0.99 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.20 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 |
| no carry-on | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.10 ± 0.02 | 0.00 ± 0.00 | 1.00 ± 0.00 |

The clock (in the chains' first four cycles; "open ring" and "no carry-on" run fewer):

| Condition | Cycle (ms) | Jitter (ms) | Clock ok |
|---|---:|---:|---:|
| clock | 1988 ± 10 | 8.9 ± 0.1 | 1.00 ± 0.00 |
| no hold-off | 982 ± 1 | 4.0 ± 0.0 | 1.00 ± 0.00 |
| open ring | | | 0.00 ± 0.00 |
| no carry-on | | | 0.00 ± 0.00 |

Each phase's length under "clock" (ms, over seeds), against L32's: rest 158 ± 3 (150), copy 207 ± 4 (200),
rest 82 ± 1 (100), clear the relation 100 ± 1 (100), the relation 208 ± 3 (200), rest 85 ± 1 (100), clear
100 ± 1 (100), rest 102 ± 1 (50), ask 209 ± 2 (200), ask and take 161 ± 3 (100), rest 89 ± 1 (100), next
200 ± 3 (200), rest 85 ± 1 (50), settle 203 ± 2 (200).

Brian2 stays the reference. Seed 0 of "clock" on Brian2 (Cython, 57 minutes) gives the same clock as on the
GPU: 2005 ms a cycle against 1999, a jitter of 8.3 ms against 8.4, every clock in order. The task differs:
later steps 0.93 against 0.77, step 1 1.00 on both, chains 0.83 to 1.00 against 0.67 to 1.00. The two draw
the same synapses but not the same noise, and on this seed the noise decides a few early halts. Both lie
within the spread of the 20 seeds on the GPU (later steps 0.92 ± 0.02, a standard deviation of about 0.09
across seeds).

## What it shows

- **The network keeps its own time.** Every chain's clock ran its four cycles with every phase in order, at
  1988 ± 10 ms a cycle, against 1950 for L32's. A phase varies by 9 ms from one cycle to the next, and each
  lands within 10 ms of the length it was given, except the two that were lengthened on purpose.
- **The program runs on it**, a little less well than on the clock from outside:
  - first steps 0.98, later steps 0.92 (L32: 1.00 and 0.98);
  - chains of one to three steps right at 0.87 to 0.98 (L32: 0.97 to 1.00);
  - the halt as before: stopped 0.99, invented 0.03.

  The steps lost are mostly steps with no question asked ("nothing" 0.07). The chain stopped early: one of
  the detectors of silence fired with the program not done.
- **Each part of the ring is needed for what it does.**
  - With no hold-off, the phases rush on: each lasts about 70 ms, the cycle halves (982 ms), and almost
    nothing is asked (step 1 0.02). The pulses don't have time to rise.
  - With the ring open, the clock runs once and stops. The first step is right (0.99), and nothing is
    asked after it.
  - With no carry-on, the first phase ends and nothing follows: no pulse, no question.

  These are lesions of the clock alone; the rest of the circuit is L32's.

## What had to be found

The ring was found on probes of the ring alone, on the GPU (6 seeds, 10 s, many settings at once):
- **Phases with timers failed.** In the design first proposed, each phase drove a timer through slow
  synapses, which set the next phase and reset its own. With τ = 100 ms, a delay of 200 ms needs a drive
  just above threshold, so the delay jitters. The next phase also had to be established before the timer
  stopped. Either the timer was cut off too early and the next phase died, or it fired on, and the phases
  ran together at 300 Hz.
- **Phases with depressing self-excitation worked** at the first settings tried in the right range: every
  transition in order on every seed. A phase's length was set by how long it holds the next off, within 5 to
  18 ms of its target.

The pulses were found on probes of 3 seeds (8 chains), then 4 seeds (36):
- **A pulse as a plain relay of its phase** started while the previous phase still led, and ran at 50 to
  200 Hz. At 200 Hz, `T_copy` set the end detector at the first copy and the chain stopped. Hence the edge
  (the next phase's inhibition) and the cap.
- **A fast relay followed its phase's rate as it fell**, and went out in the middle of ask: the question
  started late, and the dead-end detector read the late answer as silence. Hence the slow synapses.
- **Cut by both neighbours, `take`'s pulse barely passed**: ask leads into ask-and-take, and the slow pulse
  had not risen when ask's inhibition cut it. Hence the next phase only, and a longer ask-and-take.
- **The end detector fired at a copy** on some seeds, with the operation of the slot pointed at on. That is
  the change to L32's silence weight.

## Limits

- **The clock's cycle is the one L32's was**, written as the phases' holds. The network makes the beat; it
  doesn't choose it. The cycle is the same at every step, whatever the step needs.
- **The clock runs on whether or not the chain needs it.** `halt` shuts `run`, which shuts the pulses, but
  the ring goes on until `clear_prog`.
- **L32's settings were tuned for square pulses** and the network's pulses aren't square. The relays were
  shaped toward them (slow synapses, an edge, a cap), and one of L32's weights changed.
- **Settings by hand**, found on probes of a few seeds. The ring's settings worked at the first try in the
  right range; the pulses' took several probes.
- **Small and easy**, as L30 to L32: seven objects, two relations stored, three slots, no branching.
