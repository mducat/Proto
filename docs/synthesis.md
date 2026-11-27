# Synthesis: where Proto stands (November 2026)

A short account of this project for a prospective supervisor: the question, what has been shown so far, what
has not, and what comes next. The details are in the essay (`essay_v0.0.3.md`), the README's status table and
one file per experiment in `docs/experiments/`. Every number below is a mean with its standard error over seeds,
on seeds never used for tuning unless said otherwise. All outputs are functional markers; nothing here bears on
experience (essay §9.3, §9.4).

## The question

Can compositional reasoning (holding facts with roles, chaining them, searching for a path between two things)
be built from biologically plausible parts, organised around a global workspace?

The essay proposes an architecture: a mesh of replicated units linked by learning, an inhibitory layer that
selects which units win, a workspace that broadcasts the selected set as one **coherent state**, a recorder that
feeds recent states back, input modules that return a match and a residual, and goal units that evaluate what
the workspace holds. Its claim is that this organisation yields a *succession of coherent states* that goals can
steer, and that each functional marker of that succession (ignition, selection, succession, binding, recall,
deliberation) depends on a named part. The essay states 16 claims (C1 to C16), each with what would count
against it.

The method is the same throughout: build the smallest circuit that should show a marker, remove the part the
claim names (a **lesioned control**), and measure both on fixed seeds. Settings are tuned on one set of seeds and
reported on another.

## Two implementations

1. **A rate model** (experiments e01 to e26): the whole loop in a few hundred lines, to test the architecture's
   dynamics quickly.
2. **A spiking core** in Brian2 with LIF neurons (L01 to L51), which replaces the rate model's hand-written rules
   with local mechanisms, one at a time. A CuPy simulator of the same equations runs batches of seeds on one GPU
   (RTX 4070): 16 runs of L49 take 8 minutes there against 3 h 20 min on Brian2 over 24 cores. It is checked
   against Brian2 statistically, on about 8 seeds (`docs/tools.md`).

## What the rate model shows

- **The workspace's dynamics hold, each with a part whose removal undoes it** (C1 to C7, e01 to e07): ignition
  has a threshold, inhibition selects one of two equal stimuli, states end and follow each other, links learned
  during a state bind concepts, learned successor links give chains, and inhibitory weights steer a branch.
  These are known behaviours of recurrent networks with inhibition and adaptation; they show the architecture is
  workable, not that it is right.
- **The recorder's feedback matters** (C9, e11): without it a stream with no input never returns to a recent
  concept (0.00 against 0.72 ± 0.05).
- **A first sense and its residual** (C11, C12, C16; e12 to e17): the match holds a state and the residual
  displaces it, each lesion failing as predicted; a residual that persists becomes a subcategory that predicts
  new input better than plain allocation (error 0.049 against 0.111).
- **Two streams need two workspaces** (essay §9.2; e24, e26). Cutting the shared inhibition between two halves of
  the mesh gives two independent streams (onsets 0.03 ± 0.08 above chance), but the one workspace then records
  nothing: two unrelated concepts at once stay below ignition (e24). A workspace and recorder per half record both
  streams, about 17 states each (34.50 ± 0.11 in all, against 1.50 ± 0.11 for one workspace), with independent
  onsets (−0.07 ± 0.07) (e26). So the unity of the stream is kept by the coherence measure, and a second stream
  is recorded only by an observer of its own.
- **A negative result** (essay §6.3; e25). The essay predicts that weaker inhibition on the loops gives longer
  states *and* looser associations. Inhibition shortens states (184 ± 3 to 138 ± 1 steps) but leaves the
  associations that follow unchanged (about 0.2 at every level); adaptation, the control, moves both. The
  prediction is not met in this form, and the essay must change.
- **Where the rate model stops: roles and use.** It can recite facts with roles (e18 to e21: a fact and its
  reverse told apart, chains and backward questions at 1.00 ± 0.00), but the direction of a chain comes from a
  scan order given by hand, and it cannot *use* bound facts: planning on a grid reaches the goal less often than
  a random walk (0.17 ± 0.02 against 0.29 ± 0.03, e22). It lacks operations: a node that needs all its parts, a
  register, a gated write, a selector. That is why the work moved to the spiking core.

