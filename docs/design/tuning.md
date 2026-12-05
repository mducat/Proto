# Tuning a circuit's values

How the values of a spiking-core experiment are set from L66 on, and why. The tool is `proto.lif.lang.runner.tune`
(`docs/tools.md`), the seeds are in `src/proto/lif/config.py`.

## What went wrong by hand

L65 has about fifteen `?L65_*` knobs. Each was set by trying a few values on the eight first tuning seeds and keeping
the one whose table looked best, one knob after the other. On those eight seeds the walks before the look-alike
reached 0.88; on the forty report seeds, 0.69.

Three things add up to that loss, and none needs a mechanism that "works on some seeds only":

- **Eight seeds measure little.** A seed's score is the share of a few walks that succeed, so it varies widely from
  seed to seed: on eight report seeds L65's `before` is 0.72 ± 0.16 (`results/l65_lif_tour_walk_crosscheck.txt`),
  a standard deviation of about 0.45 between seeds. Two settings that differ by 0.15 cannot be told apart on eight
  seeds by comparing their means.
- **The best of several is flattered.** Keeping the setting that scored best keeps, in part, the one that was
  lucky on those seeds. With a dozen knobs and a few values each, some of what was kept was noise, and the score
  on the tuning seeds counts that luck as skill. On new seeds the luck is gone: the score falls back.
- **The tuning seeds then say nothing.** Once values were picked on them, their score is no estimate of the
  report's. There was no seed left, short of the report's, to see the fall coming.

## The procedure

1. **Leaks first, scores second.** A value that stops a gate from leaking (`python -m proto.lif.lang rates`) is set
   on what the rates show, on one or two seeds: the gate is shut or it is not. It needs no score. Most of L65's fixes
   were of this kind, and they carry to other seeds. Only the values that trade one thing against another (a bias,
   a timer, a veto's strength) need the steps below.
2. **Search on the search seeds** (`SEARCH_SEEDS`, tuning seeds 0 to 11). `tune` runs each setting and the values as
   written (the base) on the same seeds, and judges a setting on its difference with the base *seed by seed*: a seed
   draws the same task whatever the values, so the difference leaves out most of what varies between seeds, and its
   standard error is much smaller than that of either mean.
3. **Keep only what is over 2 standard errors.** The rest is printed as `noise` and the values stay as written. A
   knob whose values are all noise is a knob the experiment does not need tuned: leave it, or remove it.
4. **Confirm once on the validation seeds** (`VALIDATION_SEEDS`, tuning seeds 12 to 19), which no search has seen:
   the setting kept against the base, with `--seeds validation`. Kept if it is a gain there too (the same sign,
   over 2 standard errors, or at least over 1 with the search's own gain well over 2); else dropped. With a dozen
   settings tried, one passes 2 standard errors by luck now and then: this step is what catches it. The validation
   seeds are used for that only, never to choose between settings; a second search after a failed validation
   starts from the base again and its winner is validated on the report's side of nothing: say so in the
   experiment's file if the validation seeds had to be used twice.
5. **Quote the validation score, then report.** The score to expect on the report seeds is the validation's, not
   the search's. The report seeds (`REPORT_SEEDS`) are run once, at the end, and never tuned on, as before.

What to judge on (`--objective`): the measure the experiment is about, and where it claims a gain over a control,
that gain (`tokens:before-types:before`), not the score alone: a value that lifts the mechanism and its lesioned
control alike has shown nothing.

## Which knobs, and two at a time (`sensitivity`, `pairs`)

Step 1 leaves the values that trade one thing against another; which of them matter is itself a question for the
seeds. `python -m proto.lif.lang sensitivity FOLDER` moves every knob by ±20 % on the search seeds and ranks them by
the paired difference each move makes: a knob `flat` both ways is one the experiment does not need tuned (step 3); a
`slope` says the value as written is not the best of the three; a `peak` (a loss both ways) is a local optimum along
that knob, where one knob at a time stops. That is where L65's search stalled (six knobs, none a gain alone). So
`pairs` runs the knobs that matter two at a time, the corners of {-20 %, 0, +20 %}², and gives each corner's
interaction, its difference less the sum of its two axes', seed by seed, with its standard error: a pair that gains
only together shows there. A corner kept goes through step 4 as any setting (`tune --knob A=x --knob B=y --grid
--seeds validation`). The search seeds see more settings this way (a knob two, a pair four more): with forty
settings, one or two pass 2 standard errors by luck, which is what the validation is for.

## Cost

L65 takes about 20 s a seed and condition on the GPU (`--gpu 2`), so a setting on the twelve search seeds is 4 min
for one condition, and a knob with three values a quarter of an hour. Every job is kept in
`results/tuning/<folder>.jsonl` (committed: the record of what was tried), keyed by the circuit's fingerprint, the
protocol, the knobs, the condition, the seed and the simulator, so nothing is run twice and the base is run once for
all the searches of an unchanged circuit.

## What it does not do

- It does not search many knobs at once (`--grid` is every combination: two knobs at most, in practice; `pairs`
  does two at a time on the knobs `sensitivity` flags). Fifteen
  free values cannot be searched on twelve seeds without fitting them; the answer is fewer knobs (step 1 and 3),
  not a wider search.
- It does not make eight validation seeds precise: a gain of 0.1 can still pass or fail by luck. It makes the
  fall from tuning to report visible before the report is run, and stops noise from being kept as a setting.
- Experiments before L66 stay as they were tuned (on the twenty tuning seeds, or on the first eight for L65 and L66).
  For L65, seeds 8 to 19 were never looked at. Run on them as it is (`tune l65 --seeds 8:20`, 2026-12-04, GPU), L65
  gives before 0.57 ± 0.11 and past 0.31 ± 0.10, against 0.88 and 0.35 on the eight seeds it was tuned on and
  0.69 ± 0.07 and 0.25 on the report's: the fall was there to see on tuning seeds, had some been kept aside.

## First use: L65 (2026-12-04)

L65 with its two known leaks fixed, six knobs searched one at a time on the search seeds (twelve settings, 3 min
each): none gains, five lose over 2 standard errors, one knob changes nothing
(`results/l65_lif_tour_walk_tuning.txt`). The values as written, on the validation seeds: before 0.68 ± 0.13, past
0.12 ± 0.12. The report then gave 0.65 ± 0.07 and 0.17 ± 0.05: the validation seeds said what to expect, where the
eight seeds of the hand tuning had said 0.88 and 0.35.

## L65 part by part (2026-12-05)

L65's knobs searched on benches of its parts (`only`, `experiments/bench/README.md`): the walk's control with the
memory played by its protocol (Brian2), and the memory read step by step (GPU), each with `sensitivity` then `pairs`
on the search seeds, about 80 min in all against 4 h for `sensitivity` on L65 whole. No setting gains on either: the
values as written stay, and there was nothing to validate. The ask's timer (`L65_ASK_STALL`) and the address's soft
veto (`L65_VETO`) are peaks, the links' recurrence (`FIX_LINK_REC`) an edge: 20 % off costs 0.1 to 0.4. A bench does
not see how the parts chain: what L65 loses on long walks is to be looked for there.

