# Libraries for circuits written as text

Experiments `use` only folders of this one, never each other (one level, docs/netlang.md). A folder here is
used like an experiment's: `use "lib/tokens"` in a `circuit.net` (or `.consts`, `.params`)
reads that folder's file of the same name. A `use` path that does not start with `.` is looked for in the folder of
the file and the folders above it, so `lib/tokens` resolves to `experiments/lib/tokens` from any
experiment. A library stands alone: it copies what it builds on rather than `use` it, so that a change to an
experiment never reaches it.

- `bound_links/`: L62's tokens and bound links (`.net`, `.consts`, `.params`, with the tokens family's sets),
  copied from L62. Used by L62, L63, L64 and L65a, which add their own lines after it.
- `tour_walk/`: L65's circuit as published (L62's tokens, L63's way back, L65's links back, question and search, with
  their values), copied flat. Used by L65 and the three steps of L66.
- `tokens/`: L63's circuit (`.net`, `.consts`, `.params`, with L62's and the tokens family's sets, L53 to L61,
  copied in) with the fixes of the gates that leaked once the tokens were used in a tour and walked (L65): the floor
  of `seen_again`, the link store's recurrence and the hold of its write, and the write of `taken` (a token taken
  before the gap, and the next recruited for the same object; added after L66, so L65 and L66 are pinned at the lib
  before it). Each fix names the leak it stops. No experiment uses it now (L65 and L66 are
  on `tour_walk`, as published): it keeps the fixes for the next experiment that walks a tour.
- `inputs/circuit.params`: the drive of the inputs (`default input : INPUT`, 25 mV, about 47 Hz) and the table of
  an input's rate against its drive, with sets for slower and faster inputs. A role gives one input its own
  (`seen : rate=80`, in Hz, or `drive=` in mV).

A change to a set here changes every circuit that uses it: check their fingerprints
(`python -m proto.lif.lang FOLDER`). A `use` pinned with `@` keeps the folder as it was pinned: once it changes, the
copy kept in `experiments/.pins` is read instead, with a warning (docs/netlang.md).
