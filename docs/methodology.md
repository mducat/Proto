# How we work: from an idea to a pushed result

The method the spiking-core experiments follow, drawn from L85 to L92, for whoever takes up the next one. Step 4 is how
L90 to L92 were done; L86 to L89 went from two tuning seeds to the report.
`CLAUDE.md` holds the standing rules; this page gives their order and their reasons, and points to the details.

## What it is for

A proof of concept to propose the topic for a PhD, not a paper. So a new capability shown on a few seeds, with its
control and its limits stated, is worth more than a perfect table of an old one, and computing time is spared. What
is not traded for speed: seeds kept for reporting, a control, standard errors, and limits said plainly.

## The cycle

| Step | Seeds | What comes out |
|---|---|---|
| 1. Question | none | one ability the last experiment lacked, its control, what would count against it |
| 2. Write | none | `circuit.net`, `.consts`, `.params`, `.protocol`; the output of `lint` read (the libraries give known warnings) |
| 3. Develop | 1 or 2 tuning seeds, one condition | a circuit that runs, its failures traced |
| 4. Look wider | about 6 to 8 tuning seeds, the main condition; 2 or 3 for the controls | losses that fall on some seeds only |
| 5. First commit | | doc, status line, debt, tests, pushed |
| 6. Short report | the first 12 report seeds (100 to 111), every condition that makes a claim | `results/lNN_<slug>_gpu.txt` |
| 7. Second commit | | the report in the doc and the status line, pushed |

### 1. Question

- Take the next step from the limits of the last experiment: L91 gives no map, L92 no exploration beforehand. Change
  one thing and keep the rest of the circuit and the world, so that the difference has one cause.
- Write before any run what the network does itself and what the protocol still does for it (shows, paces, decides).
  Moving a decision from the protocol into the network is a result; leaving one there is a limit.
- Choose the controls now. Usually two: the lesion of what the experiment adds (`no return`), and the comparison the
  result is stated against (`first`, the previous way). Others go on the protocol's `extra` line.
- When a circuit learns by a signal that is not the reward itself (a rise in worth, a punishment, a surprise), one control is not optional: the same lives with
  **the reward withheld**, in every world reported, before any tuning. What they learn is not learned from the reward. S06's value was reported without it, and
  part of its result came from a burst at each new situation. A setting that does much better than expected is run so before it is believed.
- Choose one or two measures that say how it works (attempts, time, what is lost under a lesion), not only whether it
  succeeds.

### 2. Write

- In the text form, on the libraries: read `experiments/lib/CATALOGUE.md` and [netlang.md](netlang.md) first. Names
  follow [design/experiment_naming.md](design/experiment_naming.md): one id, one folder, one doc, one line in
  the status table (`docs/experiments/README.md`).
- Name populations by what they stand for. Open the protocol with its conditions and measures in words.
- Put `judge`, `cause` and `expect` lines in the protocol from the start: they are what `triage` reads when a seed
  fails. Put `contrast` lines for the claims.
- Rules on kinds, doors, things fetched or put down, places found by walking: `lib/kinds/kind_rules` holds what L85 to L94
  wrote, circuit and protocol. Turn its parts on by its constants and write only what is new.
- Parts copied from another experiment go into `docs/tech_debt.md`, with what would pay them off.

### 3 and 4. Develop, then look wider

One condition on one or two seeds until it works; no batch of controls while debugging. From PowerShell, for an
experiment L93:

```powershell
.venv\Scripts\python -m proto.lif.lang lint L93
```

```powershell
$env:L93_SEEDS = "0"; .venv\Scripts\python -m proto.lif.lang run L93 --gpu --only "by need"
```

