# Emergent experiments, S01 on

Circuits whose operators are not wired one by one (`docs/design/emergent_circuits.md`, decided by Mathias on
2026-12-23): one generic column, local rules, and later areas given as connection statistics. The folders are in
`experiments/emergent/` (`sNN_<slug>/`, no families), one doc each here. The wired circuits (`lif/`) and the gate
experiments (`gate/`) stay as controls.

| Experiment | Main result |
|---|---|
| [S01 One column, four operators](s01_one_column.md) | One column with one set of weights, its inhibition learned from zero, is an AND, a gate, a latch or a timer according to one drive (12 report seeds of 12 each; 0 of 12 with no plasticity). It holds when any weight, time constant or rule value moves by ±20 % (97 to 98 % of runs), not when the drive of the AND or of the timer does (tolerance about ±10 %) |
| [S02 The tone learned, context by context](s02_tone_learned.md) | Nobody gives the drive that picks the operator any more: a context names the situation, and the column learns from what it lives there, by one rule, to be an AND, a timer or a gate (12 report seeds of 12; operators swap when lives do). The signal can vary by ±20 % (0.92 and 1.00); the timer stays sensitive to the strength of its inputs |
| [S03 Tokens and links with no place of their own](s03_recruited_tokens.md) | Pools of alike cells: a thing or a fact recruits its own assembly, by an excitability that rises with disuse, and is bound in one go. L68's relational questions 0.92 ± 0.02 right against 0.98 ± 0.02 wired (12 report seeds); 0.05 without the excitability rule. Holds to 18 things and 18 facts; past that it answers wrongly rather than not at all. Cells drawn by lot from outside do as well to 18 and better at 24 and 36, worse at 48; dealt without replacement, 0.97 at 48 |
| [S04 One decision of the control learned from a late reward](s04_learned_order.md) | L69's choice of the next operation, ask the relation or climb to the type, learned by six groups of synapses from a reward 1 s after the answer. In L69's circuit, 12 lives of 12 learn it within 16 questions and end at 1.00 right (0.61 with weights frozen, 0.62 with the reward given whatever the answer). On the decision alone, the reverse order is learned when it is the one rewarded. Slower per climb than wired, because a useless step before a success is paid too |
