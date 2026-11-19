# Proto

Computational experiments for the essay *An Architecture for a Cognitive System Built Around a
Workspace of Coherent States* ([docs/essay_v0.0.3.md](docs/essay_v0.0.3.md)).

The essay says to build the workspace first and grow the rest around it (§5.1).
This code does that: a minimal automaton of mesh, inhibition, workspace and recorder. A second
version, a spiking core in Brian2, replaces its hand-written rules with local mechanisms one at a
time. Every result here is a functional marker, not evidence of experience (§9.3, §9.4).

## Setup

The commands assume Windows. The `.venv` already exists on this machine; to recreate it:

```bash
python -m venv .venv
```

```bash
.venv\Scripts\python -m pip install -e ".[dev]"
```

Run the tests and an experiment:

```bash
.venv\Scripts\python -m pytest
```

```bash
.venv\Scripts\python experiments\rate\e01_workspace.py
```

The spiking core is faster with Microsoft C++ Build Tools installed, from PowerShell or cmd
([docs/tools.md](docs/tools.md)).

## Documentation

| File | What it holds |
|---|---|
| [docs/experiments/](docs/experiments/) | One file per experiment, setup, controls, results and its own limits: `rate/` for the rate model (e01 to e23), `lif/` for the spiking core (L01 on) |
| [docs/experiments/lif/lif_core.md](docs/experiments/lif/lif_core.md) | How the spiking core is built |
| [docs/limits.md](docs/limits.md) | How much these results show, and known problems |
| [docs/modelling-choices.md](docs/modelling-choices.md) | Choices the essay leaves open, made to get the code running |
| [docs/roadmap.md](docs/roadmap.md) | What is done and what comes next |
| [docs/tools.md](docs/tools.md) | Running times, the speed-ups, and the viewers that replay an agent's life or show role binding |

## Status

All runs use 20 seeds per condition. Each line gives the main result; the file gives the controls
and the conditions under which it holds.

