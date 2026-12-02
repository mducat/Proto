# Design: replicated modules, objects as tokens (the form of roadmap item 7)

A proposal to agree on, not a plan to build now. It comes after L50 and L51b (paths of three steps on the selection
loop), and a small bench (L53, below) tests its one new claim before anything of the search is rebuilt. Nothing here
is run.

## The question

The spiking core is centralised: one register per role (agent, patient, relation, result, goal, origin), each with
one population per object, and the facts kept in one association (L34's recruited pools, L41's wave). Could the
architecture be made of *replicated* modules instead: identical "object" modules, each able to hold any object and to
bind directionally to another, so that a structure (a fact, a path, a program) is a set of modules linked in a
direction, and a program is a chain of such modules that drive effectors?

## Where it stands against the essay

It is a return to the essay rather than a break with it. §2 says that units are *replicated by default* and built
from a shared blueprint, and that a frame is a list of pointers to units. The spiking core moved away from that
because it was built motif by motif, each register made for its role. The current registers are already slots
holding one localist object each; what differs is that they are specialised by role, and that the facts go through a
central association. The proposal changes both:

1. **Identical modules**: the role is carried by the directed link between two modules, not by which module holds the
   object.
2. **Structure in the links between modules**: a fact or a path held as links between instances, not only as weights
   of one association.

## Two readings, and the one kept

- **A module per concept** (A, B and C each a module, linked by relation). This is the planner of L23 to L26 made
  general: facts as directed links between concepts, and search as a local wave. It adds little that is new.
