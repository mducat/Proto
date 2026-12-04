# Experiment L66: the agent in a closed loop with its world (`experiments/lif/08_tokens/l66/`)

The third step of roadmap item 8 (`docs/design/agent_in_world.md`): the plan carried out as it is found, the world
answering each move, then exploration by curiosity. Written step by step.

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

## Step 2: the moves carried out in the world, and the world's answer checked (`08_tokens/l66_world/`)

L65's circuit with two additions:

- **The move taken**, `act[r]`: a register set when the move asked reaches a token (`done_ask & step[r]`, as L65's
  `heading` notes the move back, with a tighter write), cleared with the answer. The protocol keeps the agent's place in
  the world: each `act[r]` that starts to hold moves it (`wait until act[0], ..., found, dead, lost`, `which`).
- **The world's answer checked.** Once the move is carried out the world shows the object of the place reached
  (`see[o]`, 150 ms). It is compared with the object of the token the move reached (`agree[o] = see[o] & answer[o]`),
  only while that token is still read (`checking = seen & ans_on`). Seen and not confirmed is a mismatch, which sets
  `lost` and stops the loop: the map is wrong here (the first trace of C11, the residual, in this setting).

`score` counts whether the walk ended on the goal's place in the world, not only on its object, and whether it ended
as lost. Conditions: L65's four, and **no check** (the mismatch cut: the lesion of the comparison).

On the 40 report seeds on the GPU (`results/l66_lif_closed_loop_gpu.txt`), standard errors over seeds:

| Condition | Before | Past | Wrong | World before | World past | Lost before | Lost past |
|---|---:|---:|---:|---:|---:|---:|---:|
| tokens | 0.66 ± 0.06 | 0.22 ± 0.05 | 0.01 ± 0.01 | 0.70 ± 0.06 | 0.22 ± 0.05 | 0.14 ± 0.05 | 0.24 ± 0.06 |
| types | 0.50 ± 0.07 | 0.03 ± 0.02 | 0.01 ± 0.01 | 0.53 ± 0.07 | 0.00 ± 0.00 | 0.24 ± 0.06 | 0.26 ± 0.06 |
| no back links | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.04 ± 0.03 | 0.01 ± 0.01 |
| no search | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no check | 0.68 ± 0.06 | 0.23 ± 0.05 | 0.01 ± 0.01 | 0.70 ± 0.06 | 0.23 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 |

- **The world follows the walk.** On tokens the walk ends on the goal's place at 0.70 before the look-alike and 0.22
  past it, as L65's walk on the same seeds (0.69 and 0.25).
- **Past the look-alike, tokens reach the right place and types do not** (0.22 against 0.00): with types, the token
  found again holds both places' links, and the walk leaves the look-alike by the wrong place's.
- **The check signals failures without costing successes.** Without it the walks succeed as often (0.68 and 0.23
  against 0.66 and 0.22, within one error), and nothing is lost. With it, about half of the failed walks on tokens before the look-alike and a third past it end
  as lost (0.14 of 0.30 before the look-alike, 0.24 of 0.78 past it) instead of searching on until the window ends; on
  the tuning seeds none of the walks that succeeded was lost.
- **The double counts came from the reading, not the circuit.** `act` fades slowly once set (180 Hz, then 58, 56, 48,
  43 Hz), crossing 50 Hz back and forth, and a fresh hold was read as a second move. A wait now counts again the
  population that ended the wait before only once it has let go (under 25 Hz over 50 ms); the others count when they
  start to hold since that onset, not when already held. Two earlier forms of `act` failed (held until the copy; held
  until the next ask).

Limits: the world shows its answer 100 to 200 ms after the move (the time a hold takes to be read), so the check works
only while the token reached is still read; the walk itself is L65's, weak on long walks; `lost` stops the walk but
nothing yet repairs the map; not checked against Brian2.

## Next

The world in the loop: `act[r]` driving a move in the world, the world showing the object of the new place, compared
with the token reached (`docs/design/agent_in_world.md`); this needs a `world:` block in the protocol, built on the
same runner. Then exploration by curiosity against a random walk.
