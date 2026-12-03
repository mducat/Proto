# Shared values for circuits written as text

A folder here is used like an experiment's: `use "lib/tokens"` in a `circuit.params` (or `.consts`, `.net`) reads
that folder's file of the same name first. A `use` path that does not start with `.` is looked for in the folder of
the file and the folders above it, so `lib/tokens` resolves to `experiments/lib/tokens` from any experiment.

- `tokens/circuit.params`: the value sets of the tokens family, L53 to L61 (`GATE`, `LATCH`, `HOLD`, `W53`, `ITEM`,
  `SEL`, ...), as their Python experiments name them. Used by L62 (and so by L63).

A change to a set here changes every circuit that uses it: check their fingerprints
(`python -m proto.lif.lang FOLDER`).
