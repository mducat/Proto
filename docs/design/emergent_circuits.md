# From wired circuits to emergent ones

Written 2026-12-23 at Mathias's request: the network language has moved the research away from bio-realistic
systems, and this is a theory of how a system with the same capacities could be built so that they emerge. Nothing
here had been run; nothing below is a result, except the note on experiment 1 under
*First experiments*. References are cited from memory unless `docs/positioning.md` already
marks them otherwise, and are to be found and read before a claim rests on them.

## Summary

The impression is right, and it can be measured. A circuit written in the network language gives the same rows when
it is run as boolean gates (`--lite`, `--gates`) as when it is run as spiking neurons, clocks apart. So the function
sits in the wiring diagram the designer wrote, and the neurons only carry it out.

That does not make the work since L64 wasted. The wired circuits are a specification: they say which operations are
enough for each capacity, how many neurons they cost, how long they take and how they fail. Most work on emergence
has no such target.

The proposal is to keep the capacities and move the design from the wiring to three things a genome could plausibly
carry:

- **One generic column**, repeated, whose regimes are the language's operators (coincidence, gate by disinhibition,
  latch, timer). No column is given a role.
- **Local plasticity rules**, each with a third factor (surprise, reward, need), that write the task's structure into
  the weights while the network lives.
- **A coarse plan of areas** given as connection statistics: a fast store, a slow associative sheet, a workspace, and
  a gating loop that learns the control the circuits now spell out as states.

The central bet is the last point: that the control program (which relation next, when to stop, fetch then grasp then
return) can be learned as gating by reward, instead of being written. It is also the least certain. The experiments
below start with what is cheap and likely, and reach that bet third.

## Decisions (Mathias, 2026-12-23)

- **A prior found by gradient is a last resort.** Such searches are too long for the project's means. The route is
  reopened only with a PhD position and access to a supercomputer.
- **This track is a separate tree of experiments.** The gate experiments were a check of how much the pre-written
  weights show beyond an ordinary programming language. They stay as controls and comparators: their statistics are
  known and they can be inspected.
- **The work starts with experiment 1, the column.**

## Diagnosis: what the network language moved

The language made each population a logical term. A line of `circuit.net` reads `come_to_it = on_spot & fetching`,
and a state is `cleared by` named events. Four consequences follow, each visible in the repository.

1. **The spikes are not needed for the outcome.** `--lite` gives the LIF runs' outcomes on L62 to L101 except the
   clocks (README). If a boolean run agrees, noise, rates and dynamics contribute timing and failures, not the
   computation.
2. **The code is localist.** The network of `lib/agent/agent_looks` has 231,400 neurons in 11,164 populations joined by
   28,951 projections: about 21 neurons a population, each population named for one function. Only a token's identity
   is a sparse code (five units of 64).
3. **The control is a program.** The order of an agent's acts is a chain of states (`fetching`, `grasping`, `homing`,
   `applying`), each set and cleared by lines someone wrote. The network runs the plan; it did not find it.
4. **Learning writes contents, never structure.** One rule exists, the fast three-factor write of L80, and it stores a
   link in a place wired for links. What a token, a relation, a question or a stage is was decided before the run.
   The eye is trained offline by gradient.

The earlier core went the other way. L01 to L18 had STDP chains, the triplet rule, spontaneous states and replicas,
and nothing addressed by name. It stalled on tuning: each mechanism needed its weights found again, and "biologically
plausible is not yet earned" (essay §9.9). The language was the answer to that wall. It bought speed, reproducibility
and reach, from single motifs to an agent that supposes, plans and tells another what it found.

### What stayed biological

- LIF neurons with noise, and a winner-take-all that lets noise decide (L108).
- Ignition and competition in the workspace (L110), which come from recurrence and shared inhibition.
- The fast write gated by a third factor (L80), and by what was not predicted (L111).
- Effectors nobody names, known by the moves felt (L127). This is already emergence of the kind asked for.
- The habit of lesions, and of reporting times, errors and capacity as predictions.

### The distance, stated fairly

