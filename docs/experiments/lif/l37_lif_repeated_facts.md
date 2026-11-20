# Experiment L37: facts met more than once, on recruited units (`l37_lif_repeated_facts.py`)

L36 stored each fact once. A fact met again should find its unit rather than take a second, and being learned
again should not blur what is known. Here every fact is stored twice, and L36's chains run on what was learned.

## What failed, on an audit of the storing

On 4 seeds, with each fact stored twice and L36's pools:
- **Learning again blurred the associations**: 61 of 192 pairs answered right after the second storing. The
  unit matching the pair fires at about 30 Hz, too weakly to silence the other units as a unit driven by its
  fresh latch does (150 to 250 Hz). The associations, learning in one go (`a_plus` 0.5), bound units firing at
  2 to 7 Hz to the fact's object.
- **The residual didn't stop a second recruitment.** With 18 units, a pair met again took a second unit 58 % of
  the time. The units' direct inhibition of the residual can't tell a unit answering its whole pair (about 30
  Hz) from one answering half of it (under 10). Raised to 100 mV it blocked 88 % of the repeats, but shut the
  residual for 20 % of new pairs, which half-matching units now silenced.

## The circuit (L36's, and)

- **Learning that needs a high postsynaptic rate.** The triplet rule potentiates in proportion to the square of
  the postsynaptic rate (Pfister and Gerstner 2006). With `a_plus` at 0.1 rather than 0.5, for the pools'
  synapses and for the associations, a unit driven by its latch still learns its pair in one storing, and a
  unit firing at a few Hz barely does.
- **A detector of a pair known** (`pp_known`, `ap_known`; `recruited_pool(..., w_known=16)`): the units excite
  it and it shuts the residual. Its threshold tells a unit answering its whole pair from one answering half.
  On the audit: a repeat took a second unit 16 % of the time, a new pair found the residual shut 6 % of the
  time, and 188 of 192 pairs were answered right.
- **18 units by pool**, for 12 pairs by role: room for a second unit per pair, so that what the residual saves
  can be seen.

The rest is L36's: L32's program on L34's pools, the commitment only while bound. The trials are L32's, every
fact stored twice: all twelve, then all twelve again in the same order.

## Conditions

| Condition | What changes |
|---|---|
| twice | facts stored twice, learning at `a_plus` 0.1, the detector of a pair known |
| one-shot | facts stored twice, L36's learning (`a_plus` 0.5) |
| no residual | as twice, the units' path to the residual removed: a pair met again is recruited again |
| once | facts stored once, learning at `a_plus` 0.1 |
| conjunctions | L30's conjunctions, facts stored twice |

Measures: L32's, and units per pair (the units committed at the end, per pair stored; 1 is a unit each).

## Results

20 seeds on the GPU (`L37_GPU=34`, the 100 runs as three networks, 60 minutes), with standard errors over seeds.

| Condition | One step | Mixed 2 | Mixed back 2 | There and back | Alternating 3 | Dead end |
|---|---:|---:|---:|---:|---:|---:|
| twice | 0.97 ± 0.01 | 0.88 ± 0.04 | 0.85 ± 0.05 | 0.82 ± 0.05 | 0.82 ± 0.06 | 0.90 ± 0.04 |
| one-shot | 0.33 ± 0.04 | 0.07 ± 0.02 | 0.03 ± 0.03 | 0.03 ± 0.02 | 0.01 ± 0.01 | 0.27 ± 0.04 |
| no residual | 0.49 ± 0.04 | 0.20 ± 0.03 | 0.17 ± 0.03 | 0.25 ± 0.04 | 0.12 ± 0.03 | 0.29 ± 0.04 |
| once | 0.96 ± 0.02 | 0.81 ± 0.05 | 0.86 ± 0.04 | 0.78 ± 0.04 | 0.70 ± 0.06 | 0.91 ± 0.03 |
| conjunctions | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.98 ± 0.02 | 0.98 ± 0.01 | 1.00 ± 0.00 |

| Condition | Step 1 | Later | Stopped | Kept | Invented | Nothing | Units per pair |
|---|---:|---:|---:|---:|---:|---:|---:|
| twice | 0.97 ± 0.01 | 0.85 ± 0.04 | 1.00 ± 0.00 | 0.85 ± 0.03 | 0.01 ± 0.01 | 0.06 ± 0.03 | 1.10 ± 0.01 |
| one-shot | 0.30 ± 0.04 | 0.16 ± 0.02 | 0.98 ± 0.01 | 0.28 ± 0.01 | 0.10 ± 0.04 | 0.03 ± 0.03 | 0.97 ± 0.03 |
| no residual | 0.50 ± 0.03 | 0.26 ± 0.01 | 0.95 ± 0.01 | 0.33 ± 0.01 | 0.30 ± 0.05 | 0.01 ± 0.01 | 1.49 ± 0.00 |
| once | 0.95 ± 0.02 | 0.79 ± 0.04 | 1.00 ± 0.00 | 0.80 ± 0.03 | 0.02 ± 0.01 | 0.17 ± 0.04 | 0.95 ± 0.01 |
| conjunctions | 1.00 ± 0.00 | 0.99 ± 0.01 | 1.00 ± 0.00 | 0.99 ± 0.00 | 0.00 ± 0.00 | 0.01 ± 0.01 | 1.75 ± 0.00 |

Brian2 stays the reference. Seed 0 of "twice" on Brian2 (Cython, 67 minutes): step 1 0.97, later steps 0.87,
invented 0.00, nothing 0.03, 1.08 units per pair; the same seed on the GPU: 1.00, 0.97, 0.00, 0.00, 1.04. The
two agree within about two chains of 36.

## What it shows

- **A fact met again consolidates rather than blurs.** Stored twice, the chains are a little surer than
  stored once with the same learning: later steps 0.85 against 0.79, and fewer silences (0.06 against 0.17).
  Learning that needs a high rate takes a little less from one storing (L36, learning in one go, gave 0.89
  later steps from one storing), and gains it back from the second.
- **Learning in one go doesn't survive repetition.** With L36's learning, the second storing spreads the
  binding through the associations, and the chains fall to 0.01 to 0.33.
- **The residual saves units.** With it, the pairs met again took 0.10 units more per pair; without it, every
  free unit was taken (1.49: the pool full). Without it the chains fall too (0.12 to 0.49) and dead ends are
  answered at their third step (invented 0.30); how the extra units do that isn't analysed here.
- **The conjunctions stay the surest** (0.98 to 1.00), with 1.75 units wired per pair stored.

## Limits

- **Twice, not often.** Facts met many times, or met again with a change (a fact revised), aren't tested.
- **The residual's choice is a threshold**: a pair met again still takes a second unit about one time in ten,
  and a new pair is refused one time in twenty (on the audit).
- **Below the conjunctions** at later steps (0.85 against 0.99).
- **L36's limits otherwise hold**: the phases cued from outside, nothing frees a unit, the pool sized by hand,
  L32's clock.
- **Settings by hand**: `a_plus` 0.1 and the detector's 16 mV were found on the audit (4 seeds).
