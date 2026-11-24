# An Architecture for a Cognitive System Built Around a Workspace of Coherent States
*Une architecture de système cognitif construite autour d'un espace de travail d'états cohérents*
**Working draft, v0.0.3**

---

## Abstract

This essay describes an architecture for a cognitive system and states what it should do if the
design is right. The system is an automaton of interconnected neural networks. Knowledge is held in
replicated units in a "mesh", linked by learning and ordered by "frames" with placeholders. An
inhibitory layer selects which of the active units win. A workspace broadcasts the selected set, and
a recorder feeds recent states back to every unit. Input modules, one per sense, receive the mesh's
prediction and return how well it matched and what it missed. Attention is the inhibition lifted on
a region of the input, and a gate on the motor modules separates thinking from acting. Independent
goal units evaluate what the workspace holds. The claim is that this organisation yields a
**succession of coherent states** that can be steered by goals, and that the functional markers of
that succession (ignition, selection, succession, binding, recall, deliberation) each depend on a
named part. The essay makes no claim about experience (§9.3).

---

## 1. Framing

### 1.1 Two starting points

Work on artificial minds starts from one of two levels of description:

- **Biological detail:** simulate currents, spikes and membrane dynamics, for example with leaky
  integrate-and-fire (LIF) neurons.
- **Functional abstraction:** keep weighted sums and nonlinearities, train by gradient descent, and
  see which capacities appear.

The second keeps the computational skeleton of neurons and drops timing, chemistry and spatial
structure. Whether what is dropped matters for the behaviours of interest is an empirical question.
This essay takes no side in advance. The architecture is specified at the level of units and
states, and it is meant to be implemented at both levels so that the two can be compared.

### 1.2 What is claimed

The essay uses "conscious" and "workspace" in the functional sense of global workspace theory
(Baars, 1988; Dehaene, Kerszberg and Changeux, 1998): content is in the workspace when it is
selected and made available to the whole system. This is what Block (1995) calls access. Nothing
here is about phenomenal experience.

The claims, each with what would count against it:

| | Claim | Counts against it |
|---|---|---|
| C1 | A coherent state ignites: activity crosses a threshold and sustains itself through broadcast (§5.1) | Activity that grows in proportion to input, or ignition that survives removing broadcast |
| C2 | Inhibition selects one coalition among several (§3) | Selection that survives removing inhibition |
| C3 | States end by themselves and follow each other (§5.1) | A state pinned under sustained input with adaptation in place |
| C4 | Links learned while a state is held bind concepts and allow recall from a part (§2) | Recall as good with learning off, or binding of concepts never held together |
| C5 | Learned successor links make states follow in a learned order (§2) | The order surviving a shuffled training order or removed links |
| C6 | Goal units that only read the workspace can change which plan is kept (§4) | The same plans kept with goals removed or blinded |
| C7 | Weighted inhibition is enough to steer between alternatives (§3) | Steering that needs a signal other than inhibitory weights |
| C8 | Deliberation needs no controller outside the network (§4, §9.1) | No way found to move the deliberation loop into the network |
| C9 | The recorder's feedback changes which states form next (§5.3) | No measurable difference with the feedback removed |
| C10 | Deliberating pays when the world gives time to think and wandering doesn't suffice (§4) | Wandering doing as well in a world where plans are needed |
| C11 | The match of a prediction holds a state and its residual displaces it (§5.2) | An unexpected input displacing a state with the residual removed, or a familiar one held with the match removed |
| C12 | A persistent residual is a usable pattern for a new unit: a subcategory across whole examples, a part under a restricted view, and a part is reused across wholes (§2) | Units made from residuals predicting later input no better than units made from the whole input, or a part learned in one whole allocated again in another |
| C13 | A curiosity goal that follows the fall of the error directs exploration toward what is being learned (§4) | A new world mapped no faster than by wandering, or the agent held by a source of noise |
| C14 | Attention is the inhibitory weights over the regions of the input, moved by the residual, habit and the vote (§3) | A task where attention needs a signal other than those weights, or a source whose removal changes nothing |
| C15 | The same chain is a thought with the motor gate closed and an action with it open (§4) | Acting that needs a chain other than the one planned, or no way for the vote to open the gate inside the network |
| C16 | Plasticity as attention times residual allows a first binding, keeps a thought from being learned as a perception, and stops the learning of sustained input (§2) | Any of the three failing, or attention alone doing as well |

C1 to C7 hold in the Proto code, each with a control in which the part is removed. They are known
behaviours of recurrent networks with inhibition and adaptation, obtained with hand-tuned
parameters: they show the architecture is workable, not that it is the right one. C8 is not
established: deliberation is still a loop written outside the network. C9 holds: with the feedback
removed, a stream with no input never returns to a recent concept. C10 holds in the rate model's slow
world and fails in the spiking core, where wandering outlives deliberating; a world where wandering
fails now exists, and no deliberating agent can use it yet. C11 holds in a first sensory layer, each
lesion failing as predicted, though partly by construction. C16 holds in probes without attention, so
its comparison with attention alone is not run. The first half of C12 holds in one sense: a residual
that persists becomes a subcategory that predicts new input better than plain allocation. Its second
half holds in part: under views restricted by attention parts form and a shared part is learned once,
but plain allocation does as well as the residual there. C14 holds in tasks built for each source:
removing the residual, habit or the vote each brings its task to chance and changes nothing in the
others. C13 and C15 are design only: the code has no curiosity and no motor modules (§9.11). §9 gives
the details.

---

## 2. Memory as Looped Computation

**Memory is what repeated computation leaves in the links.** There is no store apart from the
substrate that computes: what is kept is kept as link strengths between the units that did the
computing. The recorder of §5.3 adds a short trace of recent states, which decays; it is not an
archive.

1. **Repeated computation forms links.** When units are active together repeatedly, links form
   between them. Units are *replicated by default*, so the same concept exists in several places.
   This gives robustness and lets one concept take part in several contexts.
2. **Computation through links reinforces them.** The rule is Hebbian (Hebb, 1949): units active
   together wire together. The candidate mechanism is a coupling of frequency and amplitude between
   units; a rate model has amplitude only. In a spiking implementation the rule depends on spike
   timing (Bi and Poo, 1998). A pair rule learns order, and so successor links; a triplet rule
   (Pfister and Gerstner, 2006), which depends on rate, learns symmetric associations.
3. **The mesh starts empty.** Random stimuli slowly assign patterns, as latent vectors, to units.
   Structure is grown, not designed.

Three things found by building it:

