# Libraries for circuits written as text

Experiments `use` only folders of this one, never each other; a library `use`s only other libraries, pinned
(docs/netlang.md). A folder here is
used like an experiment's: `use "lib/map/bound_links"` in a `circuit.net` (or `.consts`, `.params`)
reads that folder's file of the same name. A `use` path that does not start with `.` is looked for in the folder of
the file and the folders above it, so `lib/map/bound_links` resolves to `experiments/lib/map/bound_links` from any
experiment. Libraries stack: each of the four files of a library starts with its base's `use`, pinned, then
holds its own lines, so that what it adds reads alone (`python -m proto.lif.lang FOLDER --expanded` shows the whole).

The folders are grouped by what they build (since 2026-12-24):

**`map/`**: a map written as tokens, and the walks and plans on it.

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

**`questions/`**: a question of several relations, held and answered on the map.

- `held_question/`: on `map_plan_shared`, what L70 to L74 built: a question of several relations held in slots, its
  answer stored, a name defined. `held_question_synaptic/`: the same with a token's links in synapses (L80).

**`puzzles/`**: a goal, what bars the way, one attempt after another.

- `puzzle/`: on `held_question`, what L76 to L78 built: a goal kept, what bars the way, the attempts.
  `puzzle_synaptic/`: the same in one file, its links in synapses. Its protocol is the world of the puzzles.

**`kinds/`**: what a thing is, and rules on kinds.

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
- `surprise_write/`: on `rule_told`, what L111 adds: a rule is written only by an opening that was not predicted, and
  wiped by a prediction that fails. Used by the two steps of L111.
- `spoken_names/`: on `rule_told`, a name said (the current token read back as its object) and heard (as its object
  would be seen), over a `channel` between agents. L102 keeps its own copy of these lines (written before). Used by L103.

**`agent/`**: one agent with needs, each library on the one before (L123 to L126, without their controls).

- `needs_suppose/`: on `held_question_synaptic`, L123's network: needs that compete, ask their own question, suppose
  what it lacks, try it and keep what stood, on relations nobody named.
- `agent_looks/`: on `needs_suppose`, what L124 adds: curiosity, a need with no goal; a need that cannot be met yields.
- `agent_sees/`: on `agent_looks`, what L125 adds: a thing looked at is an image, its kind the one it resembles.
- `agent_revises/`: on `agent_sees`, what L126 adds: a belief that fails is let go, and the thing looked at again.

**`emergent/`**: circuits whose connections are not laid down by hand (`docs/design/emergent_circuits.md`).

- `learned_order/`: a choice between operations, learned from a late reward (S04).
- `learned_value/`: the same choice, paid by the rise of what the situation is worth, which the network learns (S06).
- `recruited_tokens/`: tokens and links with no place of their own: assemblies recruited by what is new (S03).
- `lottery_tokens/`: `recruited_tokens` with its cells drawn by lot rather than recruited, a control (S03).
- `needed_senses/`: a circuit finds which of its senses its acts need, and hears no others (S18): three functions of statements, called where
  the part belongs, on the circuit's own populations. It gives S18's bench (`tests/test_lib_needed_senses.py`).

**At the root**: what any circuit may use.

- `signs/`: L104's agreement on signs with no meaning given: the speaker's synapses from the object seen onto the
  signs, the listener's from the signs onto the objects, written at a shared success, and noise where none is written.
  `SOUND` (L105): the listener hears through a bank of filters; `GESTURE` (L106): it sees what the other points at.
- `inputs/`: the drive of the inputs (`default input : INPUT`, 25 mV, about 47 Hz) and the table of
  an input's rate against its drive, with sets for slower and faster inputs. A role gives one input its own
  (`seen : rate=80`, in Hz, or `drive=` in mV).

A library is named by its whole path, `use "lib/map/tour_walk"`. The experiments and the pinned copies written before the
groups keep the path of their day (`lib/tour_walk`; also `lib/map` and `lib/kinds`, which are now the groups' folders), which
resolves to where the library is now (`FOLDER_ALIASES` in `proto.lif.lang.experiments.ids`): do not rewrite them. A new
library goes into the group it belongs to; a group that is new takes a line here.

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