| Experiment | Main result |
|---|---|
| [e01 Workspace](docs/experiments/rate/e01_workspace.md) | Ignition has a threshold, one of two equal stimuli wins, and states succeed each other; each needs broadcast, inhibition or adaptation |
| [e02 Binding](docs/experiments/rate/e02_binding.md) | Links form only while a state is ignited, yet a first binding of two concepts still forms, within a window of input strengths |
| [e03 Spontaneous states](docs/experiments/rate/e03_spontaneous.md) | With no input, a stream of states appears at the right arousal and noise; it wasn't designed |
| [e04 Chains](docs/experiments/rate/e04_chains.md) | After 5 trials a cue on A gives exactly A B C D E, through learned successor links |
| [e05 Branching](docs/experiments/rate/e05_branching.md) | A branch point continues once its learned drive isn't split; inhibitory weights steer the branch, and choice is deterministic |
| [e06 Goals](docs/experiments/rate/e06_goals.md) | Goal units, given by hand, voice how well the held content matches them, but say nothing before a plan has reached them |
| [e07 Vote](docs/experiments/rate/e07_vote.md) | A vote among goals can overrule a habit, by moving trust through inhibitory weights; the loop is written by hand |
| [e08 Small world](docs/experiments/rate/e08_world.md) | An agent maps a world by wandering and walks the plans its needs accept; deliberating pays in a slow world, not in a fast one |
| [e09 Evaluation](docs/experiments/rate/e09_evaluation.md) | Blaming only what follows the last open branch works best: 0.93 reach the resource, and in the slow world agents live 0.82 against 0.64 for wandering |
| [e10 Changing world](docs/experiments/rate/e10_complex_world.md) | A cut path and danger in one decision are handled; a moved resource and danger over a life are not |
| [e11 Recorder feedback](docs/experiments/rate/e11_recorder_feedback.md) | C9 holds: with no input, a stream without the recorder's feedback never returns to a recent concept (0.00 against 0.72 ± 0.05) and cycles through all six; under input the feedback only lengthens states, and leaves ignition and chains unchanged |
| [e12 Senses](docs/experiments/rate/e12_senses.md) | From noisy observations of latent objects through two senses, the units formed are the objects, never mixed (every new observation matched to its object), but split about one group per sense (2.60 ± 0.12 per object at noise 0.5), more so with drift at every step; at noise 1 allocation fills the mesh |
| [e13 Match and residual](docs/experiments/rate/e13_residual.md) | Split into match and residual, an input holds a familiar state and displaces it when unexpected, and a lesion of either fails as C11 predicts; under noise a new view of the same object no longer interrupts the state (0.05 ± 0.05 against 0.75 ± 0.10 with one channel) |
| [e14 Residual plasticity](docs/experiments/rate/e14_residual_plasticity.md) | Links changing by the input's surprise, with no gate: a first binding forms, staggered too (recall 0.99 against 0.01), concepts taking turns no longer bind (0.00 against 1.00), and a thought isn't learned without clearing the recorder; shown in probes, not yet in an agent |
| [e15 Key world](docs/experiments/rate/e15_key_world.md) | With food and water behind doors and a key, a random walk lives 0.22 ± 0.01 of its life against 0.55 ± 0.03 in the hub world, while an agent that knows the way lives it all; the deliberating agent can't use a key yet |
| [e16 Specialisation](docs/experiments/rate/e16_specialisation.md) | A residual that persists over 5 presentations becomes a subcategory: one group per kind forms at the usual threshold, and new observations are predicted better (error 0.049 ± 0.000) than by plain allocation (0.111 ± 0.002) or by a threshold set for the kinds (0.062 ± 0.000); without persistence the mesh fills |
| [e17 Attention](docs/experiments/rate/e17_attention.md) | Attention as inhibitory weights over regions: removing the residual, habit or the vote each brings its own task to chance (0.77, 0.76, 0.92 to 0.33, 0.50, 0.34) and leaves the others unchanged; restricted views make parts and a shared part is learned once (1.00 ± 0.00 units, 1.44 ± 0.06 without reuse), but plain allocation does as well as the residual |
| [e18 Roles](docs/experiments/rate/e18_roles.md) | "A acts on B" against "B acts on A", on combinations never seen: with the roles as the order of states (a scan from the left) or as areas of input, the target comes from its source (1.00 ± 0.00) and never the reverse, where the control is at 0.46 ± 0.03 both ways; order chains through a shared object but can't be asked backward, areas answer backward (0.98 ± 0.01) but never chain |
| [e19 Hierarchy](docs/experiments/rate/e19_hierarchy.md) | Concepts over an object's copies and a node per fact: nodes make every fact answerable backward whatever its format (1.00 ± 0.00 by time, against 0.00), concepts make facts chain in the areas design (0.40 ± 0.04 by place, against 0.00), but together the chain falls to 0.00 (by place a completed fact holds recall, by time recall moves on without forming states); three objects at once are not perceived (0.01 to 0.10), so the crossed world measures nothing yet |
| [e20 Release](docs/experiments/rate/e20_release.md) | Releasing a bound fact: with recall settled into one state per object (coherence on the content, sharper competition among concepts), facts seen in turn chain and answer backward in one system (chain 1.00 ± 0.00, backward 1.00 ± 0.00, reversed 0.00 ± 0.00); a recall area and its direction add nothing, tiring nodes lose backward, and facts seen at once still hold recall (chain 0.00 ± 0.00) |
| [e21 Scan](docs/experiments/rate/e21_scan.md) | A place scene seen through two fixations instead of at once, each object entering the area of its region: scanned from the left, facts seen in a scene chain and answer backward (chain 1.00 ± 0.00, against 0.00 at once; backward 1.00 ± 0.00, reversed 0.00 ± 0.00), so every fact of the mixed world chains; scanned from anywhere, successor links are learned both ways and the chain is lost (0.00 ± 0.00), and the recall area doesn't restore it |
| [e22 Planning](docs/experiments/rate/e22_planning.md) | Planning moves toward a goal on a grid of six places, from 14 transitions (place, move, place) learned apart: each gets one node over its three parts, but recall falls into hubs made by the shared moves (the same final state ends 0.54 ± 0.08 of the questions), a place and a move recall where they lead 0.46 ± 0.03 of the time (0.27 ± 0.01 without nodes), and plans reach the goal less often than random walks (0.17 ± 0.02 against 0.29 ± 0.03), with the goal held as trust or not |
| [e23 Position](docs/experiments/rate/e23_position.md) | A position register (a drive held on the place one is at, moved to each place reached) while planning on experiment 22's grid: the place it drives stays at a fifth of full activity (0.18 ± 0.01 to 0.33 ± 0.03), the transition question gets worse (0.38 ± 0.03 against 0.46 ± 0.03) and plans still reach the goal less often than random walks; a drive is not a register |
| [L01 Spiking workspace](docs/experiments/lif/l01_lif_workspace.md) | LIF assemblies show selection and succession, with variable durations |
| [L02 STDP chains](docs/experiments/lif/l02_lif_chains.md) | STDP learns chains (exact in 0.85 of runs after 10 trials), but holding a state and passing it on conflict |
| [L03 End cells](docs/experiments/lif/l03_lif_end_cells.md) | End cells resolve that conflict: exact chains from the first trial, if steps are 200 ms apart |
| [L04 Interruption](docs/experiments/lif/l04_lif_interruption.md) | An onset transient lets a new input displace a held state; pauses of 50 ms suffice, but the transients are huge |
| [L05 Saturation](docs/experiments/lif/l05_lif_saturation.md) | Saturating recurrence holds states at about 30 Hz with transients three times smaller; chains need pauses of 50 to 100 ms, and selection is lost (found in L06) |
| [L06 Competition](docs/experiments/lif/l06_lif_competition.md) | A smaller saturating share restores selection (both active 15% of the time, as in L01); chains are learned with pauses of 25 to 200 ms, at about 43 Hz |
| [L07 Binding](docs/experiments/lif/l07_lif_binding.md) | Associations learned by the triplet rule bind a pair trained together (a cue on one brings the other in 0.90) alongside an intact chain; a staggered pair doesn't bind, and bound states fire near 230 Hz |
| [L08 Spontaneous states](docs/experiments/lif/l08_lif_spontaneous.md) | With arousal and noise and no input, a stream of states reaches 5 to 6 of 6 assemblies, in an order close to a cycle |
| [L09 Branching](docs/experiments/lif/l09_lif_branching.md) | With an STDP six times slower, training frequency makes a habit and the choice a distribution (3:1 gives 90% of cues, 11 of 20 agents take both paths); steering works at 1:1, not against a 9:1 habit |
| [L10 Goals and vote](docs/experiments/lif/l10_lif_goals_vote.md) | Goal units read their assembly and change nothing; a vote, still a hand-written loop, overrules a 3:1 habit on the second attempt, and a 9:1 habit blocks it |
| [L11 Small world](docs/experiments/lif/l11_lif_world.md) | A spiking agent learns the hub world's map and reaches the resource its need asks for in 0.66 of decisions (0.42 with goals ignored, experiment 08: 0.85 to 0.90), with several reading rules written by hand |
| [L12 Life with needs](docs/experiments/lif/l12_lif_life.md) | Over a life with needs that kill, listening to goals beats the first plan (0.76 against 0.63 of the life at 30 s), but wandering beats both (0.87): in this small world a walk finds a resource faster than a decision does (experiment 08: deliberating 0.96, wandering 0.56) |
| [L13 Evaluation](docs/experiments/lif/l13_lif_evaluation.md) | Judging a plan at its peak reaches the resource in about 0.70 of decisions, judging only its last state in 0.23 to 0.35; the form of blame hardly matters, the reverse of e09, and wandering still lives longest |
| [L14 Changing world](docs/experiments/lif/l14_lif_changing_world.md) | In a larger world a decision reaches the resource in 0.49 of cases (goals ignored 0.23, e10 0.95), forgetting helps round a cut path (11/20 against 6/20) and aversion keeps agents from a danger in one decision, but deliberating doesn't outlive wandering (0.56 against 0.62) and a moved resource isn't solved |
| [L15 Bounded potential](docs/experiments/lif/l15_lif_bounded_potential.md) | Without tuning again, conductance synapses bound the potential but break the agent (0.02 of decisions reach the resource against 0.78), and bounded adaptation alone costs too (0.27); whether unbounded potentials do harm remains open |
| [L16 Gate](docs/experiments/lif/l16_lif_gate.md) | A gate fed by need populations starts deliberation in place of the agent's threshold (lesioned, the agent never deliberates), and with a group per need it matches the hand rule within noise (life +0.04 ± 0.08 at 30 s, -0.04 ± 0.08 at 20 s); a gate that sums the needs opens when two are moderate and does a little worse |
| [L17 Need-weighted goals](docs/experiments/lif/l17_lif_need_weighted_goals.md) | Needs that excite their goal units in the network matter (unweighted, 0.32 ± 0.07 of accepted plans serve the strongest need, against 1.00 by hand), but no calibration matches the hand rule: one serves the right need (0.96) and accepts too few plans (0.51 against 0.73), the other accepts enough (0.78 ± 0.08) and serves the strongest need less often (0.71 ± 0.10); life -0.12 ± 0.04 at 30 s. The hand rule is relative to the strongest need, so the next try is competition between needs |
| [L18 Need rivalry](docs/experiments/lif/l18_lif_need_rivalry.md) | Needs compete through relay groups (winner-take-all) that reach the goals through depressing synapses: accepted plans serve the strongest need as by hand (1.00 ± 0.00 against 0.97 ± 0.03 at 30 s; 0.90 ± 0.04 with the rivalry lesioned), more plans are accepted than in L17 (0.79 ± 0.06) but fewer than by hand (0.91 ± 0.05); life -0.11 ± 0.04, the same without rivalry |
| [L19 Motifs](docs/experiments/lif/l19_lif_motifs.md) | A library of small circuits tested alone, composed with `+` (`proto.lif.motifs`): an AND fires with both inputs and barely with one (selectivity 10.6 ± 0.4 at 25 Hz with fast synapses, 14.8 ± 1.1 at 26 Hz with slow ones; the magnesium block adds little), and a latch with slow recurrence and its own inhibition holds 80.1 ± 3.6 Hz for a second after its set and stops at its reset, each part needed |
| [L20 Selector and register](docs/experiments/lif/l20_lif_select_register.md) | Two more motifs: a selector lets the strongest of three inputs through and follows a change (the strongest output takes 0.94 ± 0.01 to 0.95 ± 0.01 of the activity) but doesn't break ties (decided 0.35 ± 0.11), and with more self-excitation it keeps its first choice instead; a register of three items, written through gated ANDs, holds the last item (34.6 ± 1.6 Hz), ignores a source while its gate is closed (0.1 ± 0.0 Hz) and erases the item before (0.0 ± 0.0), each part needed |
| [L21 Position register](docs/experiments/lif/l21_lif_position.md) | The first composition of motifs: a register of the place one is at, updated by the moves through a node per transition (an AND of place and move) and two registers in master-slave, with phases given as a clock and no Python between steps; a step is right 0.93 ± 0.01 of the time and the place never lost (0.00 ± 0.00), against 0.44 ± 0.06 and 0.66 ± 0.06 with one register; errors come from nodes firing on one input, and the composition is fragile |
| [L22 Gates](docs/experiments/lif/l22_lif_gates.md) | The leak of the AND: a node made of a sum under a threshold fires on one strong input (16.7 ± 0.5 Hz on a place at 83 Hz alone); depressing synapses bound a held input but leak at its onset (25.5 ± 0.5 Hz) and break the register (step 0.29 ± 0.04); a gate by disinhibition (the place excites the node, a hold of its own inhibits it, the move inhibits the hold) stays at 1.5 ± 0.4 Hz on one input and lifts the register's steps from 0.88 ± 0.03 to 0.94 ± 0.01, each part needed |
| [L23 Choosing the move](docs/experiments/lif/l23_lif_choose.md) | The planner of experiment 22 built from motifs: a preview node per transition (a gate released by the place held) passes the value of where each move leads, a selector picks the best move or stays, and the position register takes it, with no Python between steps. With the value of each place given, every walk reaches the goal (1.00 ± 0.00); built in the network from the goal alone, by activity spread backward along the transitions, every walk reaches it too, in 1.01 ± 0.01 times the fewest steps, and stays there (1.00 ± 0.00), against 0.25 ± 0.10 without the spread |
| [L24 Walls](docs/experiments/lif/l24_lif_walls.md) | On a grid of 5 by 5 with walls (paths of 4 to 14 moves, most around a wall), a wave from the goal (latches turning on one place after another, without fading) and a comparator per transition set pointers where the wave came from; the chooser of L23 reads them through depressing synapses. Every walk reaches the goal (1.00 ± 0.00) in 1.01 ± 0.01 times the fewest steps and stays there, against 0.10 ± 0.07 with L23's spread field, whose rates fade with the distance; without the comparison or the pointers' hold, 0.10 ± 0.07 and 0.00 ± 0.00 |
| [L25 Learned transitions](docs/experiments/lif/l25_lif_learned_transitions.md) | The position register's node for each pair (place, move) starts with no projections, and learns them by a triplet rule while the network explores L24's grid (400 random moves, the place reached shown). Then 0.93 ± 0.03 of the 100 pairs are right and 0.96 ± 0.03 of test steps go where the move leads (wired by hand: 0.99 ± 0.01; no learning: 0.25 ± 0.06); every pair met is learned right. The gates had to read the places through depressing synapses: without them a place learned to feed itself, and 0.74 ± 0.09 of steps are right |
| [L26 Learned planner](docs/experiments/lif/l26_lif_learned_planner.md) | The wave's links of L24 learned in the same exploration as L25's register: the register's node for each pair fires the pair's comparator, which binds to the place reached. 0.91 ± 0.03 of the pairs are learned right, and planning on them 0.70 ± 0.15 of walks reach the goal around the walls (wired: 1.00 ± 0.00; 100 moves explored: 0.30 ± 0.15). Every walk that failed needed a pair never met while exploring; without learning, the teacher or the explore inhibition, no walk moves |
| [L27 Roles](docs/experiments/lif/l27_lif_roles.md) | A fact held as roles: a register per role (agent, patient), written through gates the role's cue opens and read through gates a question opens, into a selector. "A acts on B" and "B acts on A" are told apart (0.98 ± 0.02 of pairs, every answer right whichever role came first; an object seen with no cue never answers). Without the role gates the answer is the object presented last (1.00), as in experiment 21; without the read gates no pair is told apart. One fact at a time, roles given by cues from outside, nothing learned |
| [L28 Facts](docs/experiments/lif/l28_lif_facts.md) | Several facts kept in synapses: L27's role register holds the fact being stored or asked, and two associations learn in one presentation, by the triplet rule, the patient of each agent and the agent of each patient. Six facts on seven objects are all recalled both ways ("whom did A act on?", "who acted on B?"), a fact and its reverse told apart, an object never stored gets no answer; an agent of two facts recalls both. Without teachers or learning nothing is recalled; without the role gates, or with one association for both questions, every answer is the object given. One relation, roles and questions given by cues |
| [L29 Chains](docs/experiments/lif/l29_lif_chains.md) | Recalls chained on L28's facts: an answer kept in a result register, copied into the role the next question gives, and asked about again, on a clock given from outside. Every chain right at every step (two and three steps forward, two backward, there and back), with the same associations at each step. Without the result register the chain runs on and is lost (0.83 of later steps get no answer); without the registers' competition or without `take`, steps repeat. The program of questions is given from outside, one relation |
| [L30 Relations](docs/experiments/lif/l30_lif_relations.md) | Facts of several relations: a relation register, and a unit per pair (relation, object), a gate by disinhibition the relation opens, which L28's associations learn from. Twelve facts of two relations on the same objects, each object with another answer under each, are all recalled by relation (1.00 ± 0.00 both ways); a relation never stored, or an object, gets no answer. With the units open whatever the relation, 0.50 (both answers fire); with the relation and the object adding up, 0.15 ± 0.02: the relation binds to every patient and spreads to the agents. A unit per pair, relations and questions given by cues |
| [L31 Cross chains](docs/experiments/lif/l31_lif_cross_chains.md) | Recalls chained across relations: L30's circuit with L29's result register and copies, and an input that clears the relation alone, so that the object copied stays in its role while the relation changes. Every chain right at every step (1.00 ± 0.00: a change of relation once, twice in a row, backward, there and back), and a step under a relation never stored gets no answer. With the relation never changed, every step after a planned change is answered under the relation before (0.85 ± 0.01); L30's and L29's lesions fail as there. The program of questions and relations given from outside |
| [L32 Program](docs/experiments/lif/l32_lif_program.md) | The program of a chain held and run in the network: the query loaded once into slots (a question and a relation each), a pointer that steps through them, and the slot pointed at driving L31's commands, on a clock whose pulses are the same at every step; a halt when no answer comes. Chains of one to three steps right at 0.97 to 1.00, nothing asked past the end (1.00), and a dead end stopped without an answer made up (0.97 ± 0.02; 0.01 invented). With the pointer stuck the first slot repeats; with no pointer the slots mix; with no halt every dead end makes up an answer from the object still held (0.97). The clock and the loading are given from outside; run on the GPU |

