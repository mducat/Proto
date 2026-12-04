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

## Next

The world in the loop: `act[r]` driving a move in the world, the world showing the object of the new place, compared
with the token reached (`docs/design/agent_in_world.md`); this needs a `world:` block in the protocol, built on the
same runner. Then exploration by curiosity against a random walk.
