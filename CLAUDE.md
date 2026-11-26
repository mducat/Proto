# Proto

Research code for the essay in `docs/essay_v0.0.3.md`. `README.md` gives the setup, layout and a
status table with one line per experiment. Details live in `docs/`: one file per experiment in
`docs/experiments/` (`rate/` for the rate model, `lif/` for the spiking core, as in `experiments/`; `lif/` has a folder
per family, `01_core` to `06_memory`, each with a README, listed in `src/proto/experiments.py`),
limits and known problems in `docs/limits.md`, open modelling choices in `docs/modelling-choices.md`,
the order of work in `docs/roadmap.md`, running times in `docs/tools.md`. Read only the files a task
needs.

- Use `.venv\Scripts\python`. `python` is not on PATH in Claude's shells. Run the spiking core's
  experiments from PowerShell: there Brian2 can compile with MSVC (Cython); from Git Bash it falls
  back to NumPy, about 1.7 times slower.
- A spiking-core experiment gives its circuit, trials and measures to `proto.lif.experiment.Experiment`, which
  runs the jobs on Brian2 or the GPU and prints the table (`docs/tools.md`); it doesn't copy those runners.
- All parameters live in `src/proto/config.py` and `src/proto/lif/config.py`. Experiments vary them
  with `dataclasses.replace`.
- Settings are tuned on `TUNING_SEEDS` and results reported on `REPORT_SEEDS` (`src/proto/lif/config.py`),
  never used for tuning.
- All randomness is seeded: the generator of `CognitiveSystem` in the rate model, `brian2.seed` in
  `LIFCore`, so runs are reproducible.
- New mechanisms get a lesioned control in their experiment. When numbers change, keep the
  experiment's file in `docs/experiments/`, its line in the README's status table, and
  `docs/limits.md` accurate. A new experiment gets its own file and a line in the table.
- Every table of results gives a standard error with its means, over the agents or seeds it averages.
- The GPU simulator is checked against Brian2 statistically (about 8 seeds, every four or five experiments, and
  whenever the GPU simulator changes), not on one seed per experiment; see `docs/tools.md`.
- The project is a git repository. Commit only when asked.
- Do not describe outputs as evidence of experience. They are functional markers (essay §9.3, §9.4).