The NEF and the SPA are not emergent either: their weights are solved offline from the function wanted. So the wired
circuits are not behind the nearest literature on this point. The gap is with the essay's own aim ("grow the rest
around the workspace") and with the developmental line of Changeux and Dehaene (Volzhenin, Changeux and Dumas 2022).

## What "emergent" should mean here

Emergent cannot mean that nothing is given. A brain starts with cell types, areas, connection statistics, plasticity
rules and neuromodulators, all carried by a genome far too small to list synapses (Zador 2019, "A critique of pure
learning"). The useful question is what kind of thing is given, and how much.

Four tests make it operational:

1. **No population is addressed by its function.** What is given names cell types and areas, with probabilities,
   delays and time constants. It never names a token, a relation, a stage or a question.
2. **Task structure lives in weights changed by local rules.** A rule sees the presynaptic spikes, the postsynaptic
   state and one broadcast factor. It runs while the network lives, not offline.
3. **Function is found afterwards.** What a group of neurons does is read by decoding and by lesion, as an
   experimenter would on a brain, and was not written before the run.
4. **The given part is short.** Its description fits in a page of parameters, against 408 lines for L129's own
   circuit on top of its libraries.

### A ladder, to say where each experiment stands

| Level | What is given | What the network finds | In the repository today |
|---|---|---|---|
| 0 | Every population and projection | Nothing but contents | Most of L62 to L131 |
| 1 | The motif and its places | Which weight within it | Links (L80), rules on kinds (L83 on), effectors (L127), signs (L104 on) |
| 2 | A generic column and an area plan | Which column holds what | Recruited units (L34, L42), essay §9.5 |
| 3 | The same, and reward | The order of operations: control | Nothing yet |
| 4 | Neuron types and rules only | The column's operators themselves | L02 (STDP chains), L08 (spontaneous states) |

The proposal aims at levels 2 and 3 for the whole agent, with level 4 shown once on a single column. Level 4
everywhere is a research programme of its own.

### One number to report

Each experiment could report its **share of designed synapses**: among the synapses that matter for the task (those
whose lesion changes the result), the fraction whose weight was set by the designer and not by a rule. The wired
circuits sit near 1. A falling number, at equal capacity, is the progress this direction claims. It also guards
against a prior that hides the design. Defined and counted on 2026-12-26 as the **innate share**, over all synapses rather
than those whose lesion matters: `docs/design/innate_share.md`.

## Proposed architecture

Three things are given: one column, a few local rules, and a plan of areas as connection statistics. Everything a
task needs beyond that is written by the rules while the network lives.

    Senses ---------> Workspace <--------> Slow associative sheet
                        |  ^   ^                    ^
    Effectors <---------+  |   |                    | replay at rest
                           |   +--------------> Fast store
                  reads and gates                   ^
                           v                        |
                      Gating loop                   |
                           ^ reward                 | surprise
                Needs and neuromodulators ----------+

Every exchange with the workspace passes through gates the gating loop opens. Today those gates are opened by lines
of `circuit.net`.

### The column: the language's operators as regimes of one circuit

The column has excitatory cells with sparse recurrence and three inhibitory types, as in cortex: fast feedback
inhibition (PV-like), slow lateral inhibition (SOM-like), and cells that inhibit the inhibitors (VIP-like). Each
operator of the language is a regime of it.

| Operator in `circuit.net` | Regime of the column |
|---|---|
| `a & b` | A threshold only two inputs together cross |
| `!x`, winner-take-all | Fast feedback inhibition |
| A gate | Disinhibition: VIP-like cells silence the lateral inhibition (the motif library already has it) |
| `state`, `cleared by` | An attractor held by slow recurrent excitation, ended by an inhibitory pulse |
| `slow(...)` | Adaptation, or facilitation with its own time constant |

So the operators can stay. What changes is who decides which column takes which regime, and which column talks to
which.

### The rules

- **Fast Hebbian write, gated by surprise.** L80's rule with L111's third factor, unchanged, on the fast store.
- **Slow STDP with inhibitory plasticity and homeostatic scaling** on the associative sheet. Inhibitory plasticity
  makes each neuron's inhibition track its excitation (Vogels et al. 2011), and assemblies then form and stay stable
  (Litwin-Kumar and Doiron 2014; Zenke, Agnes and Gerstner 2015). This is the direct answer to the tuning wall of
  §9.9: the balance is learned.
- **Reward-modulated plasticity with eligibility traces** on the gating loop's inputs (Izhikevich 2007; Frémaux and
  Gerstner 2016). A synapse active before a gate opened is marked; reward arriving seconds later changes it.