- **Learning must be gated by the workspace.** If links form whenever units are active, sustained
  indiscriminate activity comes to count as coherent. Links therefore form only while a state is
  held. That gate is a placeholder; the rule proposed in its place is given below ("What gates
  learning") and discussed in §9.6.
- **Links need depression as well as growth.** Without weakening a link when only one of its units
  is active, long training merges the steps of a sequence.
- **Two kinds of link are needed.** Symmetric links bind concepts held together into one state.
  Directed successor links make one state follow another.

### Units, Frames, and the Mesh

- **Unit:** a small network, possibly built from a shared *blueprint*, that holds one pattern (a
  latent vector).
- **Mesh:** the network of all units and their links. It is the associative substrate.
- **Frame:** an ordering of concepts with placeholders, in the sense of Minsky (1974): a schema
  such as "X happened at place Y before Z" whose slots can be filled. A frame is a list of pointers
  to units.

**Differentiation.** Units can subdivide. A large concept is first learned as one block, then
subdivides. Two different operations go under that name:

- **Specialising:** "table" gives "desk" and "coffee table". The new unit is a kind of the first, as
  when children's categories sharpen.
- **Partitioning:** "table" gives "top" and "legs". The new unit is a part of the first.

### The mismatch signal

Input modules return the residual of the mesh's prediction (§5.2). The same signal does several
jobs, by its size, its persistence and the view it comes from:

| Residual | Effect |
|---|---|
| Small | The pattern of the matching unit drifts toward the input |
| Persistent, across examples seen whole | The unit specialises: the residual becomes the pattern of a subcategory |
| Persistent, under a view restricted to a region | The unit is partitioned: the residual becomes the pattern of a part |
| Total | A new unit is allocated for the input, and curiosity starts (§4) |

A residual is persistent when it keeps pointing the same way across presentations and doesn't
average out. Because it lives in the same space as the patterns (§5.2), it can be used as one. The
two middle cases differ by what was looked at. Seen whole, a desk differs from the average table,
and that difference is a kind of table. A residual between whole examples never cuts an object into
pieces. A part appears when the input covers only a region of the object: with attention on one leg,
"table" predicts the view poorly, and what is left over is the leg. Partitioning therefore depends
on attention restricting the view (§5.2). This gives differentiation a trigger and allocation a rule
(§9.5). It is close to the vigilance test of adaptive resonance (Carpenter and Grossberg, 1987).

**What gates learning.** Plasticity is the product of attention and residual. Attention says where
to learn (§3), and the residual says how much. A link changes by its Hebbian term multiplied by
both, as in learning rules gated by attention (Roelfsema and van Ooyen, 2005). Attention alone would
not do: what is looked at would be learned, so stronger, so looked at more, and a table already
well predicted would go on being learned for as long as it was stared at. Four consequences:

- **Thought is not learned as perception.** In thought there is no input, so no residual, so no
  learning. The agent still gets this by hand, turning learning off during a plan and clearing the
  recorder after it (§5.3); with plasticity driven by the residual, a probe gets it without either.
- **A first binding is possible.** A concept that arrives while another is held is unpredicted: it
  draws attention and opens its own plasticity. The gate need not open for every active unit.
- **Sustained input stops being learned.** Once predicted, it leaves no residual, so concepts
  taking turns under a lasting input don't slowly bind.
- **A wrong prediction unlearns.** When an expected successor doesn't arrive, the residual falls on
  the link that predicted it. Forgetting a path found cut is a rule written by hand today.

The cost is that the system learns nothing from its own thoughts. That is left as it is for now.

Building it without attention showed two things. A residual is total at the onset of an input, before
the units that will predict it are active, and gone once they are, while Hebbian learning needs them
active. So plasticity must follow a trace of the surprise that outlasts it, as a neuromodulator would.
And noise leaves a residual too, about 0.6 of a familiar input at the noise used, so only a residual
beyond a floor counts as surprise. With both, the first three consequences hold in probes: a first
binding forms, even from a pair presented one after the other, concepts taking turns never bind, and a
thought leaves no link to what is perceived next.

**From wholes to frames.** Parts are obtained and then used in three steps:

1. **Split.** The whole is learned first as one block, and its parts come out of it under
   restricted views.
2. **Reuse by matching.** A residual is compared with the existing patterns before a unit is
   allocated. The leg of a chair then finds the "leg" unit that came out of "table", so a part
   learned in one whole serves in others.
3. **Compose by frame.** A frame puts the parts back together with their relations: the frame of a
   table is its views, top, leg, leg, joined by the shifts of attention between them, in the manner
   of Minsky's frames for vision (1974).

This predicts an order of learning: a whole is known before its parts, and a part is learned once.
The third step needs relations between parts, a top *on* its legs, which is role binding (§9.7).
Shifts of attention are a candidate for the relation.

Of this the code has allocation on a total mismatch, specialisation on a persistent residual,
partitioning under a view restricted by attention (§3), and plasticity driven by the residual. Frames
are not implemented. Partitioning taught one thing: under a restricted view parts form, and a part shared
by two wholes is learned once because a view is matched before anything is allocated, but allocating
the view outright does as well as counting its residual. A part is far enough from its whole (about
0.58 for three parts) that matching alone separates them; the residual might matter for parts closer to
their wholes, which is untested. A set of concepts bound into one state is a
conjunction without roles: "A acts on B" and "B acts on A" are the same state. Filling a slot needs
a binding between a role and its filler, which is the main missing piece; a first test of two ways to
make one is in §9.7.

---

## 3. Computation Inside the System

### Compute Slots
A **compute slot** is a buffer of two or more units held active inside a frame so that an operation
can run on them: comparison, combination, substitution. It plays the part of working memory
(Baddeley and Hitch, 1974). Not implemented; it depends on role binding (§9.7).

### Meta-Order
A **meta-order** layer selects *which method* to apply within the known frames. It chooses
strategies and computes no answers itself. Not implemented.

### Inhibition as Control
An **inhibitory layer is laid over the mesh**. The mesh is always active with associations.
Inhibition suppresses most of that activity so that a coherent subset can win. Control is
subtractive: it works by silencing, not by commanding.

This layer is not the cortex, where most neurons are excitatory. The nearer analogues are local
inhibitory interneurons, the thalamic reticular nucleus, and the basal ganglia, which select by
releasing one channel from inhibition (Redgrave, Prescott and Gurney, 1999). The layer here is a
functional part and is not mapped onto one structure.

Inhibitory connections are **weighted per unit**. A unit's inhibitory weight says how much the
system trusts it at the moment: raising it silences the unit, lowering it lets a weak alternative
start. Steering between learned alternatives by these weights alone works (C7), within limits: a
habit trained much more often than its alternative can't be overruled.

### Attention
Attention is not a separate mechanism. It is the distribution of inhibitory weights over the regions
of the input modules (§5.2): to lift the inhibition on a region is to look at it. Selection among
inputs is then the same competition as among units, biased by weights (Desimone and Duncan, 1995).
The intensity of attention is how far the inhibition on a region is lifted, relative to the rest.

Three sources move it, from the fastest to the slowest:

| Source | What it does | Where it comes from |
|---|---|---|
| The residual | Draws attention to what was not predicted, with no goal involved | §5.2 |
| Habit | Follows paths of attention already learned | Successor links (§2) |
| The vote of goals | Corrects the path when habit doesn't serve the goal | Trust moved by the vote (§4) |

Goals still drive nothing directly (§4): they reach attention only through the vote and the weights
it moves. Each source covers what the others can't. Without the residual the system never notices
what it isn't looking for. Without the vote it only repeats its habits. And the vote is too slow to
decide every shift.

**A shift of attention is an action.** It is of the same kind as a move in the world, and it is
learned by the same successor links. Looking over a table, top, leg, leg, is a chain like a path
between places, and the frame of an object is a map of it (§2). What differs is whether the chain
reaches the motor modules (§4). This is a strong claim: perceiving an object and finding one's way
are one operation. It is close to the premotor theory of attention (Rizzolatti et al., 1987), where
attending to a place is preparing a movement toward it.

One variable, the inhibitory weight, then carries three things: trust, attention, and through
attention the opening of learning (§2). That is economical, and it has a cost: the three can't be
set apart. Suppressing the units of a rejected plan also makes them less plastic. Whether that
does harm is not known.

In the rate model, attention is one inhibitory weight per region of a scene, a region per part of the
object in view, and it moves by fixations. Each source was tested in a task built for it, with the
others in place: without the residual a new region draws attention at chance, without habit a learned
order of fixations is followed at chance, and without the vote a goal's region is looked at at chance,
where with each it is about three times in four or more. Removing a source changes nothing in the other
tasks. One choice had to be made: the active units predict only the region looked at, so a region's
residual is taken against the unit that matches it best, as if regions were compared with the mesh
before attention. And the vote had to be strong enough for an accepted region to hold attention against
its own fatigue. The inhibitory weights of attention are separate from those of trust in the code, so
the cost named above is not yet felt.

---

## 4. Goals, Planning, and Conflict

**Goals are independent units that give reasoning its purpose.** A goal is a participant with its
own evaluative voice, not a parameter. The picture is close to Minsky's society of agents (1986).
Goal units sit outside the workspace competition: they read what the workspace holds and never
drive it.

When a query arrives:
1. A plan is drafted: a cue unrolls a succession of states along learned successor links.
2. The **originating goal** evaluates it: does it advance me?
3. **Competing goals** evaluate it too.
4. If support is too low, the units of the rejected plan lose trust, others gain it (§3), and a new
   plan is drafted.

**Procrastination**, in this model, is an unresolved vote: a goal and the default course of planning
disagree, no plan gathers enough support, and the system alternates between them. The undecided
state does appear when two goals of equal priority disagree.

What building this showed:

- **A goal's voice is a resemblance.** It says that the held state looks like the goal, so a goal is
  silent until a plan has reached it. "Does this advance me?" would need value to travel back along
  successor links, and "too much X, too little Y" is not represented.
- **Plans aren't compared.** The first plan that passes wins, so habit decides between acceptable
  plans.
- **Rejection must also free the alternative.** Adding inhibition to a rejected plan isn't enough;
  the weaker plan starts only when its own inhibition is lifted.

**Curiosity as a goal.** Curiosity is a goal unit like the others, with a different source for its
voice. It speaks for a state in proportion to how fast the prediction error (§5.2) has been falling
there. It follows the fall of the error, not the error (Schmidhuber, 1991; Oudeyer, Kaplan and
Hafner, 2007):

- error low and flat: the thing is known, and curiosity is silent;
- error high and flat: the thing is noise, and curiosity is silent;
- error falling: the thing is being learned, and curiosity speaks.

A goal drawn by the error itself would hold the agent in front of any unpredictable source. Novelty
is what starts the process: a total mismatch allocates a unit (§2), and its error then falls. As a
goal, curiosity enters the vote with the needs, so it gives way when a need is pressing.

Not implemented. Two limits are visible in advance. It needs a trace of each unit's error over
time, which nothing holds yet. And it can only speak for states the mesh already has, since plans
unroll learned links, so by itself it gives no search for what was never met.

**Thinking and acting: the motor gate.** Motor modules are the counterpart of the input modules
(§5.2): they turn a state into a movement. A gate, an inhibition held on them by default (§3),
decides whether the states of a chain reach them. With the gate closed, a chain unrolls as a plan in
thought, or as a shift of attention with no movement. With the gate open, the same chain is carried
out. The verdict of the vote opens it: support above the threshold releases the inhibition. One
gate then accounts for three differences:

- between attending to something and moving toward it (§3);
- between drafting a plan and acting on it;
- between waking and dreaming, where states ignite with the gate closed (§6.2).

Not implemented, and the code has no motor modules: an accepted plan is read into a route and walked
by the agent's own code. A first gate already works inside the spiking network, where needs start a
deliberation (§9.1); the motor gate would be the second. One thing is not designed: carrying out a
chain is paced by the world, since each step must wait for the input to confirm it (the match of
§5.2) before the next is released.

> **Who gives the top-level order?** Is there a main loop, or several intertwined loops with no
> single orchestrator?

The design answers: no one. Order should come from arbitration among goals. The present code does
not yet support that answer (§9.1).

---

## 5. The Workspace

### 5.1 A Succession of Coherent States
The central object:

> **The workspace holds a succession of states of coherence.**

At any moment the mesh contains many partially active patterns. A state forms when a subset settles
into a configuration that inhibition has selected and that the system broadcasts back to the mesh.
This follows global workspace theory (Baars, 1988) and its neuronal version (Dehaene, Kerszberg and
Changeux, 1998; Dehaene and Changeux, 2011; see also Changeux, p. 222). The
absence of a central place where it all comes together is shared with Dennett's multiple drafts
(1991). What this model adds is the mesh and frame substrate, and weighted inhibition as the means
of selection and of trust.

**Coherence defined.** Coherence is *binding × stability*:

- **Binding** is the chance that two units, drawn in proportion to their activity, are related,
  either by a shared pattern or by a learned link. One concept alone scores high. Two unrelated
  concepts active together score low. Two concepts linked by learning score high again.
- **Stability** is how little activity changed since the previous moment.

A state **ignites** when coherence stays above a threshold; its content is then broadcast, which
sustains it. This definition is not circular only because learning is gated (§2): without the gate,
anything active for long enough becomes linked and so scores as coherent.

A spiking implementation need not compute coherence at all. Assemblies of neurons with recurrent
excitation and shared inhibition select and hold a state by their dynamics, and an observer reads
afterwards which assemblies were active.

**Why a state ends.** Succession depends on states ending. Two things end a state: the adaptation of
its units, and a fatigue of the broadcast itself. Without either, the first state is pinned for as
long as its input lasts. The variable that ends a state can also start the next: a successor
receives input from the fatigue of the state before it.

**Holding and passing on conflict.** A state must hold long enough to be used, and must let the next
one in. In a spiking network the same neurons can't do both: recurrence strong enough to hold a
state keeps the next one out. Separating the roles resolves this. A core holds the state, and "end
cells", silent while the core fires and bursting when it stops, carry the learned links to the
successor. A new input also needs a way to displace a held state, here an onset transient
(§5.2 proposes the residual of a prediction in its place).

**Practical starting point:** build the workspace first and grow the rest around it.

### 5.2 The Window
The workspace is **always connected to the whole mesh**. It doesn't hold raw data. It holds
compressed views: the content of a state is a summary of its coalition. Visual awareness, on this
view, would be a compression of the input over the region attention points at, expandable on demand.
The code has the summary, and a first perception (§9.11) that it doesn't compress.

**Input modules.** Each sense has a module that encodes its input as a vector in a latent space.
Units hold patterns in that space (§2), so the mesh's prediction of the input is the sum of the
patterns of the active units, weighted by their activity. Prediction and input are compared there,
without going back to the raw signal. Three constraints follow:

- Each sense has its own space, so a concept that spans senses is a hub unit linked to one unit per
  sense, which is Minsky's polyneme (1986).
- The encoder is fixed, or learned on an objective of its own. If the prediction error trained it,
  it could make itself predictable by encoding nothing.
- Expanding a view on demand needs a decoder as well, which is not designed.

**Two channels.** A module returns two things to the mesh:

- **The match** supports the units whose prediction the input confirms. It is what holds a state:
  a familiar table stays in the workspace because it accounts for the input.
- **The residual**, the input less the prediction, excites other units and destabilises the held
  state when it is large. It is what interrupts, and what drives learning (§2).

So the content of a state is the prediction, and surprise is what changes it. One channel wouldn't
do. If only the residual went up, as in predictive coding taken alone (Rao and Ballard, 1999), a
well-predicted table would leave the workspace as soon as it was predicted, and the system would
hold nothing but surprises. The two channels follow adaptive resonance (Carpenter and Grossberg,
1987), where a match sustains a state and a mismatch resets it. Predicting in a latent space, not
in the space of the signal, is the choice of joint-embedding predictive architectures (LeCun, 2022).

The rate model has both channels, as an option. The prediction counts a unit as fully predicting
its pattern from an activity of 0.5, and the residual destabilises the held state only beyond a
floor, since noise leaves a residual of its own. Then a familiar input is held as with one channel,
an unexpected one displaces the state as fast, and under noise a new view of the held object no
longer interrupts it, which with one channel it does three times in four. Without the match nothing
familiar is held; without the residual nothing unexpected gets in, and nothing at all starts from
rest, where the whole input is residual. The spiking core's onset transient (§5.1) still stands in
for the residual, crudely, since it answers any change of input, predicted or not.

### 5.3 The Recorder
A second component:

> **A recorder logs the history of states and feeds it back into every unit.**

Each coherent state is logged, and a decaying trace of recent states biases every unit toward what
has recently been coherent. The log is also what sequence learning reads: a successor link is
strengthened when one state ignites shortly after another ended.

**How §5.1 and §5.3 relate.** They are two parts with different jobs, not two definitions of the
same thing. Coherent states are the unit of content. The recorder makes
the succession cumulative, so that a state depends on those before it. A system with the workspace
and no recorder would still have states; it would have no stream, only unrelated moments. That is
claim C9. Removing the feedback bears it out where nothing else drives the states: with no input,
the stream then goes round all the concepts in a fixed cycle set by adaptation and never returns to
a recent one, where with it nearly three states in four return to one of the last three. Under
input the feedback only lengthens states. At the gain used it also narrows the stream to a few
concepts, so how much the past should weigh is still a setting, not a result.

One thing building it showed: the recorder must not treat a thought as a perception. A plan unrolled
in thought, if recorded like the rest, is learned as leading to the next place perceived. The code
clears the recorder after a decision, by hand (§9.6). Plasticity driven by the residual makes this
unnecessary in a probe, since a state formed in thought carries no surprise to link from.

### 5.4 Hierarchy of Loops
A possible extension, not a requirement of the claims in §1.2:

- **0 loops:** representations (patterns in the mesh).
- **1 loop:** loops over representations (reasoning, comparison).
- **n loops:** loops over loops (monitoring one's own reasoning, self-models).

A system with higher-order loops can represent its own representing, the idea behind higher-order
theories (Rosenthal, 2005) and Hofstadter's strange loops (2007). Nothing here is implemented, and
the architecture doesn't yet say what a loop over a loop is made of.

### 5.5 A Formal Gloss
**The system is an automaton of interconnected neural networks.** Its states are workspace
configurations. Its transitions are governed by inhibition, goal arbitration and, later, the
meta-order. The recorder holds its short memory, and the links its long one. One step of the system
is: gather input, links, broadcast and recorder feedback; update the mesh under inhibition; measure
coherence; ignite, hold or end a state; record it; learn if the gate is open.

This is a description of the system. It says nothing about whether such a system has experience.

---

## 6. Time, Sleep, and Attention

Nothing in this section is implemented. These are hypotheses the architecture suggests.

### 6.1 Temporal Reconstruction
Remembering would be **placeholder filling inside a frame tagged with a time**. Decoding goes in
stages: a vague state first, then the slots filled as the latent representation is expanded. This
needs frames (§2) and role binding (§9.7).

### 6.2 Sleep as Training Mode
**Sleep is training mode.** Inputs are redirected from the world to internal consolidation, in line
with hippocampal replay (Wilson and McNaughton, 1994).

Sleep can't simply be the loss of coherence, since by §5.1 a dream is a succession of coherent
states. The hypothesis separates two regimes:

- **Without global coherence:** subnetworks train independently and no state ignites.
- **Dreaming:** states ignite from internal activity alone, with inputs disconnected and the motor
  gate closed (§4).

The second regime exists in the code: with no input, a stream of states appears at the right level
of arousal and noise, and after sequence learning it partly follows the learned order. What would
count against the hypothesis: offline streams that don't replay learned structure more than an
untrained mesh does, or replay that doesn't improve later recall.

### 6.3 Attention
§3 defines attention as inhibitory weights over the regions of the input: they decide *where*
activity is released. The hypothesis here is a second effect of inhibition, on *how long*:
**attention regulates the speed of feedback loops through inhibition.** Faster or slower loops
change how long a state holds and how easily the next one enters. That the two effects are one
mechanism is a lead, not a result. The prediction is that one
parameter, the strength of inhibition on the loops, should move two measures together: the duration
of states and the looseness of the associations that follow. It can be tested in the code by varying
inhibition and measuring both; that hasn't been done. §7.5 applies the
same idea to a drug.

### 6.4 Timing Requirements
A spiking implementation needs a time step of about 0.1 ms, that is 10 kHz, to resolve spike times;
firing rates stay below a few hundred Hz and gamma rhythms run at 30 to 100 Hz. The cost comes from
the number of neurons and synapses, not from the step. In Proto, a network of a few hundred neurons
takes about 1.6 s of computing per simulated second, and an agent's life of two minutes takes
minutes. That is a reason to keep a rate model alongside the spiking one.

---

## 7. Speculations

These ideas are kept for the record. They aren't part of the claims in §1.2, and nothing in the code
depends on them.

### 7.1 Language
> **Language is the capacity to exchange mental models.**

Training on words would train the mesh of ideas, with vocabulary as the scaffolding on which
concepts differentiate. Exchange needs a common basis, which may be what culture provides. If two
systems had aligned latent spaces, they could exchange latent vectors directly. A latent code is
obscure without its decoder, but obscurity isn't encryption: it gives no security against someone
who can train a decoder.

### 7.2 A Social Module
A second agent may need a social module: a drive to accept what others say, with an internal cost
for deviating. It would account for conformity, and for how a culture gives its members a shared
basis.

### 7.3 Intelligence
> **Intelligence is knowledge of learning methods.**

This places intelligence in the meta-order (§3). It is a slogan until the meta-order has a
mechanism.

### 7.4 N-Directional Loss
Generalise a loss from one direction to N, so that one error signal updates several networks
together: start with a difference between two networks, then compose comparisons (A with B, B with
C). The aim is a single differential that keeps a network of networks mutually consistent. The loss
has not been written down, and it belongs to a gradient-trained version of the system, which doesn't
exist.

### 7.5 Altered States
Cannabinoids reduce the release of inhibitory transmitter at some synapses (Wilson and Nicoll,
2001). If attention is the regulation of loop speed through inhibition (§6.3), a drug acting there
would change the duration of states and the looseness of associations together. This is the same
prediction as §6.3 with a different cause, and the model can't say more about it than that.

---

## 8. Explainability

Because the architecture is explicit (units, links, states, goals), what it does can be displayed:

- **Explainability panel:** which units fired, which goals voted, which inhibitions applied, and
  over many seeds the *distribution* of outcomes. A first form exists: a viewer replays one agent's
  life with its states, plans, votes and learned links. It is for a person to read; the system
  doesn't read it.
- **Transcription of mental activity:** name the concepts in the workspace and the operations
  applied to them. Possible today only because concepts are given by hand.
- **Neural structure as data:** the spiking network is described as populations and projections,
  with no control flow. Whatever can't be written that way is control from outside the network,
  which makes the remaining hand-written part visible (§9.1). Compiling code into neural structure,
  or the reverse, is further off.

---

## 9. Limits and Open Problems

### 9.1 The orchestrator
The design says no one is in charge. In the code, selection and succession do run with no
controller. Deliberation does not: a loop written outside the network presents the cue, waits,
reads the vote, moves trust and retries, and in an agent it also reads a route out of a plan. The
homunculus is, for now, that loop. Claim C8 will be settled by moving its rules into the network one
at a time, each with the hand-written rule as reference. Two have moved. A gate driven by needs
starts deliberation in place of a threshold in the agent, at no measurable cost. And needs weight the
goals: they compete in a winner-take-all and the winner excites the goals of its resource, so accepted
plans serve the strongest need as often as with the hand-written priorities. Without the competition
they don't, because the hand rule is relative to the strongest need and a goal driven by its own need
alone is not. Fewer plans are accepted than by hand, which leaves acceptance as the next rule to move.
The motor gate of
§4, opened by the verdict, would move a second one: walking an accepted plan.

### 9.2 Multiplicity
If a coherent state is a property of a set of loops, several such systems could coexist in one
substrate. Here there is one workspace because one inhibitory layer covers the whole mesh: unity is
built in, not explained. The architecture predicts that cutting the shared inhibition between two
halves of the mesh would give two streams. That fits what is reported of split-brain patients
(Gazzaniga, 2000), and it can be tested in the code.

### 9.3 Experience
The architecture is functional. It describes what a system does: select, hold, broadcast, record,
evaluate. Every result obtained from it is a functional marker. None is evidence that there is
something it is like to be the system, and the essay doesn't argue the question either way.

### 9.4 The test problem
Behavioural tests measure behaviour. A system built as described could pass them without that
bearing on experience, and no test is proposed here that would. The tests that matter for this
essay are the lesions of §1.2: remove a part and see whether its marker goes.

### 9.5 Unit allocation
What decides which units are recruited, created or split is not specified. The code allocates new
replicas when nothing matches an input closely enough, and never splits a unit. This is still the
main gap in the mechanism of the mesh. The mismatch signal of §2 is a proposed rule for it:
specialise or partition on a persistent residual, match before allocating, allocate on a total
residual. Specialisation and partitioning are tested (C12).
From noisy views of a few objects through two senses, the placeholder forms units that are the
objects and never mix them, but one object becomes about one group of units per sense, more under
noise, and nothing ever merges them. The hub unit of §5.2 would, and isn't built.

Specialisation works as proposed, with one rule added. Matched first, an input moves only the unit
that matches it best, and its residual against that unit is counted once per presentation. A residual
that points the same way over five presentations becomes a new unit, the parent's pattern plus that
residual. Kinds of an object too close for the novelty threshold to separate are then found, one unit
each, and new views are predicted better than by plain allocation, or by a threshold set to separate
them. The rule added: a unit starts at its first view, which is noisy, so the residual of every later
view points back toward the object and persists. A residual found in nearly every presentation is the
unit's own error, and moves the unit instead of making a kind. Without the test of persistence every
residual makes a unit and the mesh fills.

### 9.6 The plasticity gate and the modes of the system
Learning is open while a state is held, a placeholder. The gate is also looser than "only selected
content": it opens for every active unit, and a first binding depends on that. Perceiving, recalling
and thinking are switched by hand: successor links are turned off outside deliberation, and the
recorder is cleared after a thought.

The proposed replacement is plasticity as the product of attention and residual (§2), with the
motor gate separating thought from action (§4). It would make the gate local and graded, and it
would remove the hand-written switches, since a thought leaves no residual. Without attention it holds
in probes (§2); the agents still use the gate, and attention alone can't be compared until it exists
(C16).
Two things are known in advance: the system would learn nothing from its own thoughts, and
plasticity would share its variable, the inhibitory weight, with trust and attention (§3).

### 9.7 Role binding and composition
The ultimate aim is symbolic structures that allow compositional reasoning in biologically plausible
networks. Nothing here does it. It needs a binding of roles to fillers, for which there are known
proposals to build on or differ from: tensor products (Smolensky, 1990), holographic reduced
representations (Plate, 1995), semantic pointers in a spiking model (Eliasmith et al., 2012), and
operations on assemblies (Papadimitriou et al., 2020). The smallest test: two states for "A acts on
B" and "B acts on A" that the system can tell apart and unbind, also for combinations never seen,
since a table with one unit per combination tells them apart without any roles. For the parts of an
object, §2 suggests a relation that the system produces itself: the shift of attention from one part to
the next.

A first test in the rate model compares two places for the roles, a source and a target, on six
objects learned alone and then six facts that link them in a cycle, seen at once (the source on the
left) or in turn (the source first). In the first design the roles are the order of states: attention
scans a scene from the left, as a direction of reading, and a fact is a successor link from the
source's state to the target's. In the second they are areas of input: what is on the left or seen
first enters through one fixed transformation, what is on the right or seen second through another,
and a fact is a link between the source's units in one area and the target's in the other. Both tell a
fact from its reverse on combinations never seen, where binding the two objects with nothing to tell
them apart can't, and the order design loses the roles when its scan starts anywhere. But they fail in
opposite ways. With order an object is the same units in both roles, so recall runs from a fact to the
next one that shares an object, but a cue can't ask what acts on an object, since the links point one
way. With areas a cue in the target's area brings back the source, but an object in one area is other
units than in the other, and nothing joins them, so a target never goes on to act. A shift of attention
can serve as a role, with a direction of scan given by hand. Composition needs what each design lacks:
roles that can be asked both ways, and an identity shared across them, such as copies per area linked to
one concept. The conventions (the direction of scan, the areas and which object goes to which) are
given by hand, and the world is small: one relation, two roles, six facts.

A second test adds a hierarchy above the copies. Concepts come from an identity pathway that encodes an
object the same way whatever its role, linked to its copies when the object is seen alone. A node,
units with no pattern that no input reaches, is allocated when a state binds copies that no node binds
yet, with the state just before it, and linked to them at once, as an index binds the cortical parts
of an episode. Each level does what it was built for: nodes make every fact answerable both ways in
both formats, concepts make facts chain through a shared object. Together they don't: a node strong
enough to bring back a fact from one of its parts holds the stream in that fact (by place), or the
stream moves on as a blur that never settles into a state (by time); weaken the node and the stream
moves on but the fact is no longer completed. Binding and
moving on pull against each other, and the free stream settles one or the other.

A third test released the fact where it could. When the stream's coherence is measured on what it holds
(the copies and their nodes) rather than on the concepts that steer it, and concepts compete harder, recall
settles into one object at a time. Then facts seen in turn chain through their shared objects and still
answer backward, in one system: the blur was a failure to settle, not a missing part. A dedicated recall
area with links from source to target added nothing, and nodes that tire let go before completing a
fact. Facts seen at once still hold the stream: their parts are bound by the very co-activation that
makes them perceived, and nothing in the dynamics lets go. Releasing them seems to need an act on the
stream, a control, rather than one more link.

Or a more faithful eye. An eye doesn't take in two objects at once: it fixates one, then the other. Seen
through two fixations, each object entering the area of its place, a scene no longer locks the stream,
and facts of every format chain and answer backward in one system. The roles come from where an object
is, the identity from the concept, and the direction of the chain from the order of the fixations. That
order is still given by hand, as a direction of reading: scanned from anywhere, the links of succession
point both ways and the chain is lost, and a recall area whose links follow the roles, as built, does not
restore it.

Reciting a cycle of facts is not using them. A fifth test asks for a plan: on a small grid, transitions
(a place, a move, the place it leads to) are lived apart, each bound by a node over its three parts, and
the system must think from a place to a goal. It doesn't. The moves are shared by several transitions,
and the most shared content captures the stream: from most cues recall falls into the same state. A goal
held as lowered inhibition doesn't steer it, and plans reach the goal less often than chance. What binds
is learned; what recalls is not under control. This is where the goals of §4 have to act on thought, not
only judge it. Holding the place one is at with a steady drive doesn't help either: a drive holds nothing
against what recall brings up.

Each of these failures lacks one operation: a conjunction that needs all its parts, a value held until
replaced, a content written only when a gate is open, one candidate chosen out of several. These are the
gates and registers of a computer, and a network can make them; McCulloch and Pitts (1943) showed it for
gates. The work turns to building them one at a time, as small circuits of the spiking core, each tested
alone with its lesions before any is composed. The first two hold: an AND that fires with both of its
inputs and barely with one, and a latch that, once set, fires on through its own slow recurrence, bounded
by its own inhibition, until it is reset. A selector lets the strongest of several inputs through, and a
register made of gated ANDs and competing latches holds one item, takes a new one only while its gate is
open, and erases the one before. One tension came back: a selector that breaks a tie keeps its first
choice when the inputs change, as a node that completed a fact kept the stream. Composed, they make a
register of the place one is at that the moves update by themselves: a node per transition, an AND of the
place held and the move, writes the place reached into a second register, copied into the first on the next
beat of a clock given from outside, so that a move is never taken twice. It follows a random walk with a
step right more than nine times out of ten. Its errors come from the composition, not the parts: an AND that is
selective alone fires on one input when the rates around it rise. A sum under a threshold always leaks
once one input is strong enough; a gate made by disinhibition doesn't. There the place excites the node, a
population of the node's own keeps it inhibited, and the move only silences that population, so the move
alone brings nothing and the place alone meets the inhibition however fast it fires. With such gates the
register's steps are right a little more often (0.94 against 0.88). The same gates then choose the move.
Given a value per place, higher closer to the goal, a gate per transition, opened by the place held, passes
the value of where the move leads; a selector lets the best move through, or the choice to stay when none
leads anywhere better, and the register takes it. Every walk reaches the goal by about the shortest path,
and most stay there, where the rate model's planner (experiment 22) didn't. The values can come from the
network itself: the goal excites its place, and the activity spreads backward along the transitions, so
that each place fires the faster the fewer moves separate it from the goal. Given only the goal, every walk
reaches it and stays. A value carried by a rate fades with the distance, though; on a larger grid with
walls it no longer points the way. The order of events doesn't fade: a wave of latches spreads from the
goal, one place after another, and at each transition a comparator notes whether the wave reached the place
the move leads to first, and keeps it as a pointer. Read from the place one is at, the pointers lead around
the walls by a shortest path, as in wave-based accounts of planning (Ponulak and Hopfield, 2013). They are
wired by hand. Where a move leads can be learned, though. Give the register a node for each pair of a
place and a move, with no projections, and let it explore: while a move is on, the place reached is
perceived, and a spike-timing rule (Pfister and Gerstner, 2006) binds the node that fired to it. After 400
random moves the register follows moves it was never wired for, as well as the wired one where it has been,
and not where it hasn't. It had to read its places through depressing synapses: otherwise a place firing
fast learned to feed itself. It is shown where it arrives, so this is learning from a teacher, the world.
The wave's links can be learned the same way and in the same exploration: while a move is taken, the
register's node for the pair fires its comparator, the place reached is seen, and the rule binds the one to
the other. Planning on what it learned, the network reaches the goal on 7 seeds out of 10. On the other
three, the pairs it would need were never met while exploring, at the start or at the goal: a random
exploration leaves holes, and the planner can't go where it hasn't been.

The same parts hold roles. A register per role, the agent and the patient, each holding one object under a
competition of its own, takes an object only while the cue of its role is on, through gates by
disinhibition, and a question for a role opens the gates that read that register into a selector. "A acts
on B" and "B acts on A" then give different answers, whichever role is presented first, and the same
object can fill both roles; without the role gates the answer is the object presented last, as it was in
the rate model. This is the smallest test of roles, met with parts built before: one fact at a time, the
cue of each role given from outside, nothing learned. Several facts at once need each pair of roles bound
to its own fact, which is the binding problem proper.

With one relation, synapses can do it. The registers of roles become a working memory that holds the fact
being stored, or the question being asked, and two associations keep the facts: one learns, from each
object held as agent, the object held as patient, which teaches it; the other the reverse. Each fact is
presented once and learned by the same spike-timing rule. Asked whom an object acted on, or who acted on
it, the network answers for six facts on seven objects, a fact and its reverse apart, and gives nothing
for an object it never stored. These are two directed weight matrices, the simplest case of a binding by
products of roles and fillers (Smolensky, 1990), with no relation among the fillers yet; and recall is
not yet fed back, so facts aren't chained.

Fed back, they are. An answer is kept in a register of its own while the question is on, then copied into
the role the next question asks about, and asked about again: the network answers whom the one A acted on
acted on, three steps along, backward, or there and back, with the same two associations at each step and
nothing new learned. The answer has to be kept apart before it is copied, as the place reached had to be
in the register of the place one is at: copied at once, it changes what is asked while it is copied, and
the chain runs on and is lost. This is a composition of operations on facts learned, the first here. But
the program, which question at each step and where each answer goes, is given from outside on a clock, as
the moves were: the network carries out an inference, it doesn't choose one.

Several relations need the relation in the binding. With "A helps B" and "A hits C" both stored, an
association from agents to patients can't tell which to give; adding a unit for the relation to the agent's
doesn't either, and here does worse: the relation, held through every fact, binds to all its patients and
spreads that to the agents. What works is a unit per pair of a relation and an object, a gate the relation
opens on the object, from which the associations learn: the network then recalls twelve facts of two
relations on the same objects, each by its relation, and gives nothing for a relation never stored. This is
a conjunctive code, the third order of a binding by products (Smolensky, 1990), and it pays for itself in
units, as many as pairs. Units of mixed selectivity drawn at random don't make it cheaper for a table of
facts: counted, they need about as many units for the same recall, since every pair in use needs units of
its own. What saves is giving units only to the pairs that occur. A pool of free units does that: while a
fact is stored, a residual fires if no unit answers its pair, the first free unit takes it and keeps it, and
learns it. The units then grow with the facts stored rather than with every pair that could be, and a
relation stored later takes units from the same pool; recall is less sure than with a unit wired per pair.
A chain shows how much that matters: the program runs and stops as before on recruited units, but each step
is right less often, and a chain of three steps multiplies the doubt into a chain right one time in four.
The fault was in when a unit was committed, not in the code: committed while it was being chosen, it held
its own choice off before that had settled, and a second unit was chosen. Committed only once the fact is
being learned, each fact takes one unit, and the chains are nearly as sure as on units wired for every pair.
Met again, a fact should strengthen what is known, not blur it. Learning that takes hold only at a high rate
does that: the unit chosen for a fact fires hard and learns it, the others fire a little and learn nothing,
and the second meeting consolidates the first; a detector that fires only for a pair answered whole keeps
a fact met again from taking a second unit.

The network can also choose a step by its outcome. Asked how two objects are related, it tries the relations
in turn, compares each answer with the second object, held as a goal, and stops on the one that gives it, or
on none. It never keeps a wrong relation. This is the smallest program the network makes for itself: one step,
chosen among three by trial. A path of two steps is found the same way: the network tries each pair of
relations, carrying the first answer into the second question, and keeps the pair whose second answer is the
goal. It does so on facts given units as they came, a little less surely than on units wired for every pair.
The search can also be ordered by what it knows. Stored facts teach the planner's wave too, each object a place
and each relation a move: a goal then sends a wave backward through the facts, and each object it reaches points
to the relation one step closer. The first try follows the pointers and nearly always reaches the goal; the trials
in a fixed order remain behind it, checked the same way, for when it doesn't. The wave can also be taught by
units given to facts as they came: while its fact is bound, each unit learns, in three short times, where its
patient is, which place it climbs to, and what stops it. The first try then reaches the goal less often, and
sometimes writes a wrong program, but the tries still follow what was stored. Most of those wrong programs came
from the first step's relation still held when the second began; let go before the second step, the first try
reaches the goal more often and seldom writes a wrong one. Most of the paths still missed came from two things
held too long or too little: the object of one try left in the patient's role into the next, and the goal fading
from the register that holds it. With the role emptied before each step and the register held more strongly, the
search misses a path about once in twenty. Amplifying the unit of each step while its question is on, as the first
try's pointer does, makes each tried program surer: tried in their fixed order, the programs then find as many
paths as the first try and those after it, and the order learned saves time rather than paths. They also answer a
little more often where there is no path. Run unchanged on seeds and facts it was never set on, the circuit finds
as many paths as before, with three relations as with two, and slightly fewer with half as many objects again; but
a path of three steps, or a question of another form, cannot be asked of it at all, since the length of a path and
the form of a question are wired. The question chosen as well as the relation is left.

The two compose. Between the steps of a chain the relation held is cleared and replaced while the object
copied stays in its role, so that the network answers who hit the one A helped, steps under relations of
their own, once or twice in a row, and gives nothing at a step under a relation never stored. Kept
unchanged, the relation held answers each step after a change as the relation before would. Nothing was tuned
for this; one input was added. But the program now holds a relation per step as well as a question, and
it is still given from outside; nor does anything read the silence of a dead end.

Both can be moved inside. The question is loaded once, into slots that each hold a question and a relation,
and a pointer, the register of the place one is at with a single move, steps through them; the slot pointed
at drives what the outside gave before. The clock then carries nothing about the chain: the same pulses at
every step, and as many steps whatever the program, so that the network has to stop by itself. It does,
past the last slot, because an empty slot asks nothing; and at a dead end, because a detector fires when a
question gets no answer and holds the chain off. Without that detector the chain goes on from the object
still held and gives an answer to a question that has none. The network now carries out a program it holds;
what it doesn't do is make one.

The beat can come from inside too. A ring of phases, one at a time, makes it: each holds by its own
excitation through synapses that tire, collapses when they run down, and the next, held off until then,
takes over. How long a phase lasts is set by how hard it holds the next one off; no timer is coded. Every
clock runs its cycles in order, a phase within a few milliseconds of its length, and the program runs on
it, a little less well than on the beat from outside, whose square pulses its other settings were tuned
on. The cycle itself, which phases and how long, is still written in.

### 9.8 Evaluation and the cost of thinking
Goals can't judge a step toward them (§4). Which part of a rejected plan to blame is a rule picked
by comparison, not located by the system. Thinking has no sense of its own cost: a failing
deliberation runs to its last attempt while a need becomes fatal.

### 9.9 The spiking implementation
Each spiking mechanism needed its weights tuned again. Low firing rates and competition pull against
each other. Membrane potentials are unbounded below, and bounding them with conductance synapses
breaks the agent without a new tuning. So the spiking results hold at one setting of the parameters,
and "biologically plausible" is not yet earned.

### 9.10 The task
Claim C10 needs a world where wandering fails. In the first worlds a random walk does well, and in
the spiking core it outlives deliberating. In a world with food and water behind doors and a key to
fetch before each, a random walk lives a fifth of its life against half in the open world, and an
agent that knows the way lives all of it. No agent that deliberates can use it yet: it would need a
goal that serves another goal, the key for the food, which goals can't express (§4).

### 9.11 A first sense, and no motor modules
The worlds and most experiments still give concepts by hand, an input naming a concept directly. A
first sensory layer exists beside them: inputs drawn as noisy vectors from a few latent objects with
parts, in two senses that each see part of the latent space, with a view that can be restricted to
one part. Its encoders are fixed and exact on what they see, so it loses information but adds no
distortion. On it the mesh has its two channels (§5.2) and plasticity driven by the residual (§2).
A scene of regions gives attention something to select (§3). There is still no motor module for a gate
to hold, so curiosity and the motor gate (§4) wait.

---

## 10. Conclusion

The architecture is a mesh of replicated units, weighted inhibition that selects among them, a
workspace that broadcasts the selected state, a recorder that feeds history back, and goals that
evaluate from outside. Its dynamical claims (ignition, selection, succession, binding, sequences,
steering by trust) hold in a small implementation, each with a part whose removal undoes it. Its
claims about reasoning don't yet: deliberation is written by hand, and frames, compute slots and the
meta-order, which are what would make the system reason, wait on role binding, of which only a first
test exists. The recorder's
feedback does what it was for: without it the stream forgets its past. A first sense lets input
modules predict, and the residual of the prediction now holds, displaces and gates learning in
probes, and a residual that persists grows the mesh by subcategories. Attention, as inhibition lifted
on regions of the input, is moved by the residual, habit and the vote, each needed somewhere, and the
views it restricts give the mesh parts it reuses across wholes. A fact can be held with its roles,
either as an order of states read by a scan or as areas of input, and each way lacks what the other
has. A hierarchy over them, concepts for identity and a node per fact, gives both at once once recall
settles into one object at a time and a scene is seen through fixations; the direction of the chain still
comes from a scan given by hand, and using the bound facts to plan fails: recall falls into the most
shared content and a held goal doesn't steer it. Curiosity and the motor gate are designed and not built.
The operations recall lacks are being built as small circuits of the spiking core: an AND, a latch, a
selector and a gated register so far. Composing them into goals that steer recall, and then operations on
bound facts, is where the work goes next.

---

### Roadmap
The order of work, with what each step must show, is kept in [roadmap.md](roadmap.md). Done: a
lesion of the recorder (C9), a minimal sensory layer, the residual channel (C11), plasticity driven
by the residual (C16), a world where wandering fails (C10), specialisation, attention and
partitioning (C12, C14), and six tests of role binding (§9.7): the fourth chains and answers backward
in one system for facts of every format, with a scan given by hand; planning on a grid fails, with or
without a held position. The first motifs of a library of small circuits hold (an AND, a latch, a selector, a
gated register), a composition of them follows moves on a grid, and another chooses the move toward a goal
from values the network builds from the goal, around walls; the register and the planner learn their
transitions by exploring, the planner reaching the goal where it has explored. Next: roles.

---

### References

- Baars, B. J. (1988). *A Cognitive Theory of Consciousness*. Cambridge University Press.
- Baddeley, A. D., and Hitch, G. (1974). Working memory. In *The Psychology of Learning and
  Motivation*, vol. 8. Academic Press.
- Bi, G., and Poo, M. (1998). Synaptic modifications in cultured hippocampal neurons: dependence on
  spike timing, synaptic strength, and postsynaptic cell type. *Journal of Neuroscience*, 18(24),
  10464–10472.
- Block, N. (1995). On a confusion about a function of consciousness. *Behavioral and Brain
  Sciences*, 18(2), 227–247.
- Carpenter, G. A., and Grossberg, S. (1987). A massively parallel architecture for a
  self-organizing neural pattern recognition machine. *Computer Vision, Graphics, and Image
  Processing*, 37(1), 54–115.
- Changeux, J.-P. (title to be completed), p. 222.
- Dehaene, S., and Changeux, J.-P. (2011). Experimental and theoretical approaches to conscious
  processing. *Neuron*, 70(2), 200–227.
- Dehaene, S., Kerszberg, M., and Changeux, J.-P. (1998). A neuronal model of a global workspace in
  effortful cognitive tasks. *PNAS*, 95(24), 14529–14534.
- Dennett, D. C. (1991). *Consciousness Explained*. Little, Brown.
- Desimone, R., and Duncan, J. (1995). Neural mechanisms of selective visual attention. *Annual
  Review of Neuroscience*, 18, 193–222.
- Eliasmith, C., et al. (2012). A large-scale model of the functioning brain. *Science*, 338,
  1202–1205.
- Gazzaniga, M. S. (2000). Cerebral specialization and interhemispheric communication. *Brain*,
  123(7), 1293–1326.
- Hebb, D. O. (1949). *The Organization of Behavior*. Wiley.
- Hofstadter, D. R. (2007). *I Am a Strange Loop*. Basic Books.
- LeCun, Y. (2022). *A Path Towards Autonomous Machine Intelligence*. OpenReview.
- McCulloch, W. S., and Pitts, W. (1943). A logical calculus of the ideas immanent in nervous activity.
  *Bulletin of Mathematical Biophysics*, 5(4), 115–133.
- Minsky, M. (1974). *A Framework for Representing Knowledge*. MIT AI Laboratory Memo 306.
- Minsky, M. (1986). *The Society of Mind*. Simon and Schuster.
- Oudeyer, P.-Y., Kaplan, F., and Hafner, V. V. (2007). Intrinsic motivation systems for autonomous
  mental development. *IEEE Transactions on Evolutionary Computation*, 11(2), 265–286.
- Papadimitriou, C. H., et al. (2020). Brain computation by assemblies of neurons. *PNAS*, 117(25),
  14464–14472.
- Pfister, J.-P., and Gerstner, W. (2006). Triplets of spikes in a model of spike timing-dependent
  plasticity. *Journal of Neuroscience*, 26(38), 9673–9682.
- Plate, T. A. (1995). Holographic reduced representations. *IEEE Transactions on Neural Networks*,
  6(3), 623–641.
- Ponulak, F., and Hopfield, J. J. (2013). Rapid, parallel path planning by propagating wavefronts of
  spiking neural activity. *Frontiers in Computational Neuroscience*, 7, 98.
- Rao, R. P. N., and Ballard, D. H. (1999). Predictive coding in the visual cortex: a functional
  interpretation of some extra-classical receptive-field effects. *Nature Neuroscience*, 2(1),
  79–87.
- Redgrave, P., Prescott, T. J., and Gurney, K. (1999). The basal ganglia: a vertebrate solution to
  the selection problem? *Neuroscience*, 89(4), 1009–1023.
- Rizzolatti, G., Riggio, L., Dascola, I., and Umiltà, C. (1987). Reorienting attention across the
  horizontal and vertical meridians: evidence in favor of a premotor theory of attention.
  *Neuropsychologia*, 25(1), 31–40.
- Roelfsema, P. R., and van Ooyen, A. (2005). Attention-gated reinforcement learning of internal
  representations for classification. *Neural Computation*, 17(10), 2176–2214.
- Rosenthal, D. M. (2005). *Consciousness and Mind*. Oxford University Press.
- Schmidhuber, J. (1991). Curious model-building control systems. *Proceedings of the
  International Joint Conference on Neural Networks*, vol. 2, 1458–1463.
- Smolensky, P. (1990). Tensor product variable binding and the representation of symbolic
  structures in connectionist systems. *Artificial Intelligence*, 46, 159–216.
- Wilson, M. A., and McNaughton, B. L. (1994). Reactivation of hippocampal ensemble memories during
  sleep. *Science*, 265, 676–679.
- Wilson, R. I., and Nicoll, R. A. (2001). Endogenous cannabinoids mediate retrograde signalling at
  hippocampal synapses. *Nature*, 410, 588–592.
