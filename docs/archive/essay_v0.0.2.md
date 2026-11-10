# On the Computability of Consciousness and the Architecture of Cognitive Systems
*Sur la calculabilité de la conscience et l'architecture de systèmes cognitifs*
**Working draft, v0.0.2**

---

## Abstract

This essay asks whether consciousness can be computed. It approaches the question by sketching an architecture rather than by direct argument. The central claim is modest: the goal is not to copy the brain completely, but to build a system that could show the *same emergent properties*. The proposed system is an automaton made of interconnected neural networks. Knowledge is stored as replicated units in a "mesh", ordered by "frames" with placeholders. An inhibitory layer gates it, and a recording loop integrates its successive states. Consciousness, on this view, is a **succession of coherent states**. If that is right, the question "is consciousness computable?" partly dissolves, in the way "does God exist?" loses its mystery once one stops treating the answer as a single hidden entity.

---

## 1. Framing the Question

Two traditions approach the mind from opposite ends:

- **Top-down (from the brain):** start from neuroscience and simulate live currents, spikes, membrane dynamics (e.g. leaky integrate-and-fire neurons).
- **Bottom-up (from machine learning):** start from matrix multiplication and gradient descent, and see which cognitive capacities emerge.

Frameworks like TensorFlow and PyTorch can be read as a *compression of neural logic*. They keep the computational skeleton of neurons (weighted sums and nonlinearities) and discard timing, chemistry and spatial structure. The open question is whether the discarded parts are incidental or essential to consciousness.

Several components of cognition look comparatively "easy" to implement: emotion as a modulation signal, thinking as structured computation, goals as constraints. Consciousness is the residue that resists. This essay bets that the resistance comes mostly from how the question is posed. Asking whether consciousness "exists" as a discrete thing is like asking a modern audience whether God exists. Once the phenomenon is decomposed into mechanisms, the single mysterious object disappears, and what remains is a set of processes that *together* produce the impression of a unified subject.

---

## 2. Memory as Looped Computation

**Memory is computation looped many times.** No separate storage medium is assumed. Repeated computation leaves traces.

1. **Repeated pre-computation forms links.** When the same computation runs repeatedly, links form between "frames", the units of knowledge involved. Units are *replicated by default* across the system, so the same concept exists in several places. This gives robustness and lets one concept take part in several contexts.
2. **Pre-computation with the mesh reinforces links.** Once links exist, computation that passes through them strengthens them. The candidate mechanism is coupling of frequency and amplitude between units, the analogue of **long-term potentiation (LTP)**. Units that oscillate together wire together.
3. **The mesh starts empty.** It is initialised with no structure. Random stimuli then slowly assign patterns, in the form of latent-space vectors, to units. Structure is grown, not designed.

### Units, Frames, and the Mesh

- **Unit:** a small multi-node network, possibly built from a shared *blueprint*, that holds one pattern (a latent vector).
- **Mesh:** the network of all units and their links. It is the associative substrate.
- **Frame:** an ordering of concepts with placeholders. A frame is essentially a list of pointers to units. It works as a schema ("X happened at place Y before Z") whose slots can be filled.

**Differentiation.** Units can subdivide. A large concept is at first trained as one undifferentiated block, the same topic seen many times. Over training it splits into finer concepts that specialise. This resembles biological differentiation and also the way children's categories sharpen.

---

## 3. Computation Inside the System

### Compute Slots
A **compute slot** is a buffer of two or more units, held active inside a dynamic frame so that an operation can run on them: comparison, combination, substitution. It functions as working memory, the place where explicit reasoning happens.

### Meta-Order
A **meta-order** layer selects *which compute method* to apply within the known frames. It does not compute answers itself. It chooses strategies. This is where "knowing how to learn" lives (see §7).

### Cortex as Inhibition
The cortex is modelled as an **inhibitory region laid over the mesh**. The mesh is always buzzing with associations. Inhibition sculpts that activity by suppressing most of it so that a coherent subset can win. Control here is subtractive: it works by silencing rather than commanding.

This implies a specific synapse type for the LIF implementation: **inhibitory connections that are also weighted**. The ability to switch groups of nodes on and off, and to evaluate how much to *trust* each one, is proposed as the core of reasoning.

---

## 4. Goals, Planning, and Conflict

**Goals are independent units that give reasoning its purpose.** A goal is a participant in the system with its own evaluative voice. It is not a parameter.

