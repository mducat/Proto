# Emergent experiments, S01 on

Circuits whose operators are not wired one by one (`docs/design/emergent_circuits.md`, decided by Mathias on
2026-12-23): one generic column, local rules, and later areas given as connection statistics. The folders are in
`experiments/emergent/` (`sNN_<slug>/`, no families), one doc each here. The wired circuits (`lif/`) and the gate
experiments (`gate/`) stay as controls.

| Experiment | Main result |
|---|---|
| [S01 One column, four operators](s01_one_column.md) | One column with one set of weights, its inhibition learned from zero, is an AND, a gate, a latch or a timer according to one drive (12 report seeds of 12 each; 0 of 12 with no plasticity). It holds when any weight, time constant or rule value moves by ±20 % (97 to 98 % of runs), not when the drive of the AND or of the timer does (tolerance about ±10 %) |
| [S02 The tone learned, context by context](s02_tone_learned.md) | Nobody gives the drive that picks the operator any more: a context names the situation, and the column learns from what it lives there, by one rule, to be an AND, a timer or a gate (12 report seeds of 12; operators swap when lives do). The signal can vary by ±20 % (0.92 and 1.00); the timer stays sensitive to the strength of its inputs |
