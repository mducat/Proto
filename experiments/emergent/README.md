# Emergent experiments

Circuits whose operators are not wired one by one (`docs/design/emergent_circuits.md`): what is given is one generic
column and local rules. A folder is written as any experiment in the text form (`docs/netlang.md`) and named
`sNN_<slug>/`: `s01_one_column/` is S01, a step in a numbered subfolder S01.1. There are no families. It `use`s only
`lib/`. Its doc is `docs/experiments/emergent/sNN_<slug>.md`, its line in the status table under *Emergent
experiments*.

They run on the GPU or on Brian2, never as gates (`--gates`, `--lite`): a learned weight has no gate.

    .venv\Scripts\python -m proto.lif.lang run S01 --gpu
