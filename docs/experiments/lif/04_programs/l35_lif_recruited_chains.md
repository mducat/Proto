# Experiment L35: L32's programs on recruited units (`l35_lif_recruited_chains.py`)

L31 to L33 chain recalls on L30's conjunctions: a unit per pair (relation, object), wired in advance. L34 bound
the same facts with units recruited by use, less surely (0.81 to 0.86 against 1.00). Here L32's programs run on
them. A step reads a unit recruited when its fact was stored, and a chain reads several in turn, so an error at
one step carries to the next.

## The circuit (L32's, and)

- **L34's two pools** in place of L30's conjunctions: `pp` for the agents, `ap` for the patients, 12 units each,
  as many as the pairs stored. They come in through a hook in L30's net (`binding`), which L31's and L32's pass
  on (`l32.net_of(..., binding=...)`). Without it, L30 to L32 build their conjunctions as before, the same
  circuits (`tests/test_net.py`).
- **The inputs `store` and `wipe`**, as in L34.
- **The pools' settings are L34's**, with the commitment set harder (4 mV against 2) and one unit per fact
  held harder (80 mV against 60). On probes of 3 to 4 seeds, a unit was recruited for four facts in a row (its
  committed latch never set) and two were recruited for one fact; with these settings, first steps rose from
  0.78 to 0.89 on those seeds.

The rest is L32's: the program, the pointer, the clock from outside, the commands and the halt. The clock is
L32's rather than L33's so that the binding is the only change.

## Trials, conditions and measures

L32's: twelve facts, then 36 chains per seed of six programs. A fact is stored in L34's two phases:
- clear (100 ms), rest (50);
- the relation (200), rest (100);
- the first object with its role's cue (200), rest (100), the second (200), rest (100);
- recruit (`store`, 300), bind (learning on, 300), rest (200).

`wipe` empties the committed latches at the start.

| Condition | What changes |
|---|---|
| recruited | as above |
| conjunctions | L30's conjunctions, on the same trials (L32's circuit, facts stored in two phases) |
| no commitment | a unit taken can be taken again |

## Results

20 seeds on the GPU (`L35_GPU=30`: the 60 runs as two networks of 30, 13 minutes), with standard errors over
seeds.

| Condition | One step | Mixed 2 | Mixed back 2 | There and back | Alternating 3 | Dead end |
|---|---:|---:|---:|---:|---:|---:|
| recruited | 0.70 ± 0.06 | 0.42 ± 0.06 | 0.46 ± 0.06 | 0.46 ± 0.06 | 0.28 ± 0.06 | 0.66 ± 0.04 |
| conjunctions | 0.98 ± 0.02 | 0.97 ± 0.02 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.97 ± 0.02 |
| no commitment | 0.13 ± 0.03 | 0.02 ± 0.01 | 0.00 ± 0.00 | 0.02 ± 0.01 | 0.01 ± 0.01 | 0.08 ± 0.02 |

| Condition | Step 1 | Later | Stopped | Kept | Invented | Nothing |
|---|---:|---:|---:|---:|---:|---:|
| recruited | 0.70 ± 0.04 | 0.43 ± 0.04 | 1.00 ± 0.00 | 0.52 ± 0.04 | 0.03 ± 0.02 | 0.05 ± 0.01 |
| conjunctions | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.99 ± 0.00 | 0.98 ± 0.01 | 0.02 ± 0.02 | 0.01 ± 0.00 |
| no commitment | 0.13 ± 0.01 | 0.15 ± 0.01 | 1.00 ± 0.00 | 0.21 ± 0.01 | 0.02 ± 0.01 | 0.12 ± 0.02 |

Brian2 stays the reference. Seed 0 of "recruited" on Brian2 (Cython, 49 minutes) gave first steps 1.00 and
later ones 0.87, against 0.58 and 0.40 for the same seed on the GPU, a gap never seen between them in L32 to
L34. So seeds 1 to 4 were run on both (Brian2 in parallel, 54 minutes):

| Seed | Step 1, Brian2 | Step 1, GPU | Later, Brian2 | Later, GPU |
|---|---:|---:|---:|---:|
| 0 | 1.00 | 0.58 | 0.87 | 0.40 |
| 1 | 0.89 | 0.92 | 0.33 | 0.60 |
| 2 | 0.89 | 0.94 | 0.50 | 0.73 |
| 3 | 0.61 | 0.78 | 0.47 | 0.40 |
| 4 | 0.67 | 0.56 | 0.43 | 0.27 |
| mean | 0.81 ± 0.07 | 0.76 ± 0.08 | 0.52 ± 0.09 | 0.48 ± 0.08 |

Neither does better: on seeds 1 to 4 the GPU is ahead as often as behind. The two draw the same synapses but
not the same noise, and here the noise decides whether a committed latch sets or a fact recruits two units,
events that change a pair's answer for every chain that reads it; a seed's score swings with them.

## What it shows

- **The program runs on recruited units, but each step is less sure, and a chain multiplies it.** First steps
  are right at 0.70, later ones at 0.43. Whole chains are right from 0.70 (one step) down to 0.28 (three).
  That is about what steps of 0.65 to 0.70 compound to. With the conjunctions, the same trials give L32's
  0.97 to 0.99.
- **The control is untouched.** The network stops after the last slot (1.00) and at a dead end, and makes
  nothing up after it (invented 0.03). What fails is the content: an answer wrong rather than missing
  ("nothing" 0.05). A pair gives the same wrong answer every time it is asked, so the error was written when
  its fact was stored.
- **The steps are less sure than L34's questions** (0.70 against 0.81 to 0.86). The pools hold exactly the
  pairs stored (12 of 12). On the probes, a fact that recruited two units left the last facts without one;
  a pool of 16 didn't clearly help on four seeds. The probe seeds were also luckier than the twenty (first
  steps 0.89 against 0.70).
- **Without commitment, nothing chains** (0.00 to 0.13): one unit takes every pair, as in L34.

## Limits

- **The chains need a sharper binding than recruitment gives.** The pool's errors are written at storage: a
  committed latch that doesn't set, a fact that recruits two units. A chain reads them as it would read a
  right answer. Until a step is about as sure as a conjunction's, the conjunctions stay the code of the
  chains.
- **L34's limits hold**: recruitment cued from outside, a pair stored twice taking a second unit, nothing
  freeing a unit, the pool sized by hand.
- **On L32's clock only**: L33's, from inside, isn't combined with it.
- **Settings by hand**, on probes of 3 to 4 seeds that turned out luckier than the twenty.
