# Technical debt

Code-side shortcuts, known defects and checks owed, kept apart from the scientific limits (`docs/limits.md`). Each
item says where it is, why it matters, and what would pay it off. Remove an item when it is paid, and say so in the
commit.

## Circuits

- **L65 and L66 do not have the fix of `taken` yet.** The shared tokens code (L62/L63) took a token about 50 ms
  before the gap (its write's hold of 30 let `any(unit)` through); `recruited` then went on with its gate shut (the
  leak the rates tool named) and the next token was recruited for the end of the same object. Fixed as a value in
  `experiments/lib/tokens_fixed` (hold 90, release 45; on Brian2 the token is taken at the gap). L65 and L66 are
  pinned at the lib as it was (their copies in `experiments/.pins`, with a warning at each run), so that their
  results stand. On L65's circuit, tuning seeds 8 to 19 on the GPU: before 0.70 ± 0.11 with the fix against
  0.57 ± 0.11, seed by seed +0.13 ± 0.07; past 0.24 against 0.31; wrong 0.00 against 0.02
  (`results/tokens_fixed_taken.txt`): no harm, a gain not yet over 2 standard errors. Pay off: the next experiment
  on the tokens pins the fixed lib (`@ 9c6a8ccc04c3` for the net, `@ 65078b7d7914` for the params); L65 moved to it
  means a new fingerprint, its values tuned again (`proto.lif.lang.tune`) and its report run again.
- **Other leaks the rates tool reports in L65's loop.** `done_ask` relays 65 to 156 Hz while `ch_ask` is shut;
  `want_clear` 98 Hz while `ag_on` is shut; `step_*_w0` and `ask_by_*` 20 to 30 Hz (source `ch_ask` at about 400 Hz
  against a hold of 220); `heading_in_*` gates have a hold of 4, so all four `heading` units light at each answer.
  L66 works around `done_ask` by reading `act` as a register. Pay off: stronger holds, or brief signals on the left of
  the gates (the compiler's warning: `want_copy`'s source `fresh` is a state).
- **L65's and L66's values were tuned by hand on eight seeds.** On tuning seeds 8 to 19, which that tuning never
  saw, L65 as it is gives before 0.57 ± 0.11 and past 0.31 ± 0.10 (0.88 and 0.35 on seeds 0 to 7; 0.69 and 0.25 on
  the report's, `results/tuning/`): the eight seeds flattered it. The procedure and the tool now exist
  (`docs/design/tuning.md`, `python -m proto.lif.lang.tune`: search seeds, paired differences, validation seeds);
  L65's knobs have not been searched again with it. Pay off: when L65 moves to the fixed lib (above), search its
  trade-off knobs (`L65_BIAS`, `L65_STALL`, `L65_ASK_STALL`, `L65_VETO`) with the tool, and drop the knobs that
  come out as noise.
- **L65's `moved` latch is set by a leak** of `done_copy` (15 Hz while `ch_copy` is shut, source `ag_on` at 300 Hz),
  which lets go the move being asked before its answer. L66's exploring mode shuts `moved`; L65's walk has the leak
  and may lose walks to it. Pay off: a tighter hold on `done_copy` in L65 (a new fingerprint, to run again).
- **States that fade or let go during a long step.** L62's `last` fades within 2 s, the current token sometimes lets
  go after an answer, `at` needs 400 ms to let go. L66's exploration works around each in its protocol (`resume`,
  `here` held, a long `unmark`). Pay off: holds that last (`HOLD` values) in the shared tokens code.
- **The match of a place seen again is marginal** (`seen_again` floor 50 in `lib/tokens_fixed`, 42 in `l66_explore`):
  set on seed 0's trace. Pay off: a floor tuned on the tuning seeds for both false matches and misses.
