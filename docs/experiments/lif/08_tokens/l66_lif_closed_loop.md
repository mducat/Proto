# Experiment L66: the agent in a closed loop with its world (`experiments/lif/08_tokens/l66/`)

The third step of roadmap item 8 (`docs/design/agent_in_world.md`): the plan carried out as it is found, the world
answering each move, then exploration by curiosity. Written step by step; this file grows with it.

## Step 1: the protocol waits on the network

A closed loop needs a protocol that reacts to what the network does. The first piece is `wait until`
(`docs/netlang.md`): `wait until found, dead within WINDOW` waits until one of these populations holds (50 Hz over
100 ms), at most WINDOW ms. A protocol that has one is run as the simulation goes (`proto.lif.live`), on Brian2 and on
the GPU, each job's schedule in a thread of its own; the populations waited on are tapped from the GPU's record of
spikes as they come (`_Network.tap`, `peek`), the simulator itself unchanged.

L66 is so far L65 as it is (its circuit, values and constants through pinned `use`s, the same fingerprints), each
question ended once the walk ends (on `found`, or on `dead` when it gives up) instead of after its 8 s window.

On the eight tuning seeds on the GPU (condition tokens), against L65 on the same seeds:

| | Before | Past | Wrong | Time (ms) | Running time |
|---|---:|---:|---:|---:|---:|
| L65 (fixed window) | 0.88 ± 0.09 | 0.35 ± 0.14 | 0.00 ± 0.00 | 2916 ± 416 | 10 min 36 s |
| L66 (ended when the walk ends) | 0.96 ± 0.04 | 0.25 ± 0.14 | 0.00 ± 0.00 | 2654 ± 346 | 9 min 05 s |

- **The answers are those of L65.** Until a question ends, a copy's run is L65's spike for spike; the questions after
  it start earlier, from a slightly different state: five of 40 answers changed, two gained and three lost.
- **It saves 15 %, not the 40 to 50 % hoped.** Failed walks seldom signal `dead` (inferred from the saving, not counted walk by walk): they search until the window
  ends, as in L65. And the copies of a batch share a clock, so a batch lasts as long as its slowest copy. A walk that
  gives up when it should (its exhaustion signalled) would save more; so would batches refilled with new jobs as
  copies finish (not done).
- Not run on the report seeds: the circuit is L65's, whose report stands.

## Step 2 (in progress): the moves carried out in the world (`08_tokens/l66_world/`)

L65's circuit with one addition, `act[r]`: a register of the move taken, set when the move asked reaches a token
(`done_ask & step[r]`, as L65's `heading` notes the move back, with a tighter write) and cleared with the answer. The
protocol keeps the agent's place in the world: each `act[r]` that starts to hold moves it (`wait until act[0], ...,
found, dead`, `which`), and `score` counts whether the walk ended on the goal's place, not only on its object (a
look-alike's object at the wrong place counts as wrong in the world).

On the eight tuning seeds on the GPU:

| Condition | Before | Past | Wrong | World before | World past |
|---|---:|---:|---:|---:|---:|
| tokens | 0.96 ± 0.04 | 0.21 ± 0.12 | 0.03 ± 0.02 | 0.90 ± 0.07 | 0.21 ± 0.12 |
| types | 0.75 ± 0.10 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.75 ± 0.10 | 0.00 ± 0.00 |

- **The world follows the walk.** Of the 40 walks on tokens, the world's place and the token's object agree in 39; in
  the other the move was counted twice. Before the look-alike the walk on tokens ends on the goal's place at 0.90.
- **Past the look-alike, tokens reach the right place in the world (0.21) and types never do.** The numbers are those of
  L65's walk, weak on long walks.
- **The double counts came from the reading, not the circuit.** `act` fades slowly once set (180 Hz, then 58, 56, 48,
  43 Hz), crossing 50 Hz back and forth, and a fresh hold was read as a second move. A wait now counts again the
  population that ended the wait before only once it has let go (under 25 Hz over 50 ms); the others count when they
  start to hold since that onset, not when already held (an `act` left from the question before was read as a move).
- Two earlier forms of `act` failed: held until the copy (`until moved, found`), it held about 100 ms and rose again
  as `done_ask` leaked (156 Hz while `ch_ask` is shut), world 0.54 and 0.12; held until the next ask, it flickered after
  `found` (0.12 and 0.04).
- Still to do: the double counts; the world showing the object of the place reached, compared with the token reached
  (a mismatch stops the walk: `lost`); lesions; the report seeds.

## Next

The world in the loop: `act[r]` driving a move in the world, the world showing the object of the new place, compared
with the token reached (`docs/design/agent_in_world.md`); this needs a `world:` block in the protocol, built on the
same runner. Then exploration by curiosity against a random walk.
