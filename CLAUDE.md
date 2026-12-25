# Proto

Research code for the essay in `docs/essay_v0.0.3.md`. The code has two halves, the rate model (`src/proto/rate`) and the spiking core
(`src/proto/lif`); what both use sits beside them (`worlds/places.py`, `report.py`, `parallel.py`, `jobs.py`).
`README.md` gives the setup, layout and the
families of experiments; `docs/experiments/README.md` the status table, one line per experiment. Details live in `docs/`: one file per experiment in
`docs/experiments/` (`rate/` for the rate model, `lif/` for the spiking core, as in `experiments/`; `lif/` has a folder
per family, `01_core` to `17_agent`, each with a README, listed in `src/proto/experiments.py`),
limits and known problems in `docs/limits.md`, technical debt in `docs/tech_debt.md`, open modelling choices in `docs/modelling-choices.md`,
the order of work in `docs/roadmap.md`, running times in `docs/tools.md`. Read only the files a task
needs.

Before starting or continuing an experiment, read `docs/methodology.md`: the cycle from a question to a pushed result
(seeds at each step, short report, what "done" means, when to ask).

- Use `.venv\Scripts\python`. `python` is not on PATH in Claude's shells. Run the spiking core's
  experiments from PowerShell: there Brian2 can compile with MSVC (Cython); from Git Bash it falls
  back to NumPy, about 1.7 times slower.
- A run of more than a few minutes (a report, a set of tuning seeds) is started with `python -m proto.jobs start NAME
  [--out FILE] [--env K=V] [--after JOB] -- COMMAND` (detached, no window), the next ones queued with `--after`. Then, as a
  background command of the session, `python -m proto.jobs wait NAME`: it wakes the thread when the job ends, fails or
  disappears, and every 40 minutes otherwise. When it says STILL RUNNING, start the same wait again before ending the
  turn, and post nothing. When the job has ended, go on with the next step (docs, commit, next run) without
  waiting to be asked. No `until [ -f x.done ]` loops: past an hour of silence the app closes the session and they are lost.
- Estimate a run's memory before launching it, as its time. Our jobs together stay under 12 GB while Mathias uses the machine; at night they may go higher
  (Mathias, 2026-12-25). Defaults of ours until he sets them: night is once he has said he is going to sleep, or 01:00 to 07:00 local with no message from him for
  an hour; then up to 20 GB, leaving at least 3 GB free for his other projects; a job launched at night is back under 12 GB by 07:00 (`proto.jobs --ram`, `docs/tools.md`).
- A spiking-core experiment gives its circuit, trials and measures to `proto.lif.experiment.Experiment`, which
  runs the jobs on Brian2 or the GPU and prints the table (`docs/tools.md`); it doesn't copy those runners.
- All parameters live in `src/proto/rate/config.py` and `src/proto/lif/config.py`. Experiments vary them
  with `dataclasses.replace`.
- Settings are tuned on `TUNING_SEEDS` and results reported on `REPORT_SEEDS` (`src/proto/lif/config.py`),
  never used for tuning. From L66 on, a value that trades one thing against another is searched with
  `python -m proto.lif.lang tune` on `SEARCH_SEEDS`, kept only if its gain over the values as written, seed by seed,
  is over 2 standard errors, and confirmed once on `VALIDATION_SEEDS` (`docs/design/tuning.md`).
- All randomness is seeded: the generator of `CognitiveSystem` in the rate model, `brian2.seed` in
  `LIFCore`, so runs are reproducible.
- New mechanisms get a lesioned control in their experiment. A report runs only the controls that make a claim (the
  comparison a result is stated against, the lesion of what the experiment adds); one that adds little goes on the
  protocol's `extra` line (run with `--all`). When numbers change, keep the
  experiment's file in `docs/experiments/`, its line in the status table
  (`docs/experiments/README.md`), and
  `docs/limits.md` accurate; add to `docs/tech_debt.md` a shortcut taken or a defect found, and remove what is paid. A new experiment gets its own file and a line in the table.
- Every table of results gives a standard error with its means, over the agents or seeds it averages.
- A circuit's value over a program that does the same task is what it predicts: how long it takes, how it fails, what
  it can hold. So a spiking-core experiment reports, beside its rates of success, one or two measures of that kind
  when its runs already hold them (time against the distance or the number of steps; errors against the number of
  links a token holds or the overlap of two identities; what a lesion changes and what it leaves), with standard
  errors, and its doc states them as predictions rather than as defects. A loss that is traced is also recorded as
  such a law when it has one (for instance a wall read as a weak link when three stored links cover three units of
  another identity). Positioning against the literature: `docs/positioning.md`.
- The GPU simulator is checked against Brian2 statistically (about 8 seeds) in two cases only: before a result is
  shown to a supervisor or written into the essay, and when the GPU simulator's dynamics change (not a change that its
  own tests show to be bit-identical). Not per experiment or step; see `docs/tools.md`.
  Never launch a Brian2 run expected to take more than 5 hours (Mathias, 2026-12-17): it holds GBs of RAM a job and
  keeps GPU runs from starting. Estimate first (about 1.5 min of a core per simulated second at 190,000 neurons,
  2.5 GB a job); a check that would take longer is cut down (fewer seeds or conditions) or left owed.
- `experiments/gate/` (`gNN_<slug>/`, ids G01 on; `experiments/gate/README.md`) holds experiments developed and run
  only as their gates (`--gates`, on the CPU, no GPU): every tool runs them so. For what needs many quick tries (the
  pushing puzzles, two agents that talk). A gate row is never a spiking result: a gate experiment that works moves to
  `experiments/lif/<family>/` for its report. Gates hold no rates, noise or pixels, and a strong `slow` timer is
  too fast there (L124 to L129 lose their looks: `docs/tech_debt.md`).
- Circuits and protocols can be written as text (`proto.lif.lang`: `circuit.net`, `.consts`, `.params`,
  `.protocol`; `docs/design/network_dsl.md`, `experiments/playground/`). The language stays malleable: it should
  change with what the experiments need (for instance when the network goes back into a world with senses: inputs
  from the world, plastic links, actions), not the experiments bend to it. A change to the language keeps the
  circuits already written giving their fingerprint, or says which ones change and checks them.
- New spiking-core experiments are written in the text form (a folder with `circuit.net`, `.consts`, `.params`,
  `.protocol`; named as in `docs/netlang.md`: `lNN_<slug>/`, steps in numbered subfolders, a `title`), not as
  Python circuits; when the language lacks what an experiment needs, extend the language
  (`proto.lif.lang`) rather than falling back to Python. An experiment `use`s only `lib/`, never another experiment, and a library
  only other libraries (pinned): a base two experiments share goes into `lib/`, one used once is copied in. Older experiments stay as they are. Quick reference:
  `docs/netlang.md`. Before writing a part, read `experiments/lib/CATALOGUE.md` (what the libraries build, generated:
  `python -m proto.lif.lang catalogue`, which a test checks).
- The project is a git repository. Commit and push directly to main (no pull requests) once a piece of work is done
  and its tests pass; leave out files the user is editing that the work did not touch.
- Do not describe outputs as evidence of experience. They are functional markers (essay §9.3, §9.4).