## Layout

| Path | Essay | What it holds |
|---|---|---|
| `src/proto/core/` | §2, §3, §5 | The rate model's loop |
| `core/mesh.py` | §2, §9.7 | Units with latent patterns, replicas, links, rate dynamics, Hebbian learning; concepts, conjunction nodes and recall groups |
| `core/inhibition.py` | §3 | Inhibition with a weight per unit, global or by area |
| `core/workspace.py` | §5.1, §5.2 | Coherence measure, ignition, broadcast, `CoherentState` |
| `core/recorder.py` | §5.3 | Log of states and a decaying trace fed back to every unit |
| `core/channels.py` | §5.2 | The input split into a match with the mesh's prediction and a residual |
| `core/system.py` | §5.5 | `CognitiveSystem`: one step of the whole loop |
| `src/proto/perception/` | §3, §9.11 | `senses.py`: latent objects made of parts, seen through noisy senses that each see a subspace; `attention.py`: inhibitory weights over the regions of a scene, moved by fixations |
| `src/proto/goals/` | §4 | `units.py`: goal units outside the mesh, each voicing how well the held content matches it; `deliberation.py`: draft a plan, let goals vote, move trust through inhibitory weights, retry |
| `src/proto/worlds/` | §4 | `places.py`: a world of places joined by paths, some holding a resource; `agent.py`: an agent in it, whose needs set goal priorities and who walks accepted plans |
| `src/proto/roles/` | §9.7 | Role binding: `world.py`, facts with a source, a target and a relation (a cycle, a crossed set, a grid's transitions); `learner.py`, the designs, presentations and questions; `conditions.py`, the settings of experiments 18 to 22 |
| `src/proto/viewers/` | §8, §9.7 | `agent.py`, `agent.html`: record one agent's life and write a page to replay it; `roles.py`, `roles.html`: record the conditions of experiments 18 to 21 on one seed and show what each learned, its answers and their traces; `motifs.py`, `motifs.html`: replay the motifs of L19 to L32 (L25 and L26 on the GPU with `--gpu`) with a lesion each (the gate by disinhibition beside the AND it replaces), the rate of every population over time, the position register's walk, with ANDs and with gates, the move chooser's walk toward a goal, its walk around walls guided by a wave, the register's transitions learned by exploring (a pair as it learns, the map learned on the grid), then walked on, and the planner's wave links learned in the same exploration, then a walk planned on them with its pointers, facts held as roles, a fact and its reverse, six facts learned once and asked by a filler, recalls chained on them, facts of two relations bound by conjunctions, chains across relations, and their program run by the network |
| `src/proto/lif/` | §2, §3, §4, §5.1 | The spiking core in Brian2: LIF assemblies, shared inhibition, adaptation, STDP links, end cells, onset transients of inputs, saturating recurrence, associations by the triplet rule, goal units, arousal, replicas, and an agent in a world of places (`agent.py`) |
| `lif/motifs.py` | §9.7, §9.9 | A library of motifs (AND, with depressing synapses as an option, a gate by disinhibition, latch, selector, gated register) and their compositions (a position register, a chooser of the move toward a goal, a value field built from the goal, a wave from the goal that sets pointers, a register and a wave whose transitions are learned), each a fragment of a circuit, and a bench that runs one alone, built as a few large Brian2 objects (`build_merged`) |
| `lif/gpu.py` | §9.9 | The motifs on an NVIDIA GPU (CuPy): `GpuBench`, with `Bench`'s methods, the same synapses and the same step as Brian2, single precision and its own noise; and `GpuBatch`, many seeds and conditions as one network; checked against Brian2 on the motifs' tests, L19, L25 and L26, which run on it in 30 minutes instead of 4 to 5 hours (`docs/tools.md`) |
| `lif/circuit.py` | §4 | The spiking network described as data (populations and projections, with no control flow), and lesions; `python -m proto.lif` prints it |
| `lif/viewer.py`, `viewer.html` | §8 | The agent viewer for the spiking agent, with spikes, voices, a neuron's variables and learned weights |
| `src/proto/config.py` | | Every parameter of the rate model (`lif/config.py` for the spiking core) |
| `src/proto/report.py` | | Means with standard errors, for the experiments' tables |
| `src/proto/parallel.py` | | `parallel_map` over seeds, and the request for fast cores on Windows |
| `experiments/` | | Numbered, runnable experiments: `rate/` (e01 to e22) and `lif/` (L01 on) |
| `results/` | | Their figures, and pages written by the viewer (`traces/`) |
| `docs/` | | The essay, and the documentation above |