- **A module per token** (kept): K identical slots, each of which can hold any of the N objects and link to any other
  slot. The same object can then appear twice in one structure ("A gives B to A", a path that comes back to an
  object, a program that repeats a move), which a code of one population per concept cannot hold: a chain of types
  is lost at the second A. Close designs to compare with: the Neural Blackboard Architecture (van der Velde and de
  Kamps 2006), whose structure assemblies bind to word assemblies and to each other through gated circuits; the
  stripes of the prefrontal cortex gated one by one by the basal ganglia (PBWM, O'Reilly and Frank 2006) and binding
  by indirection (Kriete et al. 2013); the operations on assemblies across areas (Papadimitriou et al. 2020).

## Fit with the thesis

The essay's claim is a succession of coherent states in one workspace. Replicated modules fit it if the modules do
the local, parallel work (hold, bind, propagate) and the workspace selects which module is current and broadcasts one
coherent state. The risk is that the work is done in the graph of modules alone, as L24's wave plans with no
workspace. Put well, that becomes a testable question for the thesis: what serial, selected states add to a parallel
graph of tokens. The control of L51 fits directly: each module has its own gate, and the selection loop chooses which
one opens, as the basal ganglia gate stripes in PBWM.

## Fit with item 7 (distributed codes)

Two separate axes. Replication says where a structure lives; a distributed code says how an object is coded.

| | Localist objects | Distributed objects |
|---|---|---|
| Central registers | the core today | the SPA's buffers (Eliasmith et al. 2012) |
| Replicated token modules | L53 below; close to the Neural Blackboard | the end point: many buffers of patterns |

With localist objects each module holds N item populations, and the directed links need gates for every ordered
pair of modules and relation: about K·N populations and K²·R gates. With a distributed code a module's size no longer
depends on N, and objects never met can fill a slot. The two go together, but doing both at once is too much for one
step: replication first (it tests tokens, on the localist code that works), then patterns inside the modules.

## What it buys, what it costs

Buys:
- types and tokens told apart: one object twice in a structure;
- structures of variable depth held with a fixed number of modules, and programs no longer wired;
- a natural route to effectors (C15): a program as a chain of tokens, each driving its object's effector when current;
- a story that scales, which the current 6 to 9 objects lack, and a link to a replicated cortical microcircuit.

Costs:
- binding does not go away: it moves to the object-to-module and module-to-module links, which must be written in one
  presentation;
- each new mechanism so far has called for the earlier ones to be tuned again; rebuilding the search on modules now
  would delay the first results on paths of three steps, which the synthesis waits on. Hence the order: L50, L51b,
  then this.

## The bench (L53): tokens in a sequence

The smallest test of the one new claim, tokens, on a bench like L51a's, from existing motifs.

**The circuit.** K = 4 identical modules. Each has an item register (`motifs.register`, L44's, OBJECTS = 6 items), a
latch `cur_k` (current) and, for every other module j, a directed link k → j through a gate (`motifs.gated`), closed at
rest. Each object has an effector population, driven by any module's item while that module is current.

**Writing** (one presentation per item): the object is shown; it is written into the first free module (L34's
recruitment: a residual and candidates, each holding the later ones off); the link from the module written just before
to this one is opened and held (a latch per link, or facilitating synapses as L48's), with no plasticity across
trials.

**Running**: the first module is set current; the current module drives its object's effector, and after a fixed
dwell (or, on L51's loop, when the effector is seen) it hands over through its open link and resets itself. The run
stops when the current module has no open link.

**Tasks.** Sequences of 3 or 4 objects drawn from 6, half without repeats and half with one (A B A C, A B C B).

**Conditions:**
- *tokens*: as above;
- *chain of types* (the reference): the same objects chained by successor links between their populations (L02's
  STDP rule), learned in the same presentations;
- *no links between modules* (the lesion of the directed links): the modules fill, but the order after the first is
  left to competition;
- *one module* (no replication): each item overwrites the last.

**Measures:** sequences run whole and in order, positions right, and runs that loop or stop early, with and without
repeats, means with standard errors over seeds. Settings tuned on `TUNING_SEEDS`, reported on `REPORT_SEEDS`.

**Done when** tokens run sequences with a repeat about as well as sequences without, the chain of types fails at the
repeat (it cannot tell which successor of A follows), and both lesions fail as predicted.

**Then.** Links labelled by relation between modules (a gate per relation on each link), so that a set of facts can be
held as tokens and L50's step runs on them: follow the link of the asked relation from the current module. That is the
point where the bench joins the search, and where item 7's patterns can go inside the modules.

## Open questions

- Gates for every ordered pair of modules grow as K²; K stays small (4 to 8, near the capacity of working memory), or
  the links go through a shared pool of pointers, at the cost of a second binding.
- How a module reaches every object: in the bench each module has its own item populations, wired to the object
  inputs; a shared concept layer read by every module, as the essay's copies linked to one concept (§9.7, e19), is the
  more faithful form and is left for later.
- Whether tokens are held by firing (L44's registers) or silently in synapses (L48, L49), which would let more of them
  be held at once.

## L53, built and reported

`docs/experiments/lif/08_tokens/l53_lif_tokens.md`: on 40 report seeds, tokens play sequences with a repeat at 0.91
± 0.02 against 0.94 ± 0.02 without (paired −0.037 ± 0.028); the chain of types, built from the same latches rather
than L02's STDP, 0.98 without and 0.00 with; no links 0.01, one module 0.00. Departures from the bench above: the
first free module wins (a winner-take-all of four equal candidates chose none in 150 ms), so the links coincide
with the modules' order; the link is set by the new module's recruitment relayed while the last module's latch is
on; the run hands over on a dwell of two slow stages, each unit current once.

## L54, built and reported

`docs/experiments/lif/08_tokens/l54_lif_token_facts.md`: facts as pairs of tokens joined by a latch per relation,
L50's step on its clock finding the agent's tokens by content. One, two and three steps at 1.00, 0.99 and 0.97 on 40
report seeds, as a chain of types with labels; without labels about 0.5. The facts are consistent, so the test that
needs tokens is still ahead.

## L55, built and reported

`docs/experiments/lif/08_tokens/l55_lif_token_path.md`: the case only tokens hold. In X r1 A r2 B r3 A r2 C a step
from the token reached (a register of the current token) answers 0.99 and 0.97 at the two visits of A, where a chain
of types answers 0.50 and 0.03 and a step finding tokens by content 0.58 and 0.25 (40 report seeds).

## L56, built and reported

`docs/experiments/lif/08_tokens/l56_lif_selected_token_walk.md`: L55's token step driven by L51a's loop (ask, clear,
copy, clear the token reached, stop), a walk to a goal with nothing timed from outside but the question: goals two and
four steps away at 0.97 and 0.93, 0.98 of them along the path; a step by content on the same loop 0.53 at the first A.

## L57, built and reported

`docs/experiments/lif/08_tokens/l57_lif_freed_tokens.md`: modules tagged by context and wiped by a forget input; a
path written into the modules a freed structure left and past a kept one (links from module 2 to 6) is walked at
0.99 and 0.99 on three and four steps (40 report seeds), so the links no longer follow the order of filling.

## L58, built and reported

`docs/experiments/lif/08_tokens/l58_lif_relation_walk.md`: L50's step on tokens with the relation of each step chosen on
L56's loop (four slots consumed one at a time). A relation leading nowhere is answered none at 0.82 (0.06 without the
choice); two and four steps 0.82 and 0.54, the count of steps the weak part.

## L59, built and reported

`docs/experiments/lif/08_tokens/l59_lif_answered_freed.md`: a structure freed by the network once its question is answered
(the question's context relayed while `found` drives its forget); the next structure, written into its modules, walked at
0.95 (40 report seeds), a kept structure 0.99; without the freeing 0.42, never along its tokens.

## L60, built and reported

`docs/experiments/lif/08_tokens/l60_lif_pointers.md`: pointers of log₂K bits instead of wired links, read onto an address
bus and decoded with a veto by mismatching bits: L55's path at 1.00 to 0.98 (40 report seeds), as the wires, at 13k neurons
against 21k for 8 modules and 2 relations, and growing as K log K rather than K² (the open question above).

## L61, built and reported

`docs/experiments/lif/08_tokens/l61_lif_patterns.md`: objects as patterns (3 of 8 units, 11 objects) inside the modules,
with L60's pointers and a clean-up memory for the answer: L55's path at 0.87 to 0.95 (40 report seeds), wrong 0.01. The
lower-right cell of the table above, replicated token modules holding distributed objects, in its first form.

## L62, built and reported

`docs/experiments/lif/08_tokens/l62_lif_bound_links.md`: module identities as patterns, one link store per module bound by
a permutation per relation; the relation bound to the link (a relation leading nowhere answered none at 1.00, 0.14 with
one key), the path at 0.74 to 0.88 (40 report seeds).

## L63, built and reported

`docs/experiments/lif/08_tokens/l63_lif_superposed_links.md`: two links bound into one store, read at 0.90 and 0.93 (40
report seeds) with a soft veto at the decode, while a relation leading nowhere is still answered none (0.95).