- **Excitability that rises with disuse**, so that new content recruits neurons that hold nothing yet. This is the
  allocation rule §9.5 lacks.

### The areas

- **Fast store** (hippocampus-like). A sparse random expansion separates inputs; fast recurrent synapses bind what is
  active together. A token is the assembly novelty recruits, a link is an association between two assemblies in a
  context.
- **Slow associative sheet** (cortex-like). It learns over many showings what recurs: kinds, by the overlap of their
  members' codes.
- **Workspace.** Long-range recurrence and shared inhibition. Ignition already comes from the dynamics (L01, L110).
- **Gating loop** (basal ganglia and thalamus). It reads the workspace and opens columns by disinhibition. Its input
  weights are plastic. This is the scheme of PBWM (O'Reilly and Frank 2006); the SPA has the same loop with weights
  set by design.
- **Needs and neuromodulators.** Reward is the reduction of a need (L120, Keramati and Gutkin 2014). Surprise is the
  failed prediction (L111). Both are broadcast, as third factors.

### Two more pieces of time

A slow rhythm can replace the clocks the protocol or a chain of stages gives: one cycle is one step, read at one
phase and write at the other (Hasselmo, Bodelón and Wyble 2002). This is the theta-gamma item already listed in
`docs/positioning.md`.

At rest, the fast store replays into the slow sheet. That is the essay's sleep (§6.2) and the standard account of two
learning systems (McClelland, McNaughton and O'Reilly 1995).

### What is still designed

The area plan, the constants of the rules, and the order in which the world shows things. The last matters most: the
families from the map to the puzzles are already a curriculum, and an emergent network will need one.

## Capability by capability

Each capacity the wired circuits have has a candidate mechanism of the emergent kind. The table is sorted from the
most likely to work to the least. "Bet" is a judgement, not a measurement.

| Capacity | Wired today | Emergent candidate | Bet |
|---|---|---|---|
| Ignition, one content at a time (L110) | Recurrence and shared inhibition | The same; nothing to change | Done |
| Effectors (L127) | Kept for the move felt | The same | Done |
| Needs that compete (L120) | Which thing meets which need is wired | Mutual inhibition between needs; what meets a need learned by its reduction | Likely |
| Confidence (L113, L121) | A wired monitor of the workspace's competition | The margin is already in the dynamics; only its readout is learned, by reward on declining | Likely |
| A token for an individual (L53 on) | A module with an assigned code | An assembly recruited by novelty in the fast store, among the most excitable neurons | Likely |
| A fact shown once (L80) | A one-bit synapse in a place wired per relation | A fast association between two assemblies, in the context of a third that stands for the relation | Likely |
| Kinds and inheritance (L81) | Traits given, exact match | Overlap of distributed codes; a member completes to its kind's pattern | Likely |
| Writing by surprise (L111) | The prediction is a question of the loop | A mismatch between what the sheet predicts and what arrives, broadcast | Likely |
| The slots of a question (L70) | Three slots wired | Items in successive fast cycles of a slow rhythm, or held silently by facilitation (Mongillo, Barak and Tsodyks 2008) | Open |
| The planning wave (L67, L129) | A chain of stages | Activity spreading from the goal over learned links between places, leaving a direction by STDP (Ponulak and Hopfield 2013); L25 and L26 are precedents | Open |
| Relations found, not named (L122) | Found among anonymous permutations | Context assemblies that group the transitions sharing a structure, as in the Tolman-Eichenbaum machine | Open |
| Suppositions (L116 to L119) | Layers of their own | A link written in the fast, decaying component only, made lasting if reward confirms it: synaptic tagging and capture (Frey and Morris 1997) | Open |
| The loop of questions (L69 to L75) | States and gates, written | Gating learned by reward: which relation to follow, when to stop | Hard |
| The order of acts (L128, L129) | `fetching`, `grasping`, `homing`, `applying` | The same gating, with sub-goals learned from delayed reward | Hard |
| A chain as one token (L118) | A sign's token holds the chain | A sequence compressed by replay into one assembly that the gating loop can call | Hard |

Three remarks on this table.

**The supposition row would be a result of its own.** Tagging and capture is a known synaptic mechanism for "written
provisionally, kept if it mattered". To the author's knowledge nobody has used it for hypothetical reasoning; this
was not searched. `docs/positioning.md` already notes that one search found no neural model of suppositions.

**The "hard" rows are one problem.** All three ask a network to learn an order of operations from a reward that comes
late. Local rules with eligibility traces learn short orders. Long ones need shaping by a curriculum, or the teacher
route of the next section.

**Distributed codes change the laws.** The wired store is all or none (a fourth link silences a token; eighteen
tokens fill the code). Assemblies that overlap fail gradually, and confuse things that resemble each other. Those are
predictions a person can be tested on, and the wired circuits cannot make them.

## The wired circuits as a target

The wired circuits give the emergent ones something rare: a known answer to compare with.

**As a control.** Each emergent experiment runs the wired circuit on the same seeds and the same world. The claim is
then a difference in what was given, at a stated cost in success, time and neurons. This is the lesioned-control
habit applied to the design itself.

**As a detector.** After learning, one can ask whether the network found the wired solution or another. Does a
relation still cost about 800 ms? Does the same lesion remove the same marker? Do decoded assemblies behave as
tokens, links and gates? A different solution that works is the more interesting outcome.

**As a test bench for the decoder** (Mathias's point). A decoder is needed to read a learned network. It can be
developed on a wired circuit with its names removed: given only the populations and projections, it should recover
the structure of the code (tokens, links, gates, stages). A decoder that cannot do this on a circuit whose answer is
known cannot be trusted on a learned one. **Built** (2026-12-28, `docs/design/decoder.md`): one reader for memory held in
written synapses (S03), one for memory held as state (L62).

**As a teacher, when discovery fails.** A generic network can be trained to reproduce the wired circuit's activity by
a local error-driven rule: FORCE-style learning in spiking networks (Nicola and Clopath 2017), or the PES rule of
Eliasmith's own group (MacNeil and Eliasmith 2011). That is not discovery. It does turn a localist circuit into a
distributed one that shares neurons between functions, and tests whether the function survives there. It is also the
form of the question Eliasmith's group would recognise.

A further route exists: an outer loop that searches the prior itself by gradient (e-prop, Bellec et al. 2020, or
surrogate gradients), standing for evolution, with only local rules inside a life. It is the most general and the
most expensive, and it moves the design into an optimiser instead of removing it. Kept as a last resort (decisions
above).

The network language keeps a role. It describes the wired controls, and it could describe the prior: a column and an
area plan are short programs in it once it has a statement for "connect these two areas with this probability" and
one for a plasticity rule. What it would lose is `--lite` and `--gates`, since a learned circuit is not a set of
gates. A fast stand-in would be needed: assemblies simulated as units, as in the assembly calculus (Papadimitriou et
al. 2020).

## First experiments

Five experiments, in order, each with its wired counterpart as control. Each is small enough to fail quickly.

| # | Question | Given | Success | Controls |
|---|---|---|---|---|
| 1 | Is one column enough for the operators? | One parameter set; inhibitory plasticity sets the balance | AND, gate, latch and timer each pass the motif bench's tests (L19, L20) with no weight differing between them, and hold over ±20 % of each parameter | Inhibitory plasticity off; the hand-tuned motifs |
| 2 | Do tokens and links survive without assigned places? | A fast-store pool, the rule of L80, excitability that rises with disuse | L68's questions answered at the wired rate up to a stated load; then a curve of errors against load and against overlap | Wired L68; recruitment by chance (no excitability rule) |
| 3 | Can one control decision be learned? | The gating loop, reward when the answer is right | L69's choice (climb `is a`, or answer) reaches the wired rate; trials to get there; time per relation after learning | Reward shuffled; gating weights frozen |
| 4 | Does a plan come from learned links? | Places as assemblies of experiment 2, STDP during replay | Paths found on L67's maps; time against distance, compared with the wired wave | Replay off; the wired wave |
| 5 | Do they hold together? | 1 to 4 in the world of L66, shown in a curriculum | A need met by a walk nobody scripted; the share of designed synapses reported | L129 on the same seeds |

Experiment 2 is the "distributed codes" work already listed first in `docs/positioning.md`. It can be done as planned
and counted here.

**Two points decide whether to go on.** After experiment 1: if the balance does not set itself, the tuning wall of
§9.9 is still standing and levels 2 and 3 will be slow. After experiment 3: if a single decision is not learned from
reward, the central bet fails in this form, and the teacher route becomes the plan.

**For a supervisor, experiment 3 is the one to show.** One control decision, written in the wired circuit and learned
in the other, with the same times and the same lesion profile, makes the argument of this document in one figure.

One check comes before any estimate of time: which plasticity the GPU simulator can run beyond L80's write. Slow
STDP, inhibitory plasticity and eligibility traces may each need work there, and Brian2 alone is limited to short
runs.

**Experiment 1, done on 2026-12-24** (S01, `docs/experiments/emergent/s01_one_column.md`). The four operators pass from
one set of weights, on 12 report seeds of 12. The balance does set itself: the inhibition is learned from zero, and
makes up for part of a ±20 % change of the other weights. The drive that picks the operator is still given, and has to
be right within about 10 % for the AND and the timer. **S02** (`s02_tone_learned.md`) has the column learn it from what it
lives in each context, by the same rule: the signal then only names the situation, and stands ±20 %.

**Experiment 2, done on 2026-12-24** (S03, `docs/experiments/emergent/s03_recruited_tokens.md`). Tokens and links do
survive without assigned places: one fact is recalled at the wired rate (0.97), all of L68's relational questions at 0.924 ±
0.022 against 0.977 ± 0.023, up to a stated load of 18 things and 18 facts. What is lost first is silence: a relation that leads
nowhere gets an answer one time in nine. Overlap costs only from three quarters of the features shared.
A true lottery (cells drawn from outside) does as well to 18 things and better at 24 and 36: the excitability rule is a
local way to get what a chance allocation gives, not an improvement on it. Sets dealt without replacement hold 48 things
at 0.97, so recruitment, not binding, is what limits the store.

**Experiment 3, done on 2026-12-24** (S04, `docs/experiments/emergent/s04_learned_order.md`). The decision is learned from
reward: in L69's circuit, 12 lives of 12 come to ask the relation first and climb if it fails, within 16 questions, with a
broadcast reward 1 s after the answer and no teacher. The lesion profile is the wired one. The times are not: a climb takes about
2.0 s against 1.15 s, because the vain step before a success is paid with it. With marks that fade faster and cost more, so that each choice pays for the time it waits, the step goes in 7 lives
of 12 (1396 ms a level) and stays in the 5 whose two weights rise or stall together: a rule that scores each channel
alone does not make them compete. A second signal, from the loop itself, that punishes a choice that changes nothing does better (13 lives of
16, tuning seeds) but not in every life: its marks are the channel's, so it also reaches the right choice made just before. What is given stays large: the situations and the channels
are named in advance, and 5 % of the decision's synapses are learned.

**The value's result is withdrawn (2026-12-25)**: with the reward withheld, the same circuit still learns part of the chain, because its signal of a rise fires at any new situation and only the right act brings one. The reward alone is not touched. Controls are running.

**Experiment 3, continued on 2026-12-25** (S06, `docs/experiments/emergent/s06_learned_sequence.md`). A sequence is learned too: twelve choices from one reward at the end, by 12
lives of 12, when the network also learns what each situation is worth and each choice is paid by the rise it brings; S04's rule, with S04's values, stops
between 8 and 12; with marks set for the length it learns twelve as well, and faster. The situations and the acts are still given. In L69's circuit it is not reliable (10 lives of 16 without the useless step).

**Experiment 4, done on 2026-12-25** (S05, `docs/experiments/emergent/s05_learned_plan.md`). A plan does come from learned
links, over a short reach: on L67.1's questions, near goals 0.96 ± 0.04 against 0.88 ± 0.07 wired, far ones 0.50 ± 0.09 against
0.88 ± 0.07 (0.12 ± 0.09 with no wave). Its limit is the order of arrival, which holds to three steps; then the
places light together. A slower wave or a rhythm (190 settings) does not carry it further, so the lack of a clock is not shown to be the cause. The mode that starts the wave is still given.

## Risks

- **The control may not be learned.** Learning an order of operations from late reward with local rules is unsolved
  at this scale. Experiment 3 is sized to find out on the smallest case.
- **The tuning wall may return.** L01 to L18 stopped there. Inhibitory plasticity and homeostasis are the usual
  answer, and experiment 1 tests whether they are one here.
- **The fast tools are lost.** `--lite` and `--gates` made dozens of quick tries possible. A learned network needs
  full runs, over a life long enough to learn. The pace would drop unless a fast stand-in is built.
- **Results get harder to read.** A wired run fails at a line one can name. A learned one fails statistically, and
  the pages and viewers would need decoding added.
- **"Emergent" can be faked.** A detailed enough prior is a wiring diagram under another name. The share of designed
  synapses is meant to keep this honest.
- **The audience shifts.** This direction speaks to the developmental reading of the workspace (Changeux, Dehaene,
  Dumas) and to the assembly and plasticity literature (Maass, Legenstein, Clopath, Zenke). For Eliasmith's group the
  teacher route is the closer one.

## Related work

All cited from memory, to be found and read before a claim rests on them. Those already in `docs/positioning.md` keep
the status given there.

| Topic | Reference | Bears on |
|---|---|---|
| What a genome can carry | Zador 2019, Nature Communications | The definition of "given" |
| Inhibitory plasticity and balance | Vogels, Sprekeler, Zenke, Clopath and Gerstner 2011, Science | Experiment 1 |
| Stable assemblies from plasticity | Litwin-Kumar and Doiron 2014, Nature Communications; Zenke, Agnes and Gerstner 2015, Nature Communications | The slow sheet |
| Reward and eligibility traces | Izhikevich 2007, Cerebral Cortex; Frémaux and Gerstner 2016, Frontiers in Neural Circuits | The gating loop |
| Learned gating of working memory | O'Reilly and Frank 2006, Neural Computation (PBWM) | Experiment 3 |
| Two learning systems, replay | McClelland, McNaughton and O'Reilly 1995, Psychological Review | Fast store and slow sheet |
| Read and write phases of a rhythm | Hasselmo, Bodelón and Wyble 2002, Neural Computation | The step's clock |
| Silent working memory | Mongillo, Barak and Tsodyks 2008, Science | The slots of a question |
| Tagging and capture | Frey and Morris 1997, Nature | Suppositions |
| Planning by a wave and STDP | Ponulak and Hopfield 2013, Frontiers in Computational Neuroscience | Experiment 4 |
| Assemblies as units of computation | Papadimitriou et al. 2020, PNAS; Müller et al. 2020, eNeuro | Tokens, links, a fast stand-in simulator |
| Relations as shared structure | Whittington et al. 2020, Cell | Relations found |
| A developmental workspace | Volzhenin, Changeux and Dumas 2022, PNAS | The nearest emergent neighbour |
| Local approximations of gradients | Bellec et al. 2020, Nature Communications (e-prop) | The outer-loop route |
| Teaching a spiking network a target | Nicola and Clopath 2017, Nature Communications; MacNeil and Eliasmith 2011, PLoS ONE | The teacher route |