## What the spiking core shows

**The rate model's results again in spikes** (L01 to L18): selection and succession in LIF assemblies, chains by
STDP, binding by the triplet rule, a spiking agent in a world with needs. Low firing rates and competition pull
against each other, and each new mechanism needed earlier ones tuned again.

**Operations as small circuits** (L19 to L26). An AND, a latch, a selector and a gated register, each tested alone
with its lesions, then composed. A planner built from them reaches the goal on a 5 by 5 grid with walls on every
walk, in 1.01 ± 0.01 times the fewest steps, guided by a wave from the goal that sets pointers (L24; 0.10 ± 0.07
without the wave's pointers). Its transitions can be learned by exploring (L25: 0.96 ± 0.03 of steps right), and
planning on what was learned reaches the goal where the exploration went (L26: 0.70 ± 0.15).

**Facts with roles, recalled and chained** (L27 to L37). A register per role tells "A acts on B" from "B acts on
A" (L27); several facts of several relations are kept in synapses learned in one presentation and recalled by
either filler (L28, L30); recalls are chained across relations (L31); the program of a chain is held and stepped
through by the network on its own clock, and stops when no answer comes instead of inventing one (L32, L33). The
binding units are recruited by use rather than wired for every pair (L34 to L37), at some cost (chains 0.82 to
0.99 against 0.97 to 0.99).

**Search for a path between two objects** (L38 to L47). Asked how A relates to C, the network tries programs of
two relations and stops on the one whose answer is the goal. The tries are ordered by a wave learned while
storing the facts, so the first try is usually right (L41). On recruited units, with each step's unit amplified
(L45):

| L45, 40 seeds | Paths found | Tries | Unlinked pairs answered "none" |
|---|---:|---:|---:|
| full circuit | 0.94 ± 0.01 | 1.37 ± 0.07 | 0.96 ± 0.02 |
| without the amplifying loop | 0.92 ± 0.02 | | 0.99 ± 0.01 |
| without the learned wave (exhaustive order) | 0.95 ± 0.01 | 3.33 | |

A wrong program is almost never accepted. Run unchanged on 40 report seeds never used for tuning (L46), it finds
0.95 ± 0.01 of the paths as tuned, 0.93 ± 0.01 with 9 objects instead of 6, and 0.95 ± 0.01 with 3 relations
(nine programs) instead of 2. Scaled one setting at a time (L47), six of eight hand-set parameters hold over
±20 %; the registers' self-excitation is fragile (−5 % to +10 %).

**Working memory in synapses** (L48, L49). Prompted by that fragility, the origin and goal registers are held
silently in facilitating synapses and read by pulses, as in the synaptic theory of working memory (Mongillo, Barak and Tsodyks 2008). In L45's circuit
(L49, 40 seeds) the search finds 0.88 ± 0.02 of the paths against L45's 0.95 ± 0.01, and 0.05 ± 0.01 without
facilitation, the lesion. The trade-off: the weak side of the margin is gone (self-excitation at ×0.75 still finds
0.93 against 0.94), but too strong now fails (0.76 at ×1.25), and writing a question takes 1.4 s instead of 200 ms.
Checked against Brian2 on 8 seeds, the cost is larger there: −0.083 ± 0.031 against L45, paired by seed, against
−0.016 ± 0.010 on the GPU for the same seeds, while L45 itself agrees on both simulators. The sign holds on both;
the size is not settled. L45's registers are kept as the base for now.

**A path walked one step at a time** (L50). The program list replaced by one step repeated: follow the pointer the
wave set at the current object, ask, copy the answer in as the new agent, until the goal. Path length is no longer
wired, so a three-step question can be asked for the first time. On 40 report seeds, with no setting changed:

| L50, 40 seeds | Two steps | Three steps | Wrong (three steps) |
|---|---:|---:|---:|
| repeated step | 0.80 ± 0.03 | 0.63 ± 0.05 | 0.16 ± 0.04 |
| without the wave's pointers | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| without the copy | 0.05 ± 0.01 | 0.01 ± 0.01 | 0.13 ± 0.04 |

The lesions are clean: the walk is the pointers', and a path is compounded from steps. On the two-step task the walk
finds fewer paths than L45 (0.80 against 0.94): it is as sure as L45's guided try alone (0.79), and L45's programs were
the fallback that found the rest. Three steps fall a little short of compounding a step (0.72 expected): a dead end
cannot be undone yet, and each step adds a chance of a wrong relation. With every fact reversed (the mirror task) the
walk finds as many paths (+0.017 ± 0.019), but *which* paths it misses agrees with the original task hardly more than
chance (0.73 against 0.70): misses depend on the network's random draws, not on the structure of the question.

**Control by selection, on a bench** (L51a). The essay's "inhibition as control" (§3), as in the basal ganglia: each
command a channel, candidates driven by detectors of the network's state compete in a winner-take-all, and the winner
releases its command's gate and holds until a detector sees its effect. Alone on a bench (a chain of six objects, one
relation, 40 report seeds on Brian2), with nothing given after `start`, it finds 0.93 ± 0.02 of the paths in 1.3 s,
against 0.99 ± 0.01 in 2.0 s for the clock with L50's times; without competition 0.14, without the detector of
completion 0.03. Selection works as a mechanism and is faster, but is not yet as sure as the clock.

