# Modelling choices the essay leaves open

These were needed to make the code run. They are placeholders to argue with.

**Describing the spiking network.** `proto.lif.circuit` lists populations and projections as data. It has
no conditions, sequences or time steps, on purpose: deliberation is to become part of the network (known
problem 7 in `limits.md`), and whatever can't be written in a `Circuit` is control from outside it. Today
that is all of `LIFAgent.decide` and `live`. The format replaced the hand-built core with the same spikes,
connections and learned weights, on 13 variants of the configuration and one short life.

1. **Coherence (§5.1)** is `binding × stability`. Binding is the square root of the chance that
   two units, drawn in proportion to activity, are related by a shared pattern or a learned
   link. Stability is how little activity changed since the last step. It stays non-circular
   only because of the plasticity gate, so the two go together.
2. **Unit allocation (§9.5)** is a novelty threshold: if nothing matches, allocate new replicas.
   Differentiation (units splitting) is not implemented.
3. **The orchestrator (§4, §9.1)**: there is none. One global workspace does exist, which also
   answers the multiplicity defect (§9.2) by construction rather than explaining it.
4. **State termination** comes from unit adaptation plus broadcast fatigue. The essay does not
   say why a coherent state ends, yet succession depends on it.
5. **Plasticity gate.** "Open while ignited" is a placeholder. A real mechanism that selects
   when plasticity turns on and off is planned as future work, and `plasticity_open` is where it
   plugs in. Pattern drift and unit allocation (`imprint`) are not gated.
7. **Goal units (§4)** are given by hand, with their priorities, and kept outside the workspace
   competition. Choosing between branches is expected to come from reasoning that runs in sequence,
   with goals evaluating each plan, rather than from noise. The vote is a weighted sum against a
   threshold, and a compute slot (§3) isn't involved yet.
6. **Rate model.** Units have amplitude but no frequency, so the coupling in §2 is only half
   represented until the LIF prototype exists.
9. **Even wiring (L83 and L84, `WIRING = "even"`)**: each neuron of a projection's target gets the same number of
   synapses (the probability times the source's size), from sources drawn. Drawn link by link, a few neurons of a
   network of 300,000 have none from one of their inputs, and one such neuron ended walks. A brain has neither
   independent draws nor exact counts; what is assumed is only that no neuron of a population is left out of an
   input the population is meant to get, which homeostatic scaling or a few more neurons would also give.
8. **The eye (L82)** is trained offline, as rates, by gradient descent (`proto.perception.eye`), and run as spikes
   with no change: a front end, like the hand-set weights of every circuit, not something the network learns. Its
   neurons keep no Dale's law (a neuron excites some targets and inhibits others through one matrix); routing the
   negative weights through an inhibitory pool would cost about a quarter more neurons (`docs/design/perception.md`).
