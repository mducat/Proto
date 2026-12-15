# Libraries for circuits written as text

Experiments `use` only folders of this one, never each other; a library `use`s only other libraries, pinned
(docs/netlang.md). A folder here is
used like an experiment's: `use "lib/bound_links"` in a `circuit.net` (or `.consts`, `.params`)
reads that folder's file of the same name. A `use` path that does not start with `.` is looked for in the folder of
the file and the folders above it, so `lib/bound_links` resolves to `experiments/lib/bound_links` from any
experiment. Libraries stack: each of the four files of a library starts with its base's `use`, pinned, then
holds its own lines, so that what it adds reads alone (`python -m proto.lif.lang FOLDER --expanded` shows the whole).

- `bound_links/`: L62's tokens and bound links (`.net`, `.consts`, `.params`, with the tokens family's sets),
  copied from L62. Used by L62, L63, L64 and L65a, which add their own lines after it.
- `tour_walk/`: `bound_links` and L65's lines as published (L63's way back, L65's links back, question and search,
  with their values). Used by L65, the three steps of L66 and L67.
- `map/`: `tour_walk` with L67's fixes of the map: every token keeps its units and its links, a token with
  three links reads back (identities of 5 units in 48), a place seen again is found only by a token that has all its
  features, and only with `back`; a stored unit is whole or not written (a latch without its own inhibition, a
  write that needs a real drive), and the last written is held until the next is. Places are shown `SEE` ms, a
  place seen again `LOOK` ms, `GAP` ms apart (250: what clears the last written). For the experiments after
  L67, and L67 itself since 2026-12-06 (through `map_plan`).
- `map_plan/`: `map` with L67's plan, the parts L67.1 and L67.2 shared: surveying (every move asked from a token, none
  taken), the wave from the goal that sets a pointer on each token, what the protocol reads of it, the walk guided by
  the pointers, `at` let go, the move carried out by the world and the place reached checked (L66.2). L67.1 and L67.2
  are built on it since 2026-12-06 (their own lines: the conditions, and step 2's exploring).
- `map_plan_shared/`: `map_plan` with a token's links permuted once for every token rather than in each (L68).
- `held_question/`: on `map_plan_shared`, what L70 to L74 built: a question of several relations held in slots, its
  answer stored, a name defined. `held_question_synaptic/`: the same with a token's links in synapses (L80).
- `puzzle/`: on `held_question`, what L76 to L78 built: a goal kept, what bars the way, the attempts.
  `puzzle_synaptic/`: the same in one file, its links in synapses. Its protocol is the world of the puzzles.
- `kinds/`: on `puzzle_synaptic`, kinds known by their traits; a thing looked at stores its `is a` (L81).
- `kind_rules/`: on `kinds`, what L85 to L94 built, each part turned on by a constant: rules on kinds found by trying
  and revised, another way, what is not to be held, places found by walking, several doors in an episode. Its
  protocol holds the steps of an episode. With an experiment's constants it gives that experiment's circuit
  (`tests/test_lib_kind_rules.py`); L85 to L94 keep their own files, as reported.
- `cycle_clock/`: on `kind_rules`, what L98 and L99 built: a cycle of signs learned by watching, a clock of beats that
  learns how long a sign lasts, and the sign foreseen stepped by it. It gives L99's circuit
  (`tests/test_lib_cycle_clock.py`). Used by L100.
- `rule_told/`: on `kind_rules`, what L101 adds: a rule told in three words, and L93's world as steps (the ring with a
  gate, a hatch, a key, a card and a coin; an episode). It gives L101's circuit (`tests/test_lib_rule_told.py`). Used by
  L102.
- `spoken_names/`: on `rule_told`, a name said (the current token read back as its object) and heard (as its object
  would be seen), over a `channel` between agents. L102 keeps its own copy of these lines (written before). Used by L103.
- `signs/`: L104's agreement on signs with no meaning given: the speaker's synapses from the object seen onto the
  signs, the listener's from the signs onto the objects, written at a shared success, and noise where none is written.
  `SOUND` (L105): the listener hears through a bank of filters; `GESTURE` (L106): it sees what the other points at.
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
