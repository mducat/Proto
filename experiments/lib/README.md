# Libraries for circuits written as text

Experiments `use` only folders of this one, never each other (one level, docs/netlang.md). A folder here is
used like an experiment's: `use "lib/bound_links"` in a `circuit.net` (or `.consts`, `.params`)
reads that folder's file of the same name. A `use` path that does not start with `.` is looked for in the folder of
the file and the folders above it, so `lib/bound_links` resolves to `experiments/lib/bound_links` from any
experiment. A library stands alone: it copies what it builds on rather than `use` it, so that a change to an
experiment never reaches it.

- `bound_links/`: L62's tokens and bound links (`.net`, `.consts`, `.params`, with the tokens family's sets),
  copied from L62. Used by L62, L63, L64 and L65a, which add their own lines after it.
- `tour_walk/`: L65's circuit as published (L62's tokens, L63's way back, L65's links back, question and search, with
  their values), copied flat. Used by L65 and the three steps of L66.
- `map/`: `tour_walk` with L67's fixes of the map, copied flat: every token keeps its units and its links, a token with
  three links reads back (identities of 5 units in 48), a place seen again is found only by a token that has all its
  features, and only with `back`. Places are shown `SEE` ms, a place seen again `LOOK` ms. For the experiments after
  L67; L67 itself keeps these lines in its own folders, on `tour_walk`.
- `inputs/circuit.params`: the drive of the inputs (`default input : INPUT`, 25 mV, about 47 Hz) and the table of
  an input's rate against its drive, with sets for slower and faster inputs. A role gives one input its own
  (`seen : rate=80`, in Hz, or `drive=` in mV).

`CATALOGUE.md` describes each library from its code: size, inputs, parts, lesions, knobs with their comments, the
experiments that use it with their pins, the names those experiments read or bend (`until`, `+=`, `<-`, `floor`), and
the parts written twice in experiments. Regenerate it after a change here or to a user:
`python -m proto.lif.lang catalogue` (a test checks it). A library's `title` and the comments under it are its
entry's only hand-written text.

A change to a set here changes every circuit that uses it: check their fingerprints
(`python -m proto.lif.lang FOLDER`). A `use` pinned with `@` keeps the folder as it was pinned: once it changes, the
copy kept in `experiments/.pins` is read instead, with a warning (docs/netlang.md).

Archived (removed from here, kept in git): `tokens/`, L63's circuit with the fixes of the gates that leaked once the
tokens were walked in a tour (the floor of `seen_again`, the link store's recurrence and the hold of its write, the
write of `taken`), used by no experiment once L65 and L66 moved to `tour_walk`. To bring it back:
`git checkout dda4415 -- experiments/lib/tokens`.