## Honest limits

- **Much is built in.** Weights are set by hand, circuit by circuit, and many settings sit between failures found
  in probes. The results show that the architecture can be made to work and which parts it needs, not that the
  theory is right. A change is judged against its own lesion, because a circuit's random draws alone move the paths
  found by about as much as some of the gains (L45).
- **The control is still a clock.** Every command of the search is a gate opened at a fixed time for a fixed time
  (selection replaces it only on a bench so far, L51a).
  In L46, at least 21 of 34 failures on the larger task come from a command ending before its effect, not from
  recall. Loading the question, the explore mode and the three moments of binding are cued from outside.
- **The walk cannot go back.** L50 removes the wired programs, but a walk stops on a dead end, the number of steps is
  the schedule's (four), and only one question form is asked.
- **The code is localist.** One population per object; systematicity over objects never met is not tested.
- **Deliberation in the agent is a hand-written loop** (C8 not established). Only when to deliberate and which
  need a plan serves have moved into the network (L16 to L18).
- **The worlds and tasks are small**: 6 to 9 objects, 2 or 3 relations, 12 facts.
- **The GPU simulator agrees with Brian2 on most measures, not all**: on L44 and L49 the gain over the previous
  circuit differed between simulators by about two standard errors, on 8 seeds.

## Next steps

In the agreed order (`docs/roadmap.md`):

1. **Control by selection on the walk (L51b).** First the failing walks of L51a on the tuning seeds, then the
   selection loop on L50's step, so that the walk can stop by itself and go back at a dead end, the gap L50 shows.
   Design agreed (`docs/design/control_by_selection.md`).
2. **The three moments of binding cued by the network**, on that selection loop, removing the last cues from
   outside in storage.
3. **The question chosen as well as the relation**, and the paths a recruited search still misses.
4. **Distributed codes and binding**, once three-step paths on the selection loop show where the localist code stops. Proposed form:
   replicated modules, objects held as tokens in identical slots linked in a direction
   (`docs/design/replicated_modules.md`, under discussion), first tested on a bench of four modules (L52), with
   patterns inside the modules after, so that role-filler binding can be tested on objects never met (essay §9.7).

## Pending at the time of writing

- **L51b**, selection on L50's walk, is not built; L51a's gap to the clock is being traced first.
- **The replicated-modules design (L52)** awaits agreement.

## What a thesis would ask

The project so far is a proof of concept of a method (lesioned controls, seeds held out, two simulators) and of a
first result: a spiking network, made of a handful of circuit motifs, stores facts with roles in one presentation,
chains them, and searches for a path between two objects, mostly guided right on its first try, now over paths
of three steps that no wired program could ask. The questions it
opens:

- Can the control of such a network be moved from a clock to selection by disinhibition, and does that make it
  robust on tasks it was not tuned on (longer paths, more objects, new question forms)?
- How far does a localist code go, and what does role-filler binding over distributed codes cost in a spiking
  network?
- Can the same architecture be learned rather than wired: units recruited by use (already in part), the wave
  learned while storing (already), the programs and their control (not yet)?
- Which of the essay's predictions fail (e25 already does), and what does that change in the architecture?