When a query arrives:
1. A plan is drafted from the relevant goal units.
2. The **originating goal unit** evaluates the plan: does it advance me?
3. **Competing goal units** evaluate it too: the plan has too much X, or too little Y.

**Procrastination**, in this model, is a disagreement between a goal unit (say, "finish the degree") and the default mode of internal planning. Other units join the competition, and most of that competition is unconscious. Procrastination is therefore an unresolved vote among subsystems with different priorities, not a failure of willpower.

This raises the most persistent open question in the model:

> **Who gives the top-level order?** Is there a main loop, a master solver, a planner, an attention system? Or are there multiple intertwined loops, possibly several internal planners with shared access, with no single orchestrator?

The goal-competition picture leans toward the second answer. Order emerges from arbitration, and no one is in charge.

---

## 5. Consciousness

### 5.1 A Succession of Coherent States
The working definition is:

> **Consciousness is a succession of states of coherence.**

At any moment the mesh contains many partially active patterns. A conscious moment occurs when a subset settles into a globally coherent configuration, one that inhibition has selected and that the system broadcasts. The stream of consciousness is the sequence of these settlements.

This is close to **Baars' Global Workspace Theory** and its neural version by **Dehaene and Changeux** (the Global Neuronal Workspace; see Changeux, p. 222). Specialised processors compete, and the winner is broadcast to the whole system. The present model adds the mesh/frame substrate and inhibition as the mechanism of selection.

**Practical starting point:** build the *conscious workspace* first and grow the rest around it.

### 5.2 The Window of Consciousness
The conscious window is **always connected to the master network**. It does not hold raw data. It holds compressed views. Visual awareness, for example, is a simple compression of the input over the requested region. It is one of the outputs of the visual cortex, sampled where attention points. You do not see the retina. You see a summary that can be expanded on demand.

### 5.3 Consciousness as Recorded History
A second, complementary definition:

> **Consciousness is a network that records the history of mental states and feeds back into every unit.**

Or more fully: *consciousness is the retroactive sum of recorded associations between concepts, organised by stabilised reasoning trees.*

This version stresses that consciousness is cumulative. Each coherent state is logged, and the log changes how future states form. This brings back the open question of **what decides the unit nodes**: what determines which units are recruited, and how.

### 5.4 Hierarchy of Loops
Architecturally, consciousness may depend on loops nested over several dimensions:

