# Roadmap

Claims C1 to C16 and section numbers are those of the essay (`essay_v0.0.3.md`, §1.2).

The ultimate aim: symbolic structures that allow compositional reasoning (operations, inference) in
biologically plausible networks. The essay's compute slot (§3: comparison, combination, substitution)
is where it would happen. The rate model does none of it: a bound coalition such as `A+B` is a conjunction
with no roles, so "A acts on B" and "B acts on A" are the same state, and the deliberation that
composes steps into a plan is written by hand. The spiking core does a part of it, since its facts have
roles (L27 on) and its objects are tokens (L53 on).

## Where things stand

- The rate model's steps 1 to 7 are done. Step 8, role binding, is where the work is: the rate model
  recites bound facts (experiments 18 to 21) but can't use them to act (22, 23), and lacked the operations
  a use needs.
- Since L19 those operations are built as motifs of the spiking core, and new mechanisms start there:
  a composition of motifs runs in minutes since circuits are built as a few large Brian2 objects (as fast
  as the rate model), and a motif is tested alone with its lesions before it is composed. The planner that
  failed in the rate model (experiment 22) works as motifs (L23), from the goal alone, and around walls on
  a larger grid (L24). The position register's transitions are learned by exploring (L25), and the
  planner's wave links with them; the planner works on what was learned where the exploration reached (L26).
- The two tracks meet in part. The planner's transitions are learned (L25, L26), but each pair (place, move)
  has its node and comparator in advance, the place reached is shown, and the exploration is random; and
  the planner chooses moves, it doesn't bind roles. The order below closes those gaps.
- Since then (December 2026) the work is on the spiking core's tokens: bound links (L53 to L65); a map explored,
  written and planned on (L66, L67); knowledge placed on it, inherited, told as rules and reasoned over (L68 to L75);
  puzzles solved by acting, facts found by trying (L76 to L79); links held in synapses (L80); kinds deduced and seen,
  a rule induced (L81 to L84); rules with and, or and not (L85 to L89); the world itself found by walking (L90 to
  L92). `docs/synthesis.md` gives the account, the README's table the numbers; what comes next is under "Next, from
  2026-12-13" below.

## Next, in order

The order puts first what is cheap and settles a claim. Each step is an experiment with its lesioned
control, its own file and a line in the README's table.

1. [x] **Walls and a larger grid (L24).** On a grid of 5 by 5 with walls, the spread field of L23 fades
   (0.10 of walks reach the goal). A wave of latches from the goal doesn't fade, and a comparator per
   transition sets a pointer where the wave came from: every walk reaches the goal, around the walls, in
   1.01 times the fewest steps. The pointers had to be read through depressing synapses, and many settings
   sit between failures.