- **Lesions are per condition.** L65's `tokens` and `types` conditions cut `ask.ch_ask` (otherwise every move is
  asked: the `no search` behaviour). A new condition in a folder built on L65 must repeat that cut (L66's `no check`
  does), or it silently runs without the search. Pay off: a default lesion set, or conditions that inherit one.

## Runner and language

- **Early stop: one clock per GPU batch.** `proto.lif.live` ends each question when the walk ends, but the copies of a
  batch share the clock, so a batch lasts as long as its slowest copy; and failed walks seldom signal `dead`, so they
  run to the end of their window. L66 step 1 saved 15 %, not the 40 to 50 % hoped. Pay off: a walk that gives up when
  its moves are exhausted, and/or batches refilled with new jobs as copies finish.
- **The world's answer is late.** A protocol sees a population only once it has held 100 ms, read on 50 ms ticks, so
  the world answers a move 100 to 200 ms after it. L66 compares what is seen with the token reached only while that
  token is still read (`checking = seen & ans_on`). Pay off: shorter ticks, or a reading of onsets that does not need
  100 ms, if the protocols come to need it.
- **Wait semantics are subtle.** After a wait ends, the next counts a population only once it starts to hold, and the
  one that ended the wait only once it has let go (under 25 Hz over 50 ms). The window looks back to the last onset,
  possibly in the question before. This took four attempts to get right (`docs/experiments/lif/08_tokens/
  l66_lif_closed_loop.md`) and is tested only on a toy circuit (`tests/test_lang_protocol.py`). Pay off: tests of the
  cases met in L66 (a register that fades across the threshold, `found` rising just after the move, a population held
  from the question before).
- **Private access in the live GPU runner.** `Experiment._run_gpu_live` uses `_Copy._global` and `_Network._flush`,
  and tags neurons through `_Network.tag`/`tap`. Pay off: public methods on `GpuBatch` for a tap on some populations.
- **A read cannot record the past in a live protocol.** Its spikes are recorded only over the waits, or where the
  protocol turns `recording` on itself. A plain `read x over 100` after a fixed `wait` records nothing. Pay off:
  record ahead, or raise an error when a read's window was not recorded.

## Checks owed

Brian2 checks are run only before a result is shown to a supervisor or written into the essay, and when the GPU
simulator's dynamics change (`CLAUDE.md`, `docs/tools.md`). Not checked yet, to check if they are to be shown:

- **L66** (the first experiment run as it goes, `proto.lif.live`, on both simulators): tokens against types, and
  against no check, on about 8 report seeds (`experiments/lif/08_tokens/crosscheck.py`, which runs Brian2 first);
  step 3, curiosity against random and no known (coverage).
- The GPU changes of 2026-12-04 (the spike tap; the faster neurons' kernel, b353b3d) are bit-identical on the GPU's own
  tests, so they need no check of their own.

## Repository

- **Pinned copies chain.** The copies no circuit needs are pruned (`proto.lif.lang.pins`), but a copy pins its own
  uses at their print of the time: L66 pins L65 at an old shape, whose copy pins `lib/tokens_fixed` before its last
  fix, and so on, so all 14 copies are still needed. Pay off: pin L66 again at L65 as it is (once its results are
  rerun on it), and the chain goes.
- **Three folders for L66.** `l66_closed_loop/1_wait/` (step 1, the early stop), `l66_closed_loop/2_world/` (step 2) and `l66_closed_loop/3_explore/` (step 3), each
  on L65: step 2's check is not in step 3's circuit. Pay off: one folder for the next step (the walk on an explored
  map), built on both.
- **PowerShell's `Set-Content -Encoding utf8` writes a BOM**, which the protocol's parser rejects (met twice). Pay
  off: read the text files of a circuit as `utf-8-sig`.
- **Scratch outputs.** `results/l66_tuning_scratch.txt` is overwritten by each tuning run (ignored by git, like the
  other scratch outputs named in `.gitignore`); traces are read by ad hoc
  scripts from wrapped text. Pay off: `--trace` writing JSON.
