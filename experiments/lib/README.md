# Libraries for circuits written as text

A folder here is used like an experiment's: `use "lib/tokens_fixed"` in a `circuit.net` (or `.consts`, `.params`)
reads that folder's file of the same name. A `use` path that does not start with `.` is looked for in the folder of
the file and the folders above it, so `lib/tokens_fixed` resolves to `experiments/lib/tokens_fixed` from any
experiment. A library stands alone: it copies what it builds on rather than `use` it, so that a change to an
experiment never reaches it.

- `tokens_fixed/`: L63's circuit (`.net`, `.consts`, `.params`, with L62's and the tokens family's sets, L53 to L61,
  copied in) with the fixes of the gates that leaked once the tokens were used in a tour and walked (L65): the floor
  of `seen_again`, the link store's recurrence and the hold of its write, and the write of `taken` (a token taken
  before the gap, and the next recruited for the same object; added after L66, so L65 and L66 are pinned at the lib
  before it). Each fix names the leak it stops. Used by L65 and the experiments after it; L62 and L63 keep their
  values, so that their results stand.
- `inputs/circuit.params`: the drive of the inputs (`default input : INPUT`, 25 mV, about 47 Hz) and the table of
  an input's rate against its drive, with sets for slower and faster inputs. A role gives one input its own
  (`seen : rate=80`, in Hz, or `drive=` in mV).

A change to a set here changes every circuit that uses it: check their fingerprints
(`python -m proto.lif.lang FOLDER`). A `use` pinned with `@` keeps the folder as it was pinned: once it changes, the
copy kept in `experiments/.pins` is read instead, with a warning (docs/netlang.md).