- **0 loops:** representations (patterns in the mesh).
- **1 loop:** loops over representations (reasoning, comparison).
- **n loops:** loops over loops (monitoring one's own reasoning, self-models).

A system with only order-0 structure represents things. A system with higher-order loops can represent *its own representing*, and this may be where the subjective quality enters.

### 5.5 A Formal Gloss
Put compactly, **C is an automaton of interconnected neural networks.** Its states are workspace configurations. Its transitions are governed by inhibition, goal arbitration and the meta-order, and the history recorder holds its memory. If this description is adequate, consciousness is computable in the plain sense that it is a process running on a state machine.

---

## 6. Time, Sleep, and Altered States

### 6.1 Temporal Reconstruction
Remembering is **placeholder filling inside a temporally situated frame**. Decoding happens in stages. First a vague image appears, then the placeholders are filled with precise visual data as the latent representation is expanded. When a mental object is tagged as *past*, the system gets the impression of "going back in time". Mental time travel is a frame with a past timestamp being progressively decompressed.

### 6.2 Sleep as Training Mode
**Sleep is training mode.** Inputs are redirected away from the world and into internal consolidation.

- **Loss of coherence:** subnetworks train independently, so global coherence, and with it consciousness in the sense of §5.1, dissolves.
- **Dreams** are residual signals passing through networks that are being trained.
- **The impression that "everything happened in a second"** comes from consciousness briefly reconnecting to networks that have just been trained and reading out their compressed contents all at once.

This fits the theories of sleep-dependent memory consolidation and hippocampal replay.

### 6.3 Altered States
Cannabis, on this model, **changes the speed of feedback loops through inhibitory connections**. That changes the length and duration of signals. **Attention** is the normal modulation of the same system, the regulation of loop speed. Drugs alter a parameter that attention usually controls. The model makes a testable claim here: time distortion and associative looseness should come from the same mechanism.

### 6.4 Timing Requirements
Simulating this at biological fidelity puts heavy demands on time resolution. Gamma oscillations, the usual correlate of conscious binding, run at roughly 30–100 Hz. Individual spikes need sub-millisecond precision, with maximum firing rates of several hundred Hz. The earlier note "fq > 600 Hz × 1000" should be read as roughly *kHz-to-MHz simulation steps, multiplied across very many units*. The exact number needs to be worked out, but the conclusion holds: a real-time spiking implementation is costly, which is one reason to stay near the matrix-multiplication side where possible.

---

## 7. Language, Learning, and the Social Mind

### 7.1 Language
> **Language is the capacity to exchange mental models.**

Training on words *is* training the mesh of ideas, hence the motto "*Au commencement furent les mots*" (in the beginning were the words). Vocabulary is the scaffolding on which concepts are differentiated.

This raises further questions:
- Exchange needs a **common basis**. Is that what culture is?
- How could mental models be exchanged more *efficiently* than through serial language?

A speculative extension follows. If latent variables are compressions, two systems with aligned latent spaces could send ideas *directly as latent vectors*. That has implications for communication protocols, server architectures and even encryption, since a latent code is unreadable without the matching decoder.

### 7.2 A Social Module
A social module may be needed: a built-in drive to accept what others say, backed by internal "punishment" for deviation. This would explain conformity, and it would also explain how culture can impose a shared latent basis on its members.

### 7.3 Intelligence
> **Intelligence is knowledge of learning methods.**

This places intelligence in the meta-order (§3). A related idea is to *infer a learner's knowledge tree by questioning*, much as a teacher maps what a student knows.

### 7.4 N-Directional Loss
A training idea: generalise the loss from one direction to *N directions*, so that a single error signal updates several networks together. Start bidirectional (a − b). Build N dimensions by composition: compare(A, B), compare(B, C), and so on. The result is a global differential that keeps a network of networks mutually consistent, which suits a system where coherence is the central variable.

---

## 8. Explainability

Because the architecture is explicit (units, frames, slots, goals), it lends itself to an **explainable AI framework**:

- **Explainability panel:** display the logic flows (which units fired, which goals voted, which inhibitions applied). Run probabilistic simulations to get the *distribution* of outcomes as well as the single result.
- **Transcription of mental activity:** later, identify by name the semantic concepts in the workspace and the operations applied to them. The machine's "thoughts" would then be readable.
- **Neural code as a language:** build an interpreter that compiles code snippets into neural structure, or the reverse. This would make the system programmable as well as trainable.

---

## 9. Objections and Open Problems

1. **The orchestrator problem.** The model has still not settled whether there is a top-level controller. Pure emergence risks incoherence. A master loop risks a homunculus.
2. **The multiplicity defect.** If consciousness is a coherent state within a set of loops, *several such systems could technically coexist* in one substrate. Why do we experience one self? Either something forces uniqueness (global inhibition, a single workspace), or the unity of the self is itself a constructed impression.
3. **The hard problem.** Treating consciousness like "God" removes the mystery for practical purposes, but a critic will say it changes the subject rather than answering it. The functional account explains what consciousness *does*. It may not explain why there is something it is like to be the system.
4. **The test problem.** The Turing test measures behaviour, not experience. A system built as described could pass it without settling the question. It is unclear what test *would* settle it, or whether any can.
5. **Unit allocation.** What decides which units are recruited, created or split is not yet specified. This is the model's main mechanistic gap.

---

## 10. Conclusion

This architecture does not claim to copy the brain. It claims that a system built from replicated units, looped computation, inhibitory selection, competing goals and a recorder of its own states could show the same emergent properties we call consciousness. If it does, consciousness is computable in the only sense that matters for engineering.

One more remark. The real singularity may not be a future machine. It may be *us*: a species that has started building machines smarter than itself, and that, by doing so, may finally see the shape of its own mind.

---

### Roadmap (v0.0.3+)
- [ ] Implement a minimal conscious workspace (GWT-style broadcast plus inhibition)
- [ ] LIF prototype with weighted inhibitory synapses
- [ ] Mesh initialisation from random stimuli and observation of pattern assignment
- [ ] Goal units with plan-evaluation voting
- [ ] Bidirectional, then N-directional loss
- [ ] Explainability panel (flow display plus outcome distributions)
- [ ] Sleep mode: input redirection and offline training
- [ ] Specify the unit-allocation rule