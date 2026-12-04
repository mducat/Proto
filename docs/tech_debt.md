# Technical debt

Code-side shortcuts, known defects and checks owed, kept apart from the scientific limits (`docs/limits.md`). Each
item says where it is, why it matters, and what would pay it off. Remove an item when it is paid, and say so in the
commit.

## Circuits

- **Leaking gates in the shared tokens code (L62/L63).** `taken` relays at 200 to 280 Hz while `gap` is shut, and
  `recruited` relays from `shown` at 14 to 19 Hz (`python -m proto.lif.lang.rates l65 ...`). They leave occasional
  self-links and extra links in L65 and L66. `experiments/lib/tokens_fixed` fixes `seen_again` and the link store as
  values, but not these two. Pay off: fix them as values in `lib/tokens_fixed` (a new pin for L65/L66, which then
  change fingerprint and must be run again), or in a new lib version.
- **Other leaks the rates tool reports in L65's loop.** `done_ask` relays 65 to 156 Hz while `ch_ask` is shut;
  `want_clear` 98 Hz while `ag_on` is shut; `step_*_w0` and `ask_by_*` 20 to 30 Hz (source `ch_ask` at about 400 Hz
  against a hold of 220); `heading_in_*` gates have a hold of 4, so all four `heading` units light at each answer.
  L66 works around `done_ask` by reading `act` as a register. Pay off: stronger holds, or brief signals on the left of
  the gates (the compiler's warning: `want_copy`'s source `fresh` is a state).
- **Values tuned by hand on eight seeds.** L65 has many `?L65_*` knobs set one at a time; the report seeds lose about
  0.2 against the tuning seeds. Pay off: a small search over the knobs on the tuning seeds, or fewer knobs.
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

- **Pinned copies accumulate.** `experiments/.pins/` keeps a copy at each print a `use` was pinned to, including
  superseded ones (`net_739b53becaf1`, L65's old pin of `lib/tokens_fixed`). Pay off: a command listing copies no
  `use` points to.
- **Three folders for L66.** `l66/` (step 1, the early stop), `l66_world/` (step 2) and `l66_explore/` (step 3), each
  on L65: step 2's check is not in step 3's circuit. Pay off: one folder for the next step (the walk on an explored
  map), built on both.
- **PowerShell's `Set-Content -Encoding utf8` writes a BOM**, which the protocol's parser rejects (met twice). Pay
  off: read the text files of a circuit as `utf-8-sig`.
- **Scratch outputs.** `results/l66_tuning_scratch.txt` is overwritten by each tuning run (ignored by git, like the
  other scratch outputs named in `.gitignore`); traces are read by ad hoc
  scripts from wrapped text. Pay off: `--trace` writing JSON.