2. [x] **Learning the transitions.** The nodes of the position register and the preview nodes are wired
   by hand. L25 learns the register's: a node per pair (place, move) binds to the place reached by a
   triplet rule while the network explores, shown where it arrives; 0.96 of steps go right after 400
   moves (0.99 wired), once the gates read the places through depressing synapses. L26 learns the wave's
   links in the same exploration (the register's node teaches the pair's comparator): 0.91 of pairs right,
   and 0.70 of walks reach the goal (1.00 wired); every walk that fails needed a pair never met. The
   preview nodes and comparators belong to their pair and depend on nothing in the world. Done when they form from lived transitions (place, move, place reached), in the spiking core
   (STDP between the populations of the motifs, or a node allocated per new conjunction, as the rate
   model's conjunction nodes), and the planner of L23 works on what was learned. This is where the two
   tracks meet: experiment 22 failed with learned transitions and no operations, L23 works with operations
   and no learning.
3. [ ] **Roles with motifs (step 8's criterion).** With registers, gated writes, selectors and strict
   ANDs, a fact as roles held in registers (who, what, on whom) and read through gates. Done when "A acts
   on B" and "B acts on A" are told apart and unbound for combinations never seen, and a question is
   answered from the roles rather than the order of presentation (the open point of experiment 21).
   L27 does it for one fact at a time, the roles given by cues from outside: a register per role, written
   and read through gates, tells a fact from its reverse whichever role is presented first. Left: several
   facts at once, each pair of roles bound to its fact, and questions by filler ("whom did A act on?").
   L28 does both, with one relation: the facts kept in two associations learned in one presentation
   (agent to patient, patient to agent), recalled by a filler both ways. L29 chains the recalls: an answer
   kept, copied into a role and asked about again, on a clock and with a program of questions given from
   outside. L30 binds facts of several relations: a unit per pair (relation, object), which the associations
   learn from, recalls each fact by its relation. L31 chains recalls across relations, the relation
   cleared and changed between steps while the object stays in its role. L32 holds the program in the
   network: loaded once, stepped through by a pointer on a clock without content, stopped on silence. L33
   puts the clock in the network: a ring of phases, each ended by its own depressing synapses. L34 binds
   facts by units recruited by use rather than a unit per pair wired in advance, at some cost in accuracy.
   L35 runs L32's programs on them: the control holds, but steps of 0.70 compound to chains of 0.28 to 0.70.
   L36 commits a recruited unit only while its pair is bound: chains of 0.82 to 0.99. L37 lets a fact met
   again consolidate (rate-selective learning, a detector of a pair known). L38 takes a first step toward a
   program chosen by the network: the relation linking two objects found by trying each in turn. L39 finds a
   path of two steps the same way, over the four programs of two relations, and L40 on recruited units
   (0.75 against 0.86). L41 orders the tries by what was learned: the facts also teach L26's wave, and the
   first try follows the pointers a goal sets (0.99 of the paths, 1.08 tries). L42 runs the wave on recruited
   units, each learning its comparator's links while its pair is bound (0.79 of the paths, 1.46 tries), and L43
   holds each guided step to its own agent (0.85, 1.20 tries). L44 empties the patient's role before each step
   and holds the goal and origin registers more strongly (0.94, 1.34 tries). L45 amplifies each step's unit in the
   programs: +0.019 against its lesion, +0.082 without the teacher, which then buys speed, not paths. Next: seeds for tuning apart from
   seeds for reporting, each projection drawn from its own seed, and the circuit run as it stands on tasks it was not tuned on (longer paths, more objects, another question form);
   then the question chosen as well as the relation, and the paths a recruited search still misses.

The rate model's steps, in their first order:

1. [x] **Lesion of the recorder's feedback (C9).** The only early claim never tested, on code that
   exists. Done when experiments 01, 03 and 04 have been run again with the feedback removed and the
   difference is measured. Experiment 11: with no input the stream without feedback never returns to
   a recent concept; under input the feedback only lengthens states.
2. [x] **A minimal sensory layer (§9.11).** Unblocks C11 to C16. Inputs become noisy vectors drawn
   from a few latent objects, in place of an input that names a concept. Done when allocation from
   those inputs is measured: units formed against the objects that exist. This is also the
   experiment "mesh initialisation from random stimuli" never had. It unblocks C11 to C14 and C16;
   C15 also needs motor modules. Experiment 12 (`proto.perception.senses`): units match the objects, never mixed,
   but about one group per sense, and noise splits them further.
3. [x] **The residual channel (C11, §5.2).** The module returns a match and a residual. Done when
   both lesions are run: without the residual an unexpected input doesn't displace a held state,
   without the match a familiar one isn't held. Experiment 13 (`proto.core.channels`): both lesions fail
   as predicted, and under noise a new view of a held object no longer interrupts it.
4. [x] **Plasticity driven by the residual (C16, §2), without attention yet.** In place of
   `plasticity_open` and of the hand-written switches between perceiving and thinking (known
   problems 1 and 11 in `limits.md`). Done when a first binding forms, concepts taking turns under
   sustained input no longer bind, and the recorder needn't be cleared after a thought. Experiment 14:
   all three hold in probes. Still to do: move the world agents to two channels and residual
   plasticity, which needs the world's settings tuned again.
5. [x] **A world where wandering fails (C10, §9.10).** Without it no progress in deliberation can
   be measured by survival. Prerequisites: a key before a door, then food. Done when a random walk
   survives clearly less than it does in the hub world. Experiment 15 (`key_world`): 0.22 of a life
   against 0.55, while knowing the way lives it all. The agent can't use a key yet: it needs a goal
   that serves another goal (known problem 6).
6. [x] **Specialising a unit on a persistent residual (C12, first half).** The first form of
   differentiation, and it needs no attention. Done when subcategories form and predict later input
   better than plain allocation does. Experiment 16 (`allocation="specialise"`): one group per kind
   forms at the usual threshold, with an error of 0.049 against 0.111 (and 0.062 for a threshold set
   for the kinds); it needed a rule that takes a residual seen in nearly every presentation for the
   group's own error. Still to do: with two senses, and a link from a subcategory to its parent.
7. [x] **Regions and attention (C14, §3), then partitioning (C12, second half).** Needs steps 2 to
   4. Attention as inhibitory weights over input regions, with a lesion of each of its three
   sources. Done when a part learned in one object is reused in another. Experiment 17
   (`proto.perception.attention`): each source brings its own task to chance when removed and changes nothing in
   the others; parts form under restricted views and a shared part is learned once, but plain
   allocation does as well as the residual. Still to do: a part linked to its whole, and frames.
8. [ ] **Role-filler binding (§9.7).** The ultimate aim, and the least certain step. Candidates:
   synchrony, the order of states, a compute slot, shifts of attention between the parts of an
   object. Done when "A acts on B" and "B acts on A" are two states the system can tell apart and
   unbind, for combinations never seen (the criterion was strengthened: a table with one unit per
   combination tells them apart without roles). Then operations and inference on bound structures.
   - [x] **Two designs against a control (experiment 18, `proto.roles`).** The roles as the order of
     states read by a scan from the left, and as areas of input. Both tell a fact from its reverse on
     combinations never seen (1.00, reversed 0.00, against 0.46 and 0.46 for the control), and the
     order design loses the roles without its scan origin. Order chains facts through a shared object
     (1.00) but can't be asked backward; areas answer backward (0.98) but never chain (0.00), since an
     object is other units in each area.
   - [ ] **Both at once (experiment 19, a hierarchy).** Concepts over an object's copies (an identity
     pathway) and a node per fact (a conjunction of copies), each lesioned. Done when the chain and the
     backward question both hold. Not met: nodes give backward 1.00 in every format, concepts give the
     first chain in the areas design (0.40 by place), but together the chain is 0.00 (by place a
     completed fact holds recall, by time recall moves on without forming states). Inhibition by area restores the chain by time (0.83) and loses backward (0.09).
   - [x] **Releasing a fact (experiment 20).** With recall settled into one state per object (coherence
     measured on the content, sharper competition among concepts), facts seen in turn chain and answer
     backward (1.00 and 1.00, reversed 0.00): the criterion of "both at once" is met by time. A recall
     area with directed links adds nothing; tiring nodes lose backward. By place the cue's fact still
     holds recall (chain 0.00).
   - [x] **A place scene through attention (experiment 21).** Seen through two fixations, each object
     entering the area of its region, facts seen in a scene chain and answer backward when scanned from
     the left (1.00 and 1.00, reversed 0.00): "both at once" holds in every format. Scanned from anywhere,
     successor links are learned both ways and the chain is lost (0.00); the recall area doesn't restore
     it.
   - [x] **Planning on a grid (experiment 22).** Transitions (place, move, place) lived in turn, each
     bound by one node over its three parts, and plans read from recall with the goal held as trust.
     Recall falls into hubs made by the shared moves (a place and a move recall where they lead 0.46 of
     the time, 0.27 without nodes) and plans reach the goal less often than random walks (0.17 against
     0.29), goal held or not. The recitation of experiments 18 to 21 doesn't carry over to use.
   - [x] **A position register (experiment 23).** A drive held on the place one is at and moved to each
     place reached: it holds the place at a fifth of full activity, makes the transition question worse
     (0.38 against 0.46) and doesn't help planning. A drive is not a register.
   - [x] **Goals that steer recall, with motifs.** The operations recall lacks (a node that needs all
     its parts, a register, a gated write, a selector) were built as motifs of the spiking core, each
     tested alone (L19 to L22), then composed into a planner on the grid of experiment 22 (L23): see the
     spiking track. Still open: learning what the motifs are wired with, and roles (steps 2 and 3 above),
     and a direction of the chain that comes from the roles rather than the order of fixations
     (experiment 21).

Two cheap tests the essay names can be done at any time, both on the rate model:

- [x] **Two streams (§9.2).** Cut the shared inhibition between two halves of the mesh. Done when it
      is measured whether two independent streams of states appear. Experiment 24: cut, each half holds its own
      stream with independent onsets; shared, one. The one workspace then records nothing (two concepts at once
      don't bind). Experiment 26: a workspace per half, broadcasting into it, records both streams; left, the halves
      with learned links between them.
- [x] **Inhibition on loops (§6.3).** Vary the strength of inhibition on the loops and measure the
      duration of states and the looseness of the associations that follow. Done when it is known
      whether the two move together. Experiment 25: they don't; inhibition shortens states without loosening the
      associations, while adaptation (the control) does both.

## The spiking core

The open items below, in the order agreed after L49 (each waits on the one before unless said otherwise):

0. The statistical check of the GPU against Brian2 on about 8 seeds, due since the CUDA graphs and for L49: every
   new number from the GPU waits on it.
1. **A suite run on every experiment.** Cheap, its tasks are L46's, and it guards the changes of architecture that
   follow (3 and 4), where a fix can break another unseen.
2. **L49 or L45 as the circuit to build on.** Chosen: L45's registers for now. L49's gap (0.88 against 0.95,
   mostly seeds 120 to 139) is left for later.
3. **One step repeated**, in place of the programs listed: L46 says the wiring of the programs is what stops the
   circuit. It can run on the clock as it stands first. Design agreed (`docs/design/one_step_repeated.md`), on L45's
   registers; done as L50: paths of three steps found at 0.63, of two at 0.80 (L45 0.94 with its programs). The gap
   is the fallback the programs gave: item 4's way back is now what the walk needs.
4. **Control by selection**, which the repeated step needs to stop or go back at a dead end. Design agreed:
   `docs/design/control_by_selection.md`. L51a (the loop alone on a bench) done: as sure as the clock (0.99 and 0.99) and
   faster (1.2 s against 2.0), the same on Brian2 (8 seeds); L51b (the loop on L50's step) done: as many paths as L50's clock on the three tasks (paired by seed, within their
   errors: −0.016, +0.002, +0.053), fewer loops, not faster (1.8 s), on the GPU. Still to do: marks of what failed (a
   back may walk the same way again), and L42's stop, which a hit read before the ask makes flicker.
5. **The three times of binding** cued by the network, on the selection loop of 4. Design agreed
   (`docs/design/binding_by_selection.md`). L52a (the storage alone) done: map 0.95 against L42's given times 0.99
   (paired −0.037 ± 0.011), fewer crossed links (0.01 against 0.08), 1.5 s a fact; the checks end the times but
   seldom fail, and the binds still end on their timers. L52b (the storage before L51b's walk, through the suite)
   done: linked 0.71, 0.67 and 0.50, against L51b −0.074 ± 0.031, −0.151 ± 0.036 and −0.189 ± 0.063, wrong twice as
   often, the map intact (0.98); with the times given, as L51b. Still to do: trace what the walk loses after storage
   by selection (extra pointers 0.15 to 0.26, against 0.03 to 0.09).
6. **Then:** the question chosen as well as the relation, and the paths a recruited search still misses (on 3 and 4).
7. **Distributed codes**, once the suite with paths of three steps (1, 3) shows where the localist code stops.
   Proposed form, after L50 and L51b: replicated modules, objects held as tokens in identical slots linked in a
   direction (`docs/design/replicated_modules.md`), first tested on a bench of four modules. L53 done: sequences with a
   repeated object played whole at 0.91 against 0.94 without (paired −0.037 ± 0.028), a chain of types with the same
   latches 0.00 at the repeat, both lesions near 0; the modules fill in a fixed order, so the links coincide with it.
   L54 done: facts held as tokens with links labelled by relation, L50's step on its clock found by content: one, two
   and three steps 1.00, 0.99, 0.97, as types with labels; without labels 0.45 to 0.51. L55 done: a path where an
   object comes back with the same relation (X r1 A r2 B r3 A r2 C), walked from the token reached: 0.99 and 0.97 at
   the two visits of A, types 0.50 and 0.03, a step by content 0.58 and 0.25. L53 to L55 checked against Brian2
   on 8 seeds: the gains the same within their errors. L56 done: the token step on L51a's loop, a walk
   to a goal from the token reached: two and four steps 0.97 and 0.93 along the path, a step by content 0.53. L57 done: modules freed by context and reused, a path written over a freed
   structure and past another, walked at 0.99 on four steps; without the freeing 0.00. Next, in this order:
   - **L58, the relation chosen on the loop.** Done: the question's relations in four slots consumed one at a
     time; a relation leading nowhere answered none at 0.82 (0.06 without the choice), but the step reached is
     fragile (two and four steps 0.82 and 0.54). Still to do: a sturdier count of the steps.
   - **L59, freeing decided by the network.** Done: a structure freed once its question is answered (its context
     relayed while `found`), the next written into its modules: 0.95, a kept one 0.99; without the freeing 0.42,
     never along its tokens. Not tested: freeing when no module is left.
   - **L60, pointers instead of wires.** Done: L55's path at 1.00 to 0.98 as the wires, 13k neurons against 21k
     (counted: 215k against 1.5M at 64 modules); without the address's veto 0.05 to 0.62. The links cost K² × R latches and gates (K modules, R relations: 112
     latches and about 220 gates for 8 modules and 2 relations, 34k neurons against 14k for types). Each module
     holds instead the code of the next module's identity (a register of log₂K or K units, written at the
     recruitment of the next module), and the step reads it and reaches the module whose identity matches by
     content: K × (K or log K) × R, as binding by indirection (Kriete et al. 2013). Tested on L55's path and L57's
     reuse against the wired links, with the cost counted.
   - **L61, distributed codes.** First step done: objects as patterns of 3 of 8 units inside the modules, 11
     objects, the path at 0.87 to 0.95, wrong 0.01; without the clean-up's veto, confusions of overlapping codes
     (wrong 0.54). L62 done: relations bound by
     permutation into one link store per module: a relation leading nowhere answered none at 1.00 (one key 0.14),
     the path at 0.74 to 0.88. Next: superposed links in one store (capacity), a Brian2 check of L56 to L62. Objects, identities and relations as patterns in a space of fixed size shared by
     the modules (the SPA's binding, Eliasmith et al. 2012, or Papadimitriou's assemblies), so that a module's size
     no longer depends on the number of objects and a link is a bound pattern, not a wire; the end point of this item.
   - **L63, superposed links.** Done: a token found again by content receives a second link of the other relation;
     both read at 0.90 and 0.93 with a soft veto at the decode (5 mV), 0.04 and 0.02 with L62's strict one. Not
     measured: the capacity in links per store. Checked against Brian2 on 8 seeds (the gain within one error).
   - **Then, closing the loop on the token walk:**
     - **L64, L62's step driven by L56's loop of selection** instead of L50's clock, the relation of each step from
       L58's slots. Done, written as text (`08_tokens/l64_bound_walk/`): as the clock on the same circuit at one and two steps
       (0.92, 0.80), none answered where a relation leads nowhere (1.00), but −0.13 and −0.18 at three and four
       steps, a step too few on some seeds. Still to do: a sturdier count of the steps (L58's problem, smaller here);
     - the question's context generated inside the network, so that L59's freeing needs nothing from outside: the
       context of the structure being written or walked held as a state, set when writing starts.
8. **The agent back in a world with senses**, on the token substrate. The objects and relations written into the
   modules come from perception (the objects seen, their spatial or causal relations, as the agent of L12 to L18 saw
   its places), and the walk on tokens plans several steps ahead. First: a small grid world whose shortest route
   comes back through one place, so that L55's case (the same object and relation leading elsewhere) arises in a real
   task; the agent writes the places it sees as it explores, and is asked to reach a goal by walking its tokens.
   Designed in `docs/design/agent_in_world.md` (approved): a bench of four relations, L65 (a tour written as
   tokens, a planner that searches the move), L66 (the closed loop, then exploration by curiosity).
   - **L65a, four relations.** Done (`08_tokens/l65a_four_relations/`): four keys found in 24 units (none in 12 to 22), L63's circuit
     reads one link at 0.98, two superposed at 0.85 and 0.82, and answers a wrong relation none (0.97, 1.00).
   - **L65, a tour written as tokens and a walk that searches its moves.** Done (`08_tokens/l65_tour_walk/`): goals before the
     look-alike 0.69, past it 0.25 with tokens against 0.06 with types, wrong 0.01; nothing without links back or the
     search. Weak on long walks; leaks inherited from L62's writing. Next, L66: a `world:` mode in the protocol language
     and an early stop of each question on `found` or dead, then the closed loop and curiosity.
   - **L66, the closed loop.** Step 1 done (`09_map/l66_closed_loop/1_wait/`): `wait until` in the protocol, run as the simulation goes;
     L65's questions ended when the walk ends give L65's answers 15 % faster (failed walks seldom give up). Step 2 done
     (`09_map/l66_closed_loop/2_world/`): the moves carried out in the world, the place reached shown and compared with the token
     reached (`lost`); on tokens the goal's place at 0.70 and 0.22 (types 0.53 and 0.00), half the failures before the look-alike signalled as
     lost. Step 3 done (`09_map/l66_closed_loop/3_explore/`): exploration by curiosity on a torus of 3 by 3 places (the first
     move not made from the token where the agent is), 12 moves cover 0.89 of the places against 0.77 for a random walk
     and 0.41 without the memory of the moves made.
   - **L67, a plan on a map the agent explored itself.** Done (`09_map/l67_explored_map/`), on a ring of eight
     places with a dead end. Step 1 (`1_wave/`): a wave from the goal's token sets a pointer on each token, and the
     walk asks only the move pointed. On a map written by a tour the plan is always complete; goals at two moves at
     most 0.96, further 0.84, all by a shortest path, against 0.62 and 0.64 for L65's search (on `lib/map_plan`,
     2026-12-06; 0.90 and 0.65 against 0.53 and 0.45 on the map before its rewrite). Most of the work was
     the map (identities of 5 units in 48, held writes, a stricter match of a place seen again). Step 2
     (`2_explored/`): the same on a map explored by curiosity behind walls: 0.88 and 0.80 since the walls are seen
     (2026-12-12; 0.49 and 0.46 before), the search alone 0.54 and 0.68; curiosity covers 0.97 of the places, a random
     walk 0.66. The wave is paced by the protocol.
     Not checked on Brian2.
9. **Back to compositional reasoning, on the map circuit** (agreed after L67, December 2026). A map of places joined
   by moves and a set of facts joined by relations are the same structure, a labelled graph: tokens are entities, bound
   links are relations, the walk is an inference step repeated, the wave is a backward search for the chain that links
   two entities. The world is not made harder (look-alike places, a larger grid, replanning: dropped); the senses and
   learning are left to a thesis. Instead the circuit is pointed at knowledge, in four properties, each scored on
   combinations seen while tuning and on combinations held out, with the lesion that removes binding (one key for every
   relation, types instead of tokens):
   systematic binding (any filler in any role, on fillers never met); relational inference over several steps; rules
   with variables, their conclusion stored as a new fact; structures as fillers (a fact in a fact). In order:
   - [x] **The map library.** L67's fixes of the map (identities of 5 units in 48, held writes, the veto on a place
     found again) are in `lib/map`. L65 and L66 run again on it, 40 report seeds: past the look-alike L65's tokens
     reach the goal at 0.68 against 0.25 as published (types 0.24 against 0.06), carried out in the world (L66.2)
     0.46 against 0.22, and curiosity (L66.3) covers 0.99 of the torus against 0.89. The links the map held half (a stored unit kept
     any rate, and a read counted it) are fixed in the library (2026-12-06, a stored unit whole or not written): L65's
     tokens 0.96 and 0.92 past the look-alike (types 0.37), L66.2 0.94 and 0.91, L66.3 still 0.99. The Brian2 checks owed (L66,
     L67) are put off to the project's summing up (`docs/tech_debt.md`).
   - [ ] **L68, knowledge placed on the map.** L67's grid, with things at places (`holds` from the place, `at` from the
     thing) and related to each other (`opens`, `opened by`), beside the four moves: more keys to find, and a link
     between two entities that both have a token already. Each (entity, relation) has one target at most, a token at
     most three links (no thing at the junction). Questions that combine links of both kinds: what a thing opens; what
     stands one move from a thing's place; going to the place of the thing that opens another (two relational links
     give the goal, the wave plans the moves). Controls: types, one key, no wave. Step 2: the circuit unchanged on
     things whose patterns were never used, and on more things than tuned (as L46 did); the answer is then read as a
     pattern, the clean-up having a unit per object. Designed in `docs/design/knowledge_on_map.md` (approved,
     2026-12-06): two keys that look alike give the control by types its meaning; eight keys need identities in 64
     units (found), a copy of 934k neurons against L67's 374k, accepted for now (a shared binding circuit would cut it; put off). Benches done (`experiments/bench/`,
     12 search seeds): with eight keys every link of the tour and of the facts reads at 1.00, none 0.94; a shared
     binding circuit (the permutation once on a bus) reads the same links at 1.00 for a fifth of the neurons.
     **Step 1 done** (`docs/experiments/lif/09_map/l68_lif_placed_knowledge.md`), on the shared binding
     (`lib/map_plan_shared`, 293k neurons; `use ... without` added to the language for it): through a key 0.89,
     three links 0.93, fetches 0.88 near and 0.75 far, against 0.44 with one token for the two keys. Next: trace the
     losses (the goal's token 0.90, far fetches). Step 2 as planned is replaced by L69.
   - [x] **L69, types and individuals** (done: `docs/experiments/lif/10_questions/l69_lif_types_individuals.md`; inherited 0.91, second level 0.90, new individual 0.90, about 1.1 s a level) (`docs/design/types_and_individuals.md`; in place of L68's step 2). A token
     per type, `is a` from each individual; a fact stored once on the type and read for an individual that lacks it,
     an individual's own link winning; the network itself goes up when its link leads nowhere (the first step the
     protocol no longer names); an individual shown once during the test inherits at once. Measured with it: the time
     to answer by levels climbed.
   - [x] **L70, a question held by the network** (`docs/experiments/lif/10_questions/l70_lif_held_question.md`): its
     relations in slots, followed in order with the climbs inside, the end its own. Two relations 0.93, three 0.85;
     about 800 ms a relation. Next on this line: the losses (one in eight), and the wave paced by the network (below).
   - [x] **L71, a question told in order** (`docs/experiments/lif/10_questions/l71_lif_told_order.md`): the place of each
     relation no longer given; a word is filed into the first slot not yet full. Two relations 0.93, the same two in
     the other order 0.85, three 0.90.
   - [x] **L72, a conclusion stored** (`docs/experiments/lif/10_questions/l72_lif_stored_conclusion.md`): the answer
     of a question linked to the token it started from under a name, then asked in one step (0.85 against 0.85 to
     0.88 for the question; 0.95 s whatever the chain's length). A token that held three links is unreadable with a
     fourth under lib/map's decoding (0.33), read under a count (0.85) that costs the climbs (0.78 against 0.88):
     to settle before the count goes into the library.
   - [x] **L73, a rule applied** (`docs/experiments/lif/10_questions/l73_lif_rule_applied.md`): a name defined once as two
     relations, asked alone for any individual; retrieved if a conclusion is stored, computed from the definition if
     not (first ask 0.85 and 0.88, second 0.88 and 0.93; 2.2 s then 1.0 s). Left: several names, a definition that
     uses a name, the key world's open problem (e15, the key before the door) as its task in space.
   - [ ] **L74, how two entities are related.** The wave on L68's graph, the relations of the guided walk kept in slots
     and read as the answer, none when unrelated.
   - [ ] **L75, the wave paced by the network**, in place of the protocol's pulses (L33's ring or L51's selection):
     the search runs with nothing timed from outside.
   - [ ] **L76, one-to-many relations.** A store holds one identity per key, so two targets under one relation
     superpose and the read is ambiguous; grids never raise it. Design first.
   - [ ] **L77, facts as tokens.** A fact as a token linked to its agent, its patient and its relation, so that a fact
     fills a role and the relation can be asked (§9.7). A week or more; perhaps a thesis's first chapter.
   Known risks: a bound link is right 0.74 to 0.88 of the time a step (L62) and a far goal 0.84 (L67 on the new map), so three links
   may land near 0.5 before a tuning pass; a wave takes about 15 s of simulated time on nine places.

**Next, agreed 2026-12-07: consolidate before any new mechanism.** In this order:

1. Trace the loss common to L70 to L73 (about one question in eight, no cause found). Done: the read of a store,
   through two gates that leak (`docs/experiments/lif/10_questions/l75_lif_integrated.md`); rewritten with vetoes in
   `lib/held_question`.
   Before it, done: **L74, the store of links in two** (a token's fourth link read 0.90 against 0.33, the climbs
   kept; `docs/experiments/lif/10_questions/l74_lif_split_store.md`).
2. Clean-up. The slots of a question, copied in L70 to L73, into a library (`lib/held_question`: L73's lines and
   L74's store; being checked on L73's questions). And the language's conjunction (done, `safe conjunctions`, the default since 2026-12-08 with `gate conjunctions` in the files written before,
   `docs/netlang.md`: `&` a conjunction by a veto, shut up to 400 Hz of its left operand; the 23 circuits written
   before give their fingerprints). As it was planned: today
   `a & b` and `a while b` are one operator, a gate by disinhibition whose left operand is relayed while the right
   one fires, and which leaks whenever its source is fast and held (a state, the tonic input, a latch); most
   defects of L70 to L73 were that leak, and the text does not show it. Planned: (a) `&` becomes a conjunction safe
   by construction, the compiler choosing the veto form (the source excites, the absence of the other term
   inhibits) when the source is a held state; (b) `while` stays the gate by disinhibition, for a brief signal
   relayed while a state holds; (c) a compile error, in place of today's warning, for a `while` whose source is a
   held state, unless the line carries a hold strong enough. Opt-in for a file, so that every circuit already
   written keeps its fingerprint (checked); two or three lines before and after shown first, for readability.
3. One integrated demonstration (done on eleven tokens, L75: 0.93 to 0.97 on every kind of question, 40 report
   seeds; twenty tokens ask for new identities and object codes). As planned: facts, a definition and mixed questions on a world of about twenty tokens;
   accuracy, time by relations and climbs, the speed-up of a second ask and the limit of load, measured together.
4. The check against Brian2 on that demonstration only (its cost measured on one seed first; a reduced version of
   the same demonstration if it is too long), going back to the components only if it differs.
5. The time predictions against human data (hierarchies, automatization, the load of an entity): a day of reading.
   A first reading is in `docs/design/predictions_human_data.md` (figures from secondary sources, to check).

Then, asked 2026-12-07: a puzzle solved from what was told (L76, done: 0.81 ± 0.05 on 40 report seeds, the
questions 0.96): a door to pass, its key to fetch first, the goal kept and taken up again; the rule told as a
definition, the subgoal taken when the world says the way is shut. Two deep (L77, done: 0.75 ± 0.10 on 20 report
seeds, six attempts): the key behind a second door, the rule applied to what bars the way, no list kept. What is
left to do kept (L78, done: 0.95 ± 0.05 on the same 20 seeds, five attempts): every barring token and the last one
met, a list of two. A replay
of the agent in its world (`python -m proto.lif.lang replay`). Next on this line: the two losses of the walks
traced in L77 moved into `lib/map` and `lib/tour_walk` and L76 run again with them; the check on Brian2, set aside on 2026-12-08 (a run of eight
seeds of L75 on the CPU went with the machine stopping).

Asked 2026-12-08: the links of a token held in synapses instead of latches (L80, done on the tuning seeds:
`lib/held_question_synaptic`, 174k neurons against 421k, L75's session 217 of 220 as on latches). Next on this
line: L79 was run again on synapses, seed by seed on the same worlds (L79.synaptic, on `lib/puzzle_synaptic`,
written anew for reading): level with the latches once two losses were traced (a link read too late after a wall; a step
lost in the base's walk, `done_copy` leaking): 0.85 to 0.90 solved against 0.75 to 0.95. Next: the guard on
`done_copy` moved into `lib/tour_walk`'s successors and L76 to L78 run again on `lib/puzzle_synaptic`, which
then takes `lib/puzzle`'s place; the questions with no fact taken as answered (0.90 to 0.97 said not known); L80's report seeds; its check on Brian2.

L81 (done 2026-12-09, report seeds; run again on 2026-12-11 with L84's fixes): a thing's kind deduced from its traits,
`is a` written by the network (`lib/kinds`); inherited facts 1.00, as told; in the puzzle the search is among the
things of the kind sought (3.98 ± 0.17 attempts against 5.83 ± 0.37, no coin fetched), every episode solved either way
(0.75 against 0.88 before the fixes). Owed: its fixes moved into the libraries (`docs/tech_debt.md`), Brian2.

Asked 2026-12-09, in this order after L81 (a thing's kind deduced from its traits, `lib/kinds`):

1. [x] **A perception stage: kinds seen (L82, done 2026-12-10).** On 40 report seeds a trait the image has is seen
   0.96 of the time and one it lacks rejected 0.97 (Brian2 and the GPU alike); a fact of a kind deduced from an image
   is right 0.89 ± 0.02 on clean images, 0.53 ± 0.05 on noisy ones (0.61 predicted); L84 adds a clean-up stage. Still
   open: N-MNIST by saccades, an eye whose features are learned online. As asked:
   the traits L81 is given as localist inputs come from a spiking eye that
   looks at an image: glyphs of 3 to 4 parts out of 8, trait = part present; a dense eye trained as rates on the
   simulator's f–I curve, then run as spikes; a clean-up gated by `examine` onto `trait`. Conditions `seen`, `told`
   (the oracle, L81), `blind` (the eye lesioned); the law to measure: kinds deduced against p³ of the per-trait
   rate. Needs dense weights from a file in `proto.lif.lang`. Later: N-MNIST by saccades (spike-time inputs), an eye
   whose features are learned online. Design: `docs/design/perception.md`.
2. [x] **Induction: a rule on kinds written from a few trials (L83, done 2026-12-10).** Run again on 2026-12-11 with
   L84's fixes, 40 report seeds: each episode solved 0.97 ± 0.02, the rule read after the second door 0.95 ± 0.03,
   never with the write lesioned; a door and a key shown afterwards are dealt with in three attempts on 0.95 ± 0.03
   (the coin fetched on 0.03 ± 0.02), against five attempts and the coin on 0.97 ± 0.02 with no rule; after one
   success instead of two, from the second door on. Open: a rule taken back (a counter-example completes one in L86,
   nothing is ever removed), the count as more than a latch, Brian2. As asked: In L79 the network finds by trying
   which key opens a door and writes that fact. Next: after two or three successes with different keys (each written
   as L79 writes it), it writes by itself the rule on the kinds, a KEY opens a DOOR (L69's fact on a type), and
   applies it at once to a key never seen, with no search. Lesion: nothing written on the kind (every new key searched
   again). Compared with human generalisation from few examples (the number of successes before the rule, and what one
   counter-example does).
3. [x] **The three in one session, and the base's losses traced (L84, 2026-12-10).** Kinds taught and things seen as
   images, kinds deduced, the rule induced and used; the losses of L81 to L83 traced to the runner (a wait that looked
   back), to wiring drawn link by link (`WIRING = "even"`), to three timings and to the eye's stray traits. On 40
   report seeds the three doors are opened 1.00, 0.95 and 0.95 of the time from pixels, the third in three attempts
   0.85 ± 0.06; L81, L82.2 and L83 were run again with the fixes. Owed: the fixes moved from the experiments into the
   libraries (`docs/tech_debt.md`); Brian2 (one tuning seed agrees, the check on about 8 seeds is owed).

Done from 2026-12-11 to 2026-12-13, each from a limit of the one before (`docs/synthesis.md`; twelve report seeds
each, on the GPU, none on Brian2):

- [x] **A rule with a condition (L85).** A door needs a KEY and a CARD: the two kinds in one link, both fetched before
  the door is tried; the third door in 4.25 ± 0.25 attempts against 6.33 ± 0.28 with no rule.
- [x] **A rule completed by a counter-example (L86).** Seven attempts at the door that contradicts it, four at the
  next; with no revision neither is opened (0.00 and 0.08 ± 0.08).
- [x] **A rule with an alternative (L87).** A KEY or a CARD: the second kind written apart, read when the first cannot
  be had; 4.17 ± 0.17 attempts against 6.00 ± 0.00.
- [x] **A rule with a prohibition (L88).** No CARD held: the kind of what was put down is kept; 3.00 ± 0.00 attempts
  with a card in hand against 6.42 ± 0.15.
- [x] **The three in one rule (L89).** 58 doors of 60 opened; its world had to shrink, the identity code being full at
  eighteen tokens.
- [x] **Things found by walking (L90)**, the map and the doors given: 48 doors of 48, the first at twice the price
  (6.75 ± 0.59 attempts against 3.33 ± 0.22 with the things shown).
- [x] **The map found by walking (L91)**, the doors with it, once L67.2's walls were seen: the whole world found on
  every seed and 46 doors of 48 opened, against 22 after a random walk.
- [x] **Exploring by need (L92)**: nothing explored beforehand, a return to the places left to finish; 47 doors of 48,
  in the same nine moves as when exploring first, paid later.

**Next, from 2026-12-13** (proofs of concept first, the machine spared: `docs/methodology.md`):

1. [x] **Learned rules chained (L93).** A gate opens to a KEY, and the KEY lies behind a hatch that
   opens to a CARD. Each rule is found by trying, then the two are used one after the other: what L77 and L78 did with
   facts shown.
2. [x] **A learned rule applied to a thing never seen (L94).** The rule learned on one key; a new thing
   with a key's traits, or of a kind of key, used at the first try.
3. [x] **A shut way foreseen (L95).** L93 met the hatch again in every episode. A
   door seen shutting the way keeps the place the agent was going to, and is expected there before any walk: the
   chain is unrolled from the goal, four walks for six.
4. [x] **A rule with a variable (L96).** A gate opens to the key of its own colour:
   beside the kind, the rule ties two roles by a value it does not name, and a colour never seen is dealt with at the
   first try.
5. [x] **The tie only where it holds (L97).** Written by a contrast (a key turned away
   that shares nothing with the gate, one that opens and does): in a world where any key opens no tie is written,
   where L96's is a superstition. Asked for on 2026-12-13.
6. [x] **A world that moves (L98).** A gate open under one sign of a cycle; the cycle learned by watching, and a
   model of it stepped by the plan's wave, so that the agent leaves when the gate will be open as it arrives.
   Asked for on 2026-12-13.
7. [x] **A world with its own pace (L99).** The sign moves on by the world's clock and
   is hidden once the agent sets out: a clock of beats learns how long a sign lasts and steps the model unseen.
   Asked for on 2026-12-14.
8. [x] **When to leave (L100).** L98's plan and L99's clock together: each generation of the plan's
   wave moves the clock on by the length of a move, learned from one, and the agent leaves when the gate will be
   open as it arrives. Asked for on 2026-12-14.
9. [x] **A rule told, with one found by trying (L101).** Three words write the link an opening writes,
   and the two rules are chained at the first episode that needs both. Asked for on 2026-12-14.

Then, agents that communicate (five steps, agreed on 2026-12-14). The medium is spikes on a channel the two networks
share; what a message means is in how each reads it.

1. [x] **An agent that states a rule (L102).** A finds a rule by trying and says it: L101's reading turned round, the
   link of a kind unrolled into words. B, which was told nothing else, uses it in its first episode. Measured: B's
   walks with and without the message. A fixed vocabulary, a population for each word, heard one after the other.
2. [x] **Cooperation with knowledge split in two (L103).** A sees the keys, B the doors: neither can succeed alone, and the
   pair succeeds only by exchanging what each knows. Same fixed vocabulary. Controls: the channel cut, and the
   messages shuffled.
3. [x] **A vocabulary that emerges (L104).** A narrower channel, a few neurons and patterns in time with no meaning given at
   first; success shared by the two is what fixes the signs. The riskiest step.
4. [x] **Sound (L105).** Each neuron of the channel drives a tone, and B hears it through a bank of filters that gives spikes,
   a simplified cochlea. Measured: success against the noise added to the sound.
5. [x] **Gesture, and a bridge to human words (L106).** A position or a movement shown as the message, read on the map; then
   the signs tied to real words, so that a person can speak to the agent.

After the five steps (asked for on 2026-12-15):

1. [x] **Signs in an order (L107).** Two signs one after the other for a scene of two objects, the order saying which
   acts and which is acted on; the order itself agreed by a shared success. It opens: a word for the relation, a
   sentence of another length, words and order agreed together, the place in the sentence counted by the listener.
2. [x] **The turns and the noise from the circuits**, not the protocol (L108): L104's game with the neurons' own noise
   picking a sign or a guess, and each agent making its sign, pointing and letting the round go by itself. It opens:
   the same for a sentence (L107), whose words' times are still the protocol's, and roles that turn.
3. [ ] **An ear of neurons** in place of L105's computed filters (L109).
4. [ ] **The agent that waits frozen**, for the cost of a run with two agents.

Proposed, not decided: a rule told that experience contradicts; a chain three rules deep. Open since L89,
with no place in the order: a failure that can mean several things, so that the network has to choose between a
condition, an alternative and a prohibition, and a kind taken out of a rule (`docs/limits.md`, item 27).

Put off: the Brian2 checks of L84 to L92, until there is more to show (decided 2026-12-13); the walls seen kept by the
token, against the one loss traced in L90 to L92; a library for what L85 to L92 copy from each other
(`docs/tech_debt.md`).

A later candidate, with no place yet: binding by permutation (one store, the relation as a key) against a port per
relation, compared on their signatures in time (a fan effect by relation, `docs/design/predictions_human_data.md`).

Postponed to the thesis itself: facts as tokens, one-to-many relations, the wave paced by the network (L74 to L77
above keep their numbers until then; in the folders the split store took L74's place and the integrated
demonstration takes L75's).

Apart, with no place in the order: what is left of the GPU simulator, only when running times call for it and
grouped with a check against Brian2 already due (each change calls for one); the two cheap tests of the rate model
(§9.2, §6.3), done (e24 to e26); deliberation inside the network, at its lower priority; and Later.

- [ ] **Deliberation inside the network (C8, §9.1)**, in place of `LIFAgent.decide`, one rule at a
  time with the hand-written loop as the reference. The network is described as data
  (`proto.lif.circuit`). Initiation has moved to a gate fed by need populations (L16: with a group
  per need it matches the hand rule within noise). Needs weight the goal units (L17: of two calibrations,
  one serves the right need and accepts too few plans, the other accepts enough and serves a weaker need
  too often), after competing through relay groups (L18: the strongest need is served as by hand).
  Then, in order: accepting, rejecting, blaming, retrying, acting, switching modes.
  - [x] **Competition between needs (L18).** The hand rule is relative: a plan passes if its need
    is at least 0.8 times the strongest. A goal's voice in L17 depends on its own need only, so no
    weights can reproduce it. Inhibition between the need groups (or between goal groups) would let
    the strongest need silence the others. Done when, with the reading of L17's first calibration
    (which a lesion leaves silent), accepted plans serve the strongest need as often as by hand (0.96
    to 1.00) and as many plans are accepted (0.73 and 0.88), with the inhibition lesioned as control.
    Relays in a winner-take-all, with depressing synapses onto the goals: the strongest need is served
    1.00 and 0.94 of the time (0.90 and 0.86 lesioned), and 0.79 and 0.72 of deliberations accept,
    against 0.91 and 0.84 by hand on the same agents. The gap in acceptance is left to the next rule.

- [x] **A library of motifs (L19).** Small circuits, each doing one operation, tested alone with
  their lesions and composed with `+` (`proto.lif.motifs`): an AND (selective at 25 to 50 Hz, with fast or
  slow synapses) and a latch (slow recurrence and its own inhibition: it holds after its set and stops at
  its reset).
- [x] **A selector and a gated register (L20).** The selector lets the strongest input through and
  follows a change, but doesn't break ties; more self-excitation breaks ties and keeps the first choice.
  The register is written only through its gate (gated ANDs), holds the last item and erases the one
  before.
- [x] **A composition: a position register (L21).** The place held and a move select a transition (an
  AND), whose target is written into a next register, then copied into the current one (master-slave, with
  phases given as a clock). Without Python between steps, a step is right 0.93 of the time (0.44 with one
  register); errors come from nodes firing on one input, and the composition is fragile.
- [x] **An AND that doesn't leak (L22).** A gate by disinhibition (the place excites the node, a hold of
  its own inhibits it, the move inhibits the hold) doesn't fire on one input, however strong; depressing
  synapses bound a held input but leak at its onset. In the register, steps are right 0.94 with gates
  against 0.88 with threshold ANDs.
- [x] **Choosing the move, with a value field given (L23 A).** A preview node per transition (a gate
  released by the place held) passes the value of where each move leads; a selector picks the best move,
  or stays at the goal; the position register takes it. Every walk reaches the goal, in 1.00 times the
  fewest steps, and stays there 0.84 of the time.
- [x] **The value field built in the network (L23 B).** The goal excites its place, and the activity
  spreads backward along the transitions over a tonic drive, falling with the distance. Given only the goal,
  every walk reaches it by about the shortest path and stays there (0.25 without the spread).
- [x] **Walls and a larger grid (L24).** A wave of latches from the goal, and pointers set where it came
  from, guide the chooser around walls on a grid of 5 by 5 (every walk reaches the goal, in 1.01 times the
  fewest steps); L23's spread field fades there (0.10).
- [x] **The register's transitions learned (L25).** A node per pair (place, move) learns where the move
  leads by a triplet rule while exploring; 0.96 of steps go right (0.99 wired by hand).
- [x] **The planner's transitions learned (L26).** The wave's links learned in the same exploration; 0.70
  of walks reach the goal (1.00 wired), the others stopped by pairs never met.
- [x] **One fact as roles (L27).** A register per role, written through gates the role's cue opens, read
  through gates a question opens: "A acts on B" and "B acts on A" told apart (0.98 of pairs, every
  answer right in either order); without the role gates the answer is the object presented last.
- [x] **Several facts, recalled by a filler (L28).** L27's registers as the working memory, two
  associations learned in one presentation: six facts recalled both ways, a fact and its reverse apart.
- [x] **Chaining recalls (L29).** An answer kept in a result register, copied into a role and asked about
  again, on a clock given from outside: every chain of two or three steps right.
- [x] **Several relations (L30).** A unit per pair (relation, object), a gate the relation opens, which the
  associations learn from: twelve facts of two relations recalled by relation; adding the relation to the
  object instead fails (0.15).
- [x] **Chains across relations (L31).** The relation cleared and changed between steps, the object kept
  in its role: every chain right, a relation never stored gives nothing; with the relation kept, each step
  after a change is answered under the relation before.
- [x] **The program inside the network (L32).** The query loaded once into slots, a pointer stepping
  through them, the slot pointed at driving the commands, a halt on silence: chains right at 0.97 to 1.00,
  dead ends stopped without an answer made up.
- [x] **The clock inside the network (L33).** A ring of phases, each holding until its depressing synapses
  run down, the pulses read from them: every clock ran in order (a phase within 9 ms), chains right at 0.87
  to 0.98 against 0.97 to 1.00 on the outside clock.
- [x] **Units recruited by use (L34).** A pool, a residual that recruits the first free unit, two latches,
  storing in two phases: 0.94 units per pair against 1.56 wired, facts recalled at 0.81 to 0.86 against
  1.00. Units drawn at random were ruled out first by a count model.
- [x] **Recruited units in the chains (L35).** L32's programs on L34's pools: the halt as before, but first
  steps 0.70 and later ones 0.43 against 1.00 and 0.99 with the conjunctions; the chains keep the
  conjunctions until recruitment is sharper.
- [x] **Commitment while bound (L36).** An audit found half of L35's facts recruiting no unit or two; a cue
  `bind` gating the commitment gives one unit per fact, and chains of 0.82 to 0.99 against L35's 0.28 to
  0.70 (the conjunctions: 0.97 to 0.99).
- [x] **Facts met more than once (L37).** Rate-selective learning and a detector of a pair known: stored
  twice, chains of 0.82 to 0.97 and 1.10 units per pair; learning in one go collapses (0.01 to 0.33).
- [x] **The relation found by trying (L38).** A pointer over the relations, a goal, a hit that stops the
  search: 0.95 of linked pairs, never a wrong relation, none for unlinked pairs.
- [x] **A path of two steps found by trying (L39).** Four programs of two relations tried in turn, the answer
  carried from one step to the next: 0.86 of the paths found, never a wrong program, none for unreachable
  pairs.
- [x] **The search on recruited units (L40).** L39's search on L36's pools: 0.75 of the paths against 0.86
  on the conjunctions, never a wrong program.
- [x] **The search ordered by a wave over the facts (L41).** Storing a fact also teaches L26's wave; a goal
  sets pointers along the relations one step closer, and the first try follows them: 0.99 of the paths in 1.08
  tries (0.96 by the guided try), against 3.29 tries in L39's order, never a wrong program.
- [x] **The wave taught by recruited units (L42).** While a pair is bound, its unit learns in three times its
  comparator's links: 0.79 of the paths in 1.46 tries (0.63 by the guided try), against 0.70 in 3.24 tries
  without the teacher; wrong 0.07, nearly all on the guided try.
- [x] **The guided step held to its own agent (L43).** The first step's relation emptied before B is copied:
  0.85 of the paths in 1.20 tries (0.79 by the guided try), wrong 0.03; the programs that change their relation
  found by the guided try 112 times in 149, against L42's 64.
- [x] **The patient and the registers held through the search (L44).** The patient's role emptied before each
  step, the goal and origin registers held at a self-excitation of 0.7: 0.94 of the paths in 1.34 tries (0.82 by
  the guided try), +0.089 over L43 paired; 11 linked questions of 292 end on nothing, against 32.
- [x] **Each step's unit amplified in the programs (L45).** Each recruited unit relayed back onto itself while its
  question is on, shut in the guided try: 0.94 of the paths against its lesion's 0.92 (+0.019 ± 0.009 paired, 40
  seeds); the questions that end on nothing fall from 30 to 17 of 574, the unlinked answered rise from 2 to 5 of 122.
  Without the teacher the loop gives +0.082 ± 0.022 (0.95 in 3.33 tries): the guided try then adds speed, not paths,
  and its wrong programs are what is left.
- [x] **The method: seeds for tuning apart from seeds for reporting.** Settings were found on the probe's seeds
  and the first 20, and reported on the same seeds. From L46, settings are tuned on `TUNING_SEEDS` (0 to 19) and
  results reported on `REPORT_SEEDS` (100 to 139), never used for tuning (`proto.lif.config`).
- [x] **The method: each projection's synapses drawn from its own seed.** Adding a population changed the synapses
  drawn elsewhere: idle gates alone changed 65 linked questions of 292 (L45). Each projection now draws from a
  generator keyed by the seed and its name (`motifs.draw`), and on the GPU each neuron's noise by its population:
  L45's "not amplified" gives L44's runs to the bit, and an experiment can again be paired with the one before it
  (`docs/tools.md`). L1 to L45 were run the old way.
- [x] **A test of generalization, with no setting changed (L46).** L45's circuit as it stands, on the 40 report
  seeds: on L42's task 0.95 of the paths in 1.39 tries (L45: 0.94); with nine objects 0.93, the linked questions
  ending on nothing doubled per question, most from the roles' holds and clears at fixed times (the guided try's B
  left as the agent, B not copied), which argues for control by selection (below); with three relations and nine programs 0.95 in 1.34 tries. Without the
  teacher 0.97, 0.93 and 0.97: the teacher buys speed, not paths, in every task. Paths of three steps and another
  question form could not be run: both are wired. So the motifs hold as a mechanism over the sizes tried, and what
  stops them is the wiring of the programs, which makes "one step repeated" (below) the next change of
  architecture. On 8 report seeds of Brian2, L45's gain is the GPU's (+0.037 ± 0.023 against +0.033 ± 0.017).
- [x] **The settings' margins (L47).** Eight weights set by hand from L39 on, each scaled alone in L45's circuit on
  20 report seeds. Six hold over ±20 % (paths found within 0.03 of 0.96). The registers' self-excitation holds
  only from −5 % to +10 % (0.14 of the paths lost at ×0.9, nearly all at ×0.8; at ×1.2 the wave sets extra
  pointers), and the clock gates from −10 % (0.30 lost at ×0.8). The registers are the fragile setting: the
  working memory held by the synapses (below) is the change it calls for. Joint margins and Brian2's are not
  measured.
- [x] **The GPU simulator: profiled (after L49).** The size of a batch decides: per copy and step on L45's
  circuit, 3.8 µs with 10 or 15 copies against 10.7 with 40 (`docs/tools.md`, the batch's size). Above about 15
  copies the neurons' state outgrows the L2 cache and the neurons' kernel runs at the device memory's speed; below
  10, the three launches from Python (about 7 µs each) bound the step. End to end, batches of 10 run L49 2.1 times
  faster than batches of 40, with the same table to the bit.
- [x] **The GPU simulator: CUDA graphs.** Each stretch of 500 steps replayed from a graph (the step's number
  kept on the device): the same measures to the bit on every condition of L26, L33, L37, L45, L48 and L49 (one
  seed), 1.1 to 3.5 times faster, most for small batches (L45's four conditions 289 → 164 s).
- [ ] **The GPU simulator: what is left.** A lighter neuron state (the noise's keys per copy
  and population rather than per neuron) would push the cache's limit further; and building the next batch while
  one runs would save its 8 s. Later, a batch whose copies skip the silent tries once a question is found would
  save more, but the schedule would then depend on each copy's state.
- [ ] **A suite run on every experiment, toward composition.** A small fixed set of tasks (chains, search, unlinked
  questions, and systematicity: a circuit that answers for o1 on o2 answers for o2 on o1, and for pairs never met
  together), run on each new circuit with its lesions, so that a fix that breaks another is seen at once. The tasks
  of the test of generalization are its start. Built (`proto.lif.suite`, `docs/tools.md`): L46's tasks, and a mirror
  of "as tuned" with every fact reversed, paired question by question with it; each run saved, and compared with
  another paired by seed. Not run yet: it waits on the check of the GPU against Brian2 (0), then runs on L45 and L49.
  Chains join it with "one step repeated".
- [ ] **A debt from outside paid: the three times of binding.** The clock, `explore` and the three times of binding
  are still given from outside. The three times come first, being the nearest to how a fact is learned: the unit's
  fresh latch, or the pair's own arrival, should cue them.
- [ ] **The architecture: one step repeated, in place of the programs listed.** The search tries a list of programs
  wired in advance, four for two relations over two steps; it grows as R^k (eight for three steps). With L45's
  loop a guided step is sure (0.95 of the paths without the teacher), so one step circuit is applied again and
  again: take the relation whose unit is pointed at, read B, copy it as the agent, until the goal, with a way back
  at a dead end. L35's chains already reuse the step. The length is then no longer set by the wiring. The test of
  generalization on paths of three steps says how soon it is needed. Built as L50 (`docs/design/one_step_repeated.md`):
  the guided try's step repeated up to four times, no programs: three steps 0.63 ± 0.05, two 0.80 ± 0.03; no way
  back yet (item 4).
- [x] **The architecture: working memory held by the synapses, alone (L48).** A register of four items whose
  self-excitation facilitates (`motifs.pulsed_register`, after Mongillo, Barak and Tsodyks 2008), silent between
  pulses every 400 ms that ignite the item written last. On 40 report seeds of Brian2 it holds A on 0.95 of the
  seeds and B, written over it, on 0.82, at 0 Hz between pulses (45 Hz for self-excitation); without facilitation,
  nothing. It holds from ×0.75 to ×1.25 of its self-excitation and fails gradually beyond, where self-excitation
  falls from 0.93 at ×0.9 to 0.10 at ×0.8; but it is less sure at its best (self-excitation holds 1.00), and
  writing over an item takes 1.4 s, the facilitation's decay, or it holds both. Found on the tuning seeds: the use
  at rest must be low (0.03; at Mongillo's 0.2 the pulses facilitate every item).
- [x] **The pulsed register in L45's circuit (L49).** L45's origin and goal are L48's registers, written
  through their gates by a cue held for 1.4 s, refreshed by pulses every 400 ms (none during a write, nor in the
  250 ms before a read), read by the ticks that use them (`t_restore` for the origin, `t_ask2` for the goal), their
  resources recovering in 60 ms (200 gave one burst per read, too short to restore the agent). On 40 report seeds
  the search finds 0.88 of the paths against 0.05 without facilitation and L45's 0.95. On 20 seeds the
  self-excitation holds at ×0.75 (0.93 against 0.94; L45's registers 0.04 at ×0.8), but loses 0.18 at ×1.25, the
  old item kept; pulses and reads hold over ±10 %. Left: the gap to L45, mostly on seeds 120 to 139, and writes
  seven times slower.
- [ ] **The architecture: control by selection.** Control now rests on inhibitions the clock fires at fixed times
  (`clear_agent`, `clear_patient`, the gates shut), and each failure traced adds one. A loop of selection by
  disinhibition, after the basal ganglia, would open one gate at a time from one mechanism, and a program would be
  a sequence of selections; later learned by reward-modulated STDP (below, Later).
- [ ] **The question beneath: distributed codes.** Objects and relations are localist, a population each. For
  systematicity over objects never met, an object would be a pattern over a shared pool, and binding would act on
  patterns (the Semantic Pointer Architecture, Eliasmith, is the reference to compare with). It joins the senses:
  the rate model's sensory layer already gives objects as latent vectors (§2, §9.11, experiment 12), and a
  distributed code would let the spiking core take its objects from it rather than by name. A large change, to
  open once the test of generalization shows where the localist code stops.
- [ ] **Then:** the question chosen as well as the relation; the paths a search on recruited units still misses
  (0.94 against 0.99 on the conjunctions: the guided try's wrong programs, one relation twice; the clock stopping
  before the programs, not traced); exploring for the pairs not met is open.

Moving the agent's hand-written rules into the network (deliberation, above) goes on with a lower priority
than the motifs; it is not a new mechanism. Until an agent can use the key world of step 5, a rule moved into the network is judged on decisions (plans accepted, the need
served, the resource reached), not on survival, since in the hub world a walk outlives a decision
(L12 to L14, L16). Survival is still reported. Two known debts stay open: potentials are unbounded
and bounding them needs a new tuning (L15), and staggered binding fails (L07).

## Later

After step 7:

- [ ] A curiosity goal that follows the fall of the prediction error, with a source of noise as
      control (C13, §4). Needs a trace of each unit's error over time.
- [ ] Motor modules behind a gate opened by the verdict, in place of the agent walking a plan
      (C15, §4).

After step 8, or with no date:

- [ ] Compute slots and the meta-order (§3).
- [ ] Sleep mode: offline streams, and whether they consolidate (§6.2).
- [ ] A moved resource and danger over a life (experiment 10), which need directed search.
- [ ] A second agent and a social module (§7.2).
- [ ] Bidirectional, then N-directional loss (§7.4; will probably need PyTorch for gradients).
- [ ] Explainability panel with outcome distributions (§8). `CognitiveSystem.history` records the raw
      data and `proto.viewers.agent` replays an agent's life, for a person to read, not for the system
      itself.
- [ ] On the spiking core: a neuromodulator for the plasticity gate, and reward-modulated STDP in
      place of the vote and blame. To be reconsidered once step 4 has a result on the rate model.

## Done

- [x] Minimal workspace: broadcast plus inhibition (experiment 01).
- [x] Binding and recall under a plasticity gate (experiment 02).
- [x] Succession of states that follows learned links, in single chains (experiment 04).
- [x] Branching between learned successors, steerable by inhibitory weights; choice is deterministic
      (experiment 05).
- [x] Goal units with plan-evaluation voting, driven by a hand-written loop; in a world, priorities
      come from the agent's needs (experiments 06 and 07).
- [x] A world of places, with needs and a first agent that acts on accepted plans (experiments 08
      and 09).
- [x] Changing worlds, in part (experiment 10): a cut path and danger in one decision work; a moved
      resource doesn't, and danger over a life only partly.
- [x] The rate model's experiments on the spiking core: 01 to 07 (L01 to L10; staggered binding
      fails, the vote is still a hand-written loop), 08's map and decisions (L11, 0.66 reaching
      against 0.85 to 0.90), its life with needs (L12, wandering lives longer), 09 (L13, evaluation
      matters and blame doesn't), 10 (L14, 0.49 reaching against 0.95, deliberating doesn't outlive
      wandering). STDP learns successor links (L02). Inhibitory weights per assembly steer a branch
      and carry the vote (L09, L10).
- [x] The unit-allocation rule has a placeholder (a novelty threshold); the proposed rule is the
      mismatch signal of steps 2, 6 and 7.
