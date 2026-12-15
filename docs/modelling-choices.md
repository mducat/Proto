# Modelling choices the essay leaves open

These were needed to make the code run. They are placeholders to argue with. Items 1 to 6 are the rate model's
(e01 to e26); 7 to 10 the spiking core's.

**Describing the spiking network.** `proto.lif.circuit` lists populations and projections as data. It has
no conditions, sequences or time steps, on purpose: deliberation is to become part of the network (known
problem 7 in `limits.md`), and whatever can't be written in a `Circuit` is control from outside it. For the first
spiking agent (L11 to L18) that is all of `LIFAgent.decide` and `live`. For the circuits written as text (L64 on) it
is the protocol (`circuit.protocol`): what it shows, paces and decides is stated in each experiment's doc, and moving
one of those into the network is counted as a result. The format replaced the hand-built core with the same spikes,
connections and learned weights, on 13 variants of the configuration and one short life.

## The rate model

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
   plugs in. Pattern drift and unit allocation (`imprint`) are not gated. (In the spiking core the
   gate is a third factor on each store, L80 on.)
6. **Goal units (§4)** are given by hand, with their priorities, and kept outside the workspace
   competition. Choosing between branches is expected to come from reasoning that runs in sequence,
   with goals evaluating each plan, rather than from noise. The vote is a weighted sum against a
   threshold, and a compute slot (§3) isn't involved yet.

Units have amplitude but no frequency, so the rate model represents only half of the coupling in §2; the
spiking core has spikes, but whether it represents that coupling has not been examined.

## The spiking core

7. **The eye (L82)** is trained offline, as rates, by gradient descent (`proto.lif.perception.eye`), and run as spikes
   with no change: a front end, like the hand-set weights of every circuit, not something the network learns. Its
   neurons keep no Dale's law (a neuron excites some targets and inhibits others through one matrix); routing the
   negative weights through an inhibitory pool would cost about a quarter more neurons (`docs/design/perception.md`).
8. **Even wiring (L83 and L84, `WIRING = "even"`)**: each neuron of a projection's target gets the same number of
   synapses (the probability times the source's size), from sources drawn. Drawn link by link, a few neurons of a
   network of 300,000 have none from one of their inputs, and one such neuron ended walks. A brain has neither
   independent draws nor exact counts; what is assumed is only that no neuron of a population is left out of an
   input the population is meant to get, which homeostatic scaling or a few more neurons would also give.
9. **Variability (L104 to L108)**: where nothing is written yet, a speaker's sign or a listener's guess is picked by
   chance. In L104 to L107 the protocol draws it, one draw a round; in L108 every candidate is urged alike and a
   winner-take-all lets each neuron's membrane noise pick one. That noise is a term of the model, not a mechanism
   (no chaotic dynamics, no unreliable synapses).
10. **The ear (L105, L109)**: in L105 the cochlea is computed (the sound's energy in sixteen bands, as rates); in L109
    it is sixteen damped resonators and twenty fibres a band that spike on the tone's phase with a threshold and a
    refractory time, but simulated beside the network, in the protocol, so that one rate a band a round crosses into
    it; the fibres' phase is not used. Putting it in the network's simulator would need a resonating neuron and a
    waveform as input.