(`--only` takes the condition's name; `L93_SEEDS` also takes `1:7` or `tuning`.)

- **Trace a failure before changing a value.** `triage --from` the rows the run kept (its last line says where) gives
  the first cause of each failed question and the command that replays that seed; then `timeline`, `rates`, `diff`
  ([netlang.md](netlang.md)). Guessing a weight costs more runs than finding the cause.
- A gate that leaks is fixed on what the rates show. A value that trades one thing against another is searched with
  `tune` ([design/tuning.md](design/tuning.md)), never by eye on a few seeds.
- A loss that is traced is written down with its seed and cause (the doc's "What was traced"); when it follows a law
  (three links fill a store), the law is a result. One that is not traced is written as "not traced".
- Look wider before the report: losses are rare, and one or two seeds do not show them.

### 5. First commit

The doc carries the tuning runs under "First runs (... not a report)". See "Done" below for what goes with it.

### 6. Short report

```powershell
Remove-Item Env:L93_SEEDS -ErrorAction SilentlyContinue; $env:L93_N = "12"; .venv\Scripts\python -m proto.lif.lang run L93 --gpu --report --save results/l93_chained_rules_gpu.json
```

- A second set of report seeds, 140 on (`MORE_REPORT_SEEDS` in `src/proto/lif/config.py`, whose comment says which seeds each report read; it is extended when they run out), is for a circuit whose line of experiments has already read the first: S08 comes after S07, which read 100 to 135. It is never a default; it is named by a slice (`S08_SEEDS=report:140:152`), written in the experiment's doc before the run. Set on 2026-12-27 by the project's assistant; Mathias may change it.
- `run` and `triage` refuse the report seeds (100 to 179) without `--report`: they are what a protocol takes by default, and a misnamed variable was enough to run on them (S07).

- The circuit is frozen: what is reported is what was committed. Report seeds are never tuned on or used to choose
  between settings; a failure seen there is traced on tuning seeds.
- If a defect is found and fixed afterwards, the report is run again whole, and the doc says it is a second run and
  what changed (L83).
- `--save` keeps the rows of the report (every seed's measures, questions and causes), committed beside the table: a
  door lost is then looked at with `triage --from`, not by running the report again.
- Keep the output in `results/`, its first line giving the seeds, the command and the date; the table's header holds
  the circuits' fingerprints. To redirect it from PowerShell set both `$env:PYTHONUTF8 = "1"` and
  `[Console]::OutputEncoding = [Text.Encoding]::UTF8`: with one of them alone the ± is garbled, as it is in the files of
  L85 to L92.
- Twelve seeds are the default. The full 40 (no `L93_N`; `--full` for a number quoted for its size) are for a result
  that becomes a central figure, at night.

### 7. Read it honestly

- Give mean ± standard error over the seeds, the counts (47 doors of 48), and the failures.
- 1.00 ± 0.00 on twelve seeds is not certainty: a failure on one seed in five could still go unseen.
- Say what the control shows, including when it does as well: in L92 exploring by need opens no more doors than
  exploring first, and the doc says so.
- Turn the doc's "to be stated as predictions" into predictions, each with its number on the report seeds, or drop it.
- State what is given by hand, what the protocol paces, and what the world makes easy. No output is described as
  evidence of experience.

## The experiment's doc

In the order used by [L92](experiments/lif/12_rules/l92_lif_explore_by_need.md): **State** (date, seeds, simulator,
results file, "not checked on Brian2"); what is new against the previous experiment; the world; what the network does;
controls; short report; first runs; predictions; what was traced; limits. About a hundred lines. When the report
arrives, reread the whole doc: the State and the Limits both name the seeds.

## Done

A piece of work is done when:

- [ ] the experiment's doc is written or brought up to date, and its line in the status table (`docs/experiments/README.md`) with it;
- [ ] `docs/limits.md` is updated if the result changes what the project can claim, `docs/tech_debt.md` for what was
      copied, cut short or paid off;
- [ ] `docs/roadmap.md` says it is done and what it opens; `docs/synthesis.md` is brought up to date when a group of
      experiments ends (L85 to L89, then L90 to L92), not at each one;
- [ ] `experiments/lib/CATALOGUE.md` is generated again if the circuits changed
      (`.venv\Scripts\python -m proto.lif.lang catalogue`);
- [ ] the tests pass (`.venv\Scripts\python -m pytest`);
- [ ] it is committed and pushed to main, with no pull request. The message opens with the id and states the result
      with its numbers.

Several threads share this checkout. Commit with explicit paths (`git commit -m "..." -- <paths>`), never
`git add -A`; leave alone files you did not change; fetch and look at `HEAD..origin/main` before pushing.

## Sparing the machine

- One GPU run at a time: ask or check (`nvidia-smi`) before launching. Two reports at once each run about twice slower.
- Estimate a run before launching it. Launch long ones with `python -m proto.jobs start` and wait for them with
  `python -m proto.jobs wait` in the background (`docs/tools.md`, "Waiting for a long run"): no window, and the thread
  is woken when the run ends. Queue what comes next with `--after`, so that the GPU works even if the thread does not.
  After a reconnection, `python -m proto.jobs status` before launching anything again.
- **Brian2 checks are batched and not proposed per experiment.** They wait until many real advances have
  accumulated and Mathias asks for them; the ones owed are listed in `docs/tech_debt.md`, "Checks owed". Until then
  each doc says "not checked on Brian2". The check stays due before a result is shown to a supervisor or written into
  the essay, and when the GPU simulator's dynamics change.

## Deciding alone, or asking

Go ahead with what can be undone: the next run on tuning seeds, a fix, a short report, a commit. Ask Mathias, with a
recommendation, for a change of direction, a full report that takes the night, a Brian2 check, or a change to the
language that alters existing circuits. Report to him in French, the result first, with what is lost and what is not
known; code and docs are in English.
