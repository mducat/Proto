# Roadmap

From the essay, with current status:

- [x] Minimal workspace (GWT-style broadcast plus inhibition)
- [ ] LIF prototype with weighted inhibitory synapses (selection, succession, held states and chains
      learned by STDP, a new input displacing a held state, and selection with states at about 43 Hz
      work in `proto.lif`, experiments L01 to L06; inhibitory weights per assembly exist but aren't
      used yet)
- [ ] Mesh initialisation from random stimuli (allocation exists, no experiment yet)
- [ ] Goal units with plan-evaluation voting (a first version works, driven by a hand-written loop;
      in a world, priorities come from the agent's needs)
- [ ] Bidirectional, then N-directional loss (will probably need PyTorch for gradients)
- [ ] Explainability panel (`CognitiveSystem.history` records the raw data; `proto.viewer` replays an
      agent's life, for a person to read, not for the system itself)
- [ ] Sleep mode: input redirection and offline training
- [ ] Specify the unit-allocation rule (placeholder in place)

One ultimate aim, stated after experiment 10: symbolic structures that allow compositional reasoning
(operations, inference) in biologically plausible networks. The essay's compute slot (§3: comparison,
combination, substitution) is where it would happen. Nothing here does it yet. A bound coalition such
as `A+B` is a conjunction with no roles, so "A acts on B" and "B acts on A" are the same state, and the
deliberation that composes steps into a plan is written by hand.

Added from this work:

- [ ] Mechanism that selects when plasticity turns on and off (placeholder in `plasticity_open`)
- [x] Succession of states that follows learned links, in single chains
- [x] Branching between learned successors, steerable by inhibitory weights (choice is deterministic)
- [x] A world of places, with needs and a first agent that acts on accepted plans
- [ ] Changing worlds and conflicts (experiment 10): a cut path and danger in one decision work; a
      moved resource doesn't, and danger over a life only partly
- [ ] Prerequisites (key, door, food), then a second agent (§7.2)
- [ ] LIF core with local learning: STDP for successors (done, experiment L02), a neuromodulator for
      the plasticity gate, reward-modulated STDP in place of the vote and blame, then sensors and
      concept formation
- [ ] The rate model's experiments on the spiking core: 01 to 07 done (L01 to L10, staggered
      binding fails, the vote still a hand-written loop), 08's map and decisions done (L11, 0.66
      reaching against 0.85 to 0.90), its life with needs done (L12, wandering lives longer),
      09 done (L13, evaluation matters and blame doesn't), 10 done (L14, 0.49 reaching against
      0.95, deliberating doesn't outlive wandering)
- [ ] Deliberation inside the spiking network, in place of `LIFAgent.decide`, one rule at a time with
      the hand-written loop as the reference. The network is now described as data (`proto.lif.circuit`);
      initiation has moved to a gate fed by need populations (L16: with a group per need it matches the
      hand rule within noise). Next: needs weighting the goal units
- [ ] Role-filler binding (candidates: synchrony, the order of states, a compute slot, shifts of
      attention between the parts of an object), then operations and inference on bound structures

Designed in the essay (v0.0.3), nothing built; all of it waits on a first sensory and motor layer
(§9.11):

- [ ] Input modules that receive the mesh's prediction in a latent space and return a match and a
      residual (§5.2, C11); the residual would replace the onset transient of L04
- [ ] The mismatch signal: specialise or partition a unit on a persistent residual, match before
      allocating (§2, C12)
- [ ] A curiosity goal that follows the fall of the prediction error (§4, C13)
- [ ] Attention as inhibitory weights over input regions, moved by the residual, habit and the vote
      (§3, C14)
- [ ] Motor modules behind a gate opened by the verdict, in place of the agent walking a plan (§4, C15)
- [ ] Plasticity as attention times residual, in place of `plasticity_open` and of the hand-written
      switches between perceiving and thinking (§2, §9.6, C16)
