# Tools and running time

## Running time

Measured on an i9-14900HX, with each seed in its own process:

| Experiment | Time |
|---|---:|
| `e01_workspace.py` | 5 s |
| `e02_binding.py` | 49 s |
| `e03_spontaneous.py` | 13 s |
| `e04_chains.py` | 9 min |
| `e05_branching.py` | 6 min |
| `e06_goals.py` | 1 min |
| `e07_vote.py` | 3 min |
| `e08_world.py` | 25 min |
| `e09_evaluation.py` | 33 min |
| `e10_complex_world.py` | 23 min |
| `e11_recorder_feedback.py` | 30 s |
| `e12_senses.py` | 1.7 min |
| `e13_residual.py` | 6 s |
| `e14_residual_plasticity.py` | 12 s |
| `e15_key_world.py` | 5 s (no cognitive system: walks on the graph) |
| `e16_specialisation.py` | 2.9 min |
| `e17_attention.py` | 3.4 min |
| `e18_roles.py` | 3.6 min |
| `e19_hierarchy.py` | 20 min |
| `e20_release.py` | 20 min |
| `e21_scan.py` | 13 min |
| `e22_planning.py` | 16 min |
| `e23_position.py` | 23 min |
| `e24_two_streams.py` | 33 s (4 cores, Linux) |
| `e25_loop_inhibition.py` | 4 min (4 cores, Linux) |
| `e26_workspace_per_half.py` | 20 s (4 cores, Linux) |
| `l01_lif_workspace.py` | 1 min |
| `l02_lif_chains.py` | 8 min |
| `l03_lif_end_cells.py` | 52 min |
| `l04_lif_interruption.py` | 49 min |
| `l05_lif_saturation.py` | 15 min (Cython, replicas) |
| `l06_lif_competition.py` | 30 min (Cython, replicas) |
| `l07_lif_binding.py` | 30 min (Cython, replicas) |
| `l08_lif_spontaneous.py` | 1.5 min (Cython, replicas) |
| `l09_lif_branching.py` | 22 min (Cython, replicas) |
| `l10_lif_goals_vote.py` | 18 min (Cython, replicas) |
| `l11_lif_world.py` | 97 min (Cython, one network per agent) |
| `l12_lif_life.py` | 80 min (Cython, one network per agent, 12 lives each) |
| `l13_lif_evaluation.py` | 3 h 45 min (Cython, one network per agent) |
| `l14_lif_changing_world.py` | 2 h 10 min (Cython, one network per agent and map) |
| `l15_lif_bounded_potential.py` | 34 min (Cython, one network per agent and condition) |
| `l16_lif_gate.py` | 119 min (Cython, three explorations per agent) |
| `l17_lif_need_weighted_goals.py` | 127 min (Cython, three explorations per agent) |
| `l18_lif_need_rivalry.py` | 122 min (Cython, three explorations per agent) |
| `l19_lif_motifs.py` | 1 min (Cython; 5 min with one Brian2 object per population) |
| `l20_lif_select_register.py` | 1 min (Cython; 12 min with one object per population) |
| `l21_lif_position.py` | 2 min (Cython; 32 min with one object per population) |
| `l22_lif_gates.py` | 3 min (Cython; about 30 min with one object per population) |
| `l23_lif_choose.py` | 5 min (Cython; part A took 2 h 20 min with one object per population) |
| `l24_lif_walls.py` | 28 min (Cython) |
| `l25_lif_learned_transitions.py` | 3 h 55 min (Cython, 10 seeds; most of it the neurons' own updates over 340 s of exploration per seed); 30.5 min on the GPU (`L25_GPU=1`, RTX 4070 Laptop) |
| `l26_lif_learned_planner.py` | 4 h 54 min (Cython, 6 conditions of 10 seeds in one batch; "learned" alone 81 min); 29.8 min on the GPU (`L26_GPU=1`) |
| `l27_lif_roles.py` | about 9 min (Cython, 4 conditions of 20 seeds; 3 of them in 6.7 min) |
| `l28_lif_facts.py` | 6.7 min (Cython, 6 conditions of 20 seeds) |
| `l29_lif_chains.py` | 18 min (Cython, 4 conditions of 20 seeds) |
| `l30_lif_relations.py` | 26 min (Cython, 4 conditions of 20 seeds) |
| `l31_lif_cross_chains.py` | 64 min (Cython, 4 conditions of 20 seeds); 5.0 min on the GPU (`L31_GPU=1`) |
| `l32_lif_program.py` | 26 min on the GPU (`L32_GPU=1`, 4 conditions of 20 seeds); one seed of one condition on Brian2 37 min |
| `l33_lif_clock.py` | 16 min on the GPU (`L33_GPU=40`, 4 conditions of 20 seeds, as two networks of 40); one seed of one condition on Brian2 57 min |
| `l34_lif_recruited.py` | 7 min on the GPU (`L34_GPU=50`, 5 conditions of 20 seeds, as two networks of 50); one seed of one condition on Brian2 7 min |
| `l35_lif_recruited_chains.py` | 13 min on the GPU (`L35_GPU=30`, 3 conditions of 20 seeds, as two networks of 30); one seed of one condition on Brian2 49 min |
| `l36_lif_bound_commitment.py` | 30 min on the GPU (`L36_GPU=40`, 4 conditions of 20 seeds, as two networks of 40); one seed of one condition on Brian2 59 min |
| `l37_lif_repeated_facts.py` | 60 min on the GPU (`L37_GPU=34`, 5 conditions of 20 seeds, as three networks); one seed of one condition on Brian2 67 min |
| `l38_lif_relation_search.py` | 6 min on the GPU (`L38_GPU=40`, 4 conditions of 20 seeds, as two networks of 40); one seed of one condition on Brian2 10 min |
| `l39_lif_path_search.py` | 11 min on the GPU (`L39_GPU=40`, 4 conditions of 20 seeds, as two networks of 40); one seed of one condition on Brian2 23 min |
| `l40_lif_recruited_search.py` | 11 min on the GPU (`L40_GPU=30`, 3 conditions of 20 seeds, as two networks of 30); one seed of one condition on Brian2 41 min |
| `l41_lif_ordered_search.py` | 24 min on the GPU (`L41_GPU=30`, 3 conditions of 20 seeds, as two networks of 30); one seed of one condition on Brian2 45 min |
| `l42_lif_recruited_wave.py` | 68 min on the GPU (`L42_GPU=20`, 4 conditions of 20 seeds, as four networks of 20); one seed of one condition on Brian2 79 min |
| `l43_lif_held_step.py` | 44 min on the GPU (`L43_GPU=20`, 3 conditions of 20 seeds, as three networks of 20); one seed of one condition on Brian2 71 min |
| `l44_lif_held_registers.py` | 64 min on the GPU (`L44_GPU=20`, 4 conditions of 20 seeds, as four networks of 20); one seed of one condition on Brian2 74 min |
| `l45_lif_amplified_steps.py` | 72 min on the GPU for two conditions of 40 seeds (`L45_GPU=20`, as networks of 20, beside four Brian2 runs); about 28 min for each lesion of the teacher (40 seeds) |
| `l46_lif_generalization.py` | 7.5 h on the GPU for three tasks of two conditions on 40 report seeds (`L46_GPU=20`): "as tuned" about 1.5 h, "more objects" about 3.8 h (25.8k neurons, 685 s simulated a seed), "more relations" about 2.2 h (24.4k neurons, 410 s); each task runs in a process of its own (`L46_TASK`) |
| `l47_lif_margins.py` | 6.0 h on the GPU for 17 conditions on 20 report seeds (`L47_GPU=40`), 2.6 h for 7 more (`L47_LEVELS=0.9,0.95,1.1`, `L47_GPU=35`); a batch of 35 to 40 copies of L45's circuit takes about 40 min |
| `l48_lif_pulsed_register.py` | 4.5 min on Brian2 for 14 conditions on 40 report seeds (560 runs of 15.8 s simulated, 24 at a time); 43 s on the GPU (`L48_GPU=1`, 560 copies as one network) |
| `l49_lif_pulsed_registers.py` | about 47 min per batch of 40 copies of L45's circuit on the GPU (`L49_GPU=40`): 2.2 h for the six margins on 20 report seeds (`L49_SEEDS=20`), 45 min for two conditions on 20; the four main conditions on 40 seeds, about 3 h. A batch of 120 copies needs about 56 GB of host memory (the spikes kept grow during the run) and swaps on 32 GB: it ran 8.6 h. In batches of 10 the two conditions on 20 seeds take 21.5 min, not 45, and give the same table to the bit: use `L49_GPU=10` (below, the batch's size). On Brian2, "pulsed" and L45 on 8 seeds (16 runs at once, spikes kept only in the windows read) took 3 h 20 min |
| `l50_lif_repeated_step.py` | 85.5 min on the GPU through the suite for three tasks (as tuned, mirror, three steps) of three conditions on 40 report seeds (`--gpu 10`); L45's suite run on the same seeds (two tasks, four conditions) took 153 min. On Brian2, one seed of one condition on two tasks took 58 min on a cloud container's 4 cores |
| `l51_lif_selection.py` | 2 min on the GPU (RTX 4070, `L51_GPU=10`) for four conditions on 40 report seeds, 1 min on 20 tuning seeds; about 40 min on Brian2 (160 runs of 32 s simulated, 4 at a time on a cloud container's 4 cores). 4.8k neurons; each question's window recorded only |
| `l51b_lif_selected_step.py` | 2 h 47 min on the GPU (RTX 4070, `L51B_GPU=8`) through the suite (as tuned, mirror, three steps; three conditions; 40 report seeds), about 65 min a task of two steps; 36 min for three conditions on 20 tuning seeds, 2.5 min for one on 4. Each question's walk window recorded only |
| `l52_lif_selected_binding.py` | 61 min on the GPU (RTX 4070, `L52_GPU=8`) for four conditions on 40 report seeds, 43 min for three; 30 min for four on 20 tuning seeds, 11 min on 8. 12 facts a seed, each fact's window recorded only |
| `l52b_lif_selected_storage_walk.py` | 3 h 14 min on the GPU (RTX 4070, `L52B_GPU=8`) through the suite, three tasks and two conditions on 40 report seeds, at 1096b9a: about 7.5 min a batch of 8, most of it building and measuring on the CPU. Since a79de5f (the build's duplicate check in one pass, the spikes sorted by neuron on the GPU as they are copied), 121 s a batch of 8 (110 on the GPU, 2 building, 2 measuring), the same table to the byte, so about 1 h for the report; host memory 5.2 GB a batch of 8 (23.6 before). Since 40709c0 only the 24 populations the measures read are recorded (`L52B_WATCH=0` for all, 17 times the spikes): 116 s and 2.6 GB a batch of 8, the same table. Batches of 8 are best: on 8 tuning seeds 211 s in batches of 2, 141 in batches of 4, 121 in one of 8; 16 seeds 241 s in two batches of 8, 532 in one of 16. 27,170 neurons and 1.37M synapses a copy, 194 s simulated a seed |
| `l53_lif_tokens.py` | 74 s on the GPU (RTX 4070, `L53_GPU=8`) for four conditions on 40 report seeds, 40 s on 20 tuning seeds, 16 s on 8. 7,820 neurons a copy (tokens), 1,320 (one module), 7,240 (types); 8 sequences a seed, each run's window recorded only |
| `l54_lif_token_facts.py` | 4 min 41 s on the GPU (3 min 53 s at first) (RTX 4070, `L54_GPU=8`) for three conditions on 40 report seeds, 49 s on 8 tuning seeds. 34,160 neurons a copy (tokens), 13,880 (types); 32 s simulated a seed, each answer's last 100 ms recorded only |
| `l55_lif_token_path.py` | 5 min 27 s on the GPU (RTX 4070, `L55_GPU=8`) for three conditions on 40 report seeds. 34,980 neurons a copy (tokens), 13,880 (types); 38 s simulated a seed, each answer's last 100 ms recorded only |
| `l56_lif_selected_token_walk.py` | about 10 min on the GPU (RTX 4070, `L56_GPU=8`) for three conditions on 40 report seeds, about 2 min for one on 8 tuning seeds. 36,680 neurons a copy; 63 s simulated a seed, each question's window recorded only |
| `l57_lif_freed_tokens.py` | 8 min 4 s on the GPU (RTX 4070, `L57_GPU=8`) for three conditions on 40 report seeds. 37,300 neurons a copy; 54 s simulated a seed, each answer's last 100 ms recorded only |
| `l58_lif_relation_walk.py` | 19 min on the GPU (RTX 4070, `L58_GPU=8`) for four conditions on 40 report seeds, about 4 min for one on 8 tuning seeds. 38,630 neurons a copy; 92 s simulated a seed, each question's window recorded only |
| `l59_lif_answered_freed.py` | about 12 min on the GPU (RTX 4070, `L59_GPU=8`) for two conditions on 40 report seeds. 39,030 neurons a copy; 67 s simulated a seed, each question's window recorded only |
| `l60_lif_pointers.py` | 4 min 39 s on the GPU (RTX 4070, `L60_GPU=8`) for three conditions on 40 report seeds. 26,820 neurons a copy with pointers, 34,980 with wires; 38 s simulated a seed |
| `l61_lif_patterns.py` | 3 min 18 s on the GPU (RTX 4070, `L61_GPU=8`) for two conditions on 40 report seeds. 31,320 neurons a copy; 38 s simulated a seed |
| `l62_lif_bound_links.py` | 10 min on the GPU (RTX 4070, `L62_GPU=8`) for three conditions on 40 report seeds. 41,160 neurons a copy; 55 s simulated a seed |
| `l63_lif_superposed_links.py` | 5 min 50 s on the GPU (RTX 4070, `L63_GPU=8`) for three conditions on 40 report seeds. 44,240 neurons a copy; 24 s simulated a seed |
| `l64_bound_walk/` (text) | about 40 min on the GPU (RTX 4070, `--gpu 8`) for four conditions on 40 report seeds (not timed exactly). 44,190 neurons a copy; 91 s simulated a seed under the loop, 50 s on the clock |

L01 to L04 were timed on Brian2's NumPy target, one network per seed. Two changes since make the
spiking core faster, without changing what a network computes:

- **Replicas.** `LIFCore(config, seed, replicas=n)` runs n independent copies of a network side by
  side: no synapse joins two copies, each draws its own noise, and all receive the same inputs. Most of
  a step's time is a cost per Brian2 object, not per neuron, so 20 replicas cost 0.20 s of computing
  per simulated second each, against 1.6 s for one network (Cython). Agents trained on one schedule,
  as in the chain experiments, can share a network this way. With one replica a core is unchanged.
- **Cython.** With Microsoft C++ Build Tools installed, Brian2 compiles its code: about 1.7 times
  faster than NumPy, after a first compilation of a few minutes that is then cached. `proto.lif`
  uses Cython only if MSVC's environment loads, and NumPy otherwise. Until 2026-12-26
  it loaded neither from Git Bash nor in a job of `proto.jobs`: vcvarsall did not find `vswhere`, and its complaint
  shifted the list of variables by a byte. `core.py` now puts `vswhere` on the PATH; a job on Brian2 before that ran
  on NumPy, S06's check most likely among them (its launch was the same; not looked at while it ran). Floating-point
  rounding differs between the two targets, which over a long run can change individual spikes. L01 to
  L04 were run again on Cython: the conclusions hold, and shares moved by at most 0.10 (each file says
  what changed).

Most of a step's time goes to many small NumPy calls, about 144 function calls per step, with no
single hotspot (`binding` and `Mesh.update` take about 20% each). Windows also moves background
processes to the efficiency cores after about 3 s, which makes a step 2.5 times slower (84 against
210 µs), so `import proto` asks it not to. With 20 processes at once a step took about 256 µs.

In experiment 10, exploring 3000 moves is 900000 steps, about 230 s per agent, while a 200000-step
life takes at most 35 s. So each agent explores once per map and every condition starts from a copy
(`Agent.reconfigured`), which brought the experiment from an estimated 2 h 15 to about 20 min.

Output is buffered when piped, so use `python -u` to follow a long run.

## Inspecting a spiking agent by hand

`proto.lif.view.viewer` does the same for the agent of L11 to L14, and shows what happens inside it:

```bash
.venv\Scripts\python -m proto.lif.view.viewer --world hub --seed 1100
```

The page has the world with the learned links and the assemblies active now, needs over the whole life,
a spike raster around the current moment (10 excitatory neurons and 4 end cells per assembly, 5 goal
units per goal, with perception and cues marked), goal voices and shared inhibition, the membrane
potential, adaptation and open share of one neuron of the assembly chosen by clicking its row, each
decision with its plans, voices, support, blame and verdict, and matrices of the successor links and
associations at the last decision. Potential is sampled every 5 ms and spikes are marked above it from their recorded times: a LIF neuron
has no spike shape, so the potential itself never shows above threshold.

Options: `--world hub|branching`, `--danger`, `--seed`, `--explore`, `--mode deliberates|first|wanders`,
`--aversion`, `--life` and `--fatal` (ms), `--cut 5-6`, `--move water:13`, `--set w_goal=0.4`
(repeatable). Defaults per world are those of L12 (hub) and L14 (branching). Exploring is cached in
`results/traces/.cache` as a stored Brian2 network; recording a life of 120 s then takes about 5 min.
Recording only observes (tested on a short life: the same spikes with and without it).

## Inspecting an agent by hand

`proto.rate.viewers.agent` lets one agent live, records everything it does, and writes a page that replays the
life (`results/traces/`, opened in any browser, no server needed):

```bash
.venv\Scripts\python -m proto.rate.viewers.agent --world branching --seed 500
```

The page shows the world with the map the agent has learned (successor links by share, impossible
ones in red, and which resources each place is linked to), its needs and goal voices, every
deliberation with each plan's states, the vote at the end of each state, the best voices, support and
verdict, and the activity of every concept with the states that held the workspace. Play it, click
the timelines to jump, or step through events (arrow keys) and decisions (`[` and `]`).

Options choose the world (`hub` or `branching`, `--danger`), the agent (`--seed`, `--explore`,
`--mode deliberates|first|wanders`, `--aversion`), the life (`--life`, `--fatal`), changes made after
exploring (`--cut 5-6`, `--move water:13`) and any parameter (`--set plan_stops_at_verdict=False`,
repeatable). Exploring is cached in `results/traces/.cache`, keyed by world, seed, exploration and
parameters, so only the first run with them takes a minute or more. The defaults are experiment 10's,
and the recorded life is the same as in the experiment. Recording only observes: the agent is a
subclass that logs, and `CognitiveSystem.observers` sees each step after it happens.

## Inspecting role binding by hand

`proto.rate.viewers.roles` records experiment 18's four conditions (or experiment 19's five, with
`--experiment 19`, pages `roles19_<world>_s<seed>.html`, experiment 20's seven with `--experiment 20`, or experiment 21's five with `--experiment 21`) on one seed and writes a page to see where
each design holds the roles, and why it answers as it does (`results/traces/roles_<world>_s<seed>.html`):

```bash
.venv\Scripts\python -m proto.rate.viewers.roles --world place --seed 0
```

The page has four parts.

- **What each design learned:** a graph per condition of the groups of units, with the facts, the
  successor links (one way) and the symmetric links (both ways), after any round of presentations.
  With areas, each object has a group in the source's area and one in the target's.
- **The questions:** the forward, chain, backward and reversed answers for each fact, and a table of
  the weights that explain them (successor links each way, the symmetric link, and, with areas, the
  link between an object's two groups).
- **A trace of any question or presentation:**
  - what the senses send to each group and the activity of each group;
  - the states that held the workspace;
  - where attention looks;
  - the residual of the input and the surprise that gates learning.
- **What the senses deliver:** how close a noisy view is to its object and to the others.

Options: `--world place|time|mixed`, `--seed`, `--repeats`, `--every` (steps between samples). Recording
the four conditions takes about 40 s. Recording only observes: the system's steps and attention's
fixations are wrapped, and the learners are the experiment's.

## The motif viewer

`proto.lif.view.motifs` replays the motifs of experiments L19 to L49 on one seed, each run as its experiment runs
it and with a lesion beside it (each scene's docstring says what it shows; `--help` lists the scenes, and `--only`
picks some), and writes `results/traces/motifs_s<seed>.html`:

```
.venv\Scripts\python -m proto.lif.view.motifs --seed 0 --gpu
```

The viewer is a package: `common` holds the registry of scenes, the benches, the recordings and the page;
the scenes live by family of experiments (`basic`: L19 to L24, `learned`: L25 and L26, `facts`: L27 to L31,
`programs`: L32 to L37, `search`: L38 to L45, `memory`: L48 and L49, `tokens`: L53 on). A scene is a function
`scenario_<name>(seed, bin_ms)` decorated with `@scene(<experiment>)`, or `@scene(<experiment>, gpu=True)` when it
also takes `gpu=True` (then `--gpu` runs it on the GPU); the page shows the scenes by experiment. A scene that
replays an earlier one on a later circuit is a line in its module's table (the experiment's module and its two
conditions), not a function.

The page is the one of an experiment (below, "The page"), each run chosen in a menu; what these scenes add is on its tab
*Scene*, the first shown for a run without a blueprint: the rate of every population over time (inputs in orange, the
motif's populations in green; only for a run without a blueprint, whose score shows the same activity), the phases (which
inputs were on), what the motif should do, and the circuit as data.
For the position register it also shows the walk: the place held after each step, against the place on the
path and against where the move leads from the place held before. For the move chooser, the walk is judged
against a place one step closer to the goal, which is marked on the grid. The walls are drawn on the grid.
For L25 two more cards: one pair (place, move) as it learns, its step zoomed in (the move, the node, the
place seen and the place it drives, with the mean weight of the node's synapses to that place and to the
others, sampled every 20 ms), and its weights after each of the 400 moves explored; and the map learned, an
arrow per pair on the grid (right, wrong, or not learned), with the share of pairs right against the moves
explored. For L26 the same two cards, for the wave's links: a pair's comparator as it learns from the place its
move leads to (the move, the register's node that teaches it, the comparator, the place seen and its place in
the wave), and the map the comparators learned; the walk's grid also shows the pointers the wave set (green
toward the goal, red not). For L30 a card draws the circuit: the relation register, the role items, the
conjunctions (a square per relation and object), the associations and the answer, each lit by its rate at the
time shown, with the links learned
drawn from their source to their item and lit as their source fires; for L31 to L33 the same card, with the
result register below the answer. For L30 to L45, written with `proto.lif.net`, each row of the trace shows its
population's kind beside its name, and a menu shows one kind at a time; the run's circuit is drawn as a blueprint on the
tab *Circuit*, its lesion chosen. Those runs also record every population's rate (20 ms bins, a byte a bin).
For L42 to L45 a card draws the facts as a graph, as the network holds them: an object per node, shown only from
the first fact that names it, and a fact per arrow from its agent to its patient, coloured by its relation, shown
from the time its relation is held. An arrow's width is read from the synapses of the units recruited for its fact
(the unit of the patients' pool learned most strongly from its agent and relation, and the agents' pool's from its
patient and relation), at the end of each phase (`record`'s `track`, read once a phase): the recall (`pu` → `pa`),
the recall back (`au` → `ag`) or the wave (the weakest of its three links), each scaled by its largest. An arrow
glows by the rate of a population of its fact's own (its unit in either pool, its comparator, its pointer, its
loop's gate), a node fills by its object's (the roles held, the patient or agent recalled, the answer, the result,
the wave's places or climbs), and rings show the origin and goal registers. Every card follows the page's one time.
L57's two scenes (`--only freed_tokens --gpu`: its first trial, freed and without the freeing, every module's items, tags, links, the current token and the answer, with the blueprint; the expected and given answers under each) take about 10 s on the GPU and weigh 6 MB. L45's two scenes take about 9 minutes on the GPU. L48's three (`--only pulsed_register`: the pulsed register, its lesion, and L44's register held by firing, with the blueprint) take about 25 s on Brian2. L49's two (`--only pulsed_registers`: L45's circuit with its origin and goal held in facilitating synapses, and the lesion without facilitation; the wave scene of L42 to L45, its phases cut at each refresh pulse) take about 43 minutes on Brian2 and weigh about 25 MB. The page for L30 to L32 on one seed weighs about 15 MB; for L30 to L38, about 74 MB. L26's to L45's circuits come from their experiments (`experiments/lif/`), so the viewer runs from the
project root. `--no-l25-lesion` and `--no-l26-lesion` leave out a lesion, each of which explores
400 moves of its own; `--only planner,walls` records only some scenarios. The scenarios run in parallel;
without L25 and L26 it takes about 3 minutes (Cython), most of it for L24. L25's and L26's explorations of 400
moves take far longer on Brian2 (the page took about 34 minutes on seed 0 with L25 alone); with `--gpu` they
run on the GPU (`proto.lif.sim.gpu`): L26's two scenes take 200 s, and the whole page, L25 and L26 with their lesions, 6.5 minutes on seed 0.

## Writing a circuit of motifs (`proto.lif.net`)

`proto.lif.net.Net` writes a circuit of motifs as what it does, over the same `Circuit` data. Motifs return
handles: a population is a `Pop`, a name that wires itself (`a.excites(b, w)`, `a.inhibits(b, w)`); a
register gives its items and its answer (`ops.answer[0]`), a latch its links (`halt.set_link`). Blocks are
named with `with net.part("..."):`, lesions declared next to what they cut (`net.lesion("no halt", ...)`), and
`net.circuit(condition)` gives the circuit with that condition's lesion. Every population has a kind, in
plain words, set by the motif that makes it, its inner populations included: "input", "input, driven from
inside" (an input the wiring drives), "gate", "gate's hold", "latch", "register item", "register answer",
"register write gate", "position item", "transition gate", "competition", ... (`net.kinds`, `pop.kind`). A base
circuit written by hand is typed as far as its data shows, else "written by hand". The names stay as the motifs
make them; the kind is beside them. `net.describe()` lists the circuit block by block, as a netlist with the
kinds, then how many populations of each kind:

```
.venv\Scripts\python -c "from proto.experiments import on_path; on_path(); import l32_lif_program as e; print(e.net_of('program')[1].describe())"
```

Motifs are added in the order they are written and the wiring after them all, in its own order, so a
circuit written by hand in that order comes out the same: the same populations and projections, the same
synapses drawn. Only the wiring's projections are named anew, for what they link; projections' names don't
change how a circuit runs. L30 to L45 are written with it (`net_of`); L31 starts from L30's net
and L32 from L31's (`net.extend`), their parts and kinds kept, so that every population of L32 has the kind its
motif gives it. L33 is L32's net with a clock passed in (`l32.net_of(condition, clock=...)`): the function makes
the ring and the pulses where L32 made its inputs. L35 passes a binding the same way
(`l32.net_of(condition, binding=...)`, handed down to L30's): the pools where L30 made its conjunctions. `tests/test_net.py` checks that their circuits are those written by hand before. The
experiments before L30 are still written by hand.

### A circuit written as logic (`proto.lif.lang.compiler.logic`)

`Logic(net)` wraps a `Net`: its signals are the net's populations with `&` (a gate, the left operand the source),
`~` (a NOT, or a veto inside a gate), `any_of(xs)` (an OR), and `let(name, expr, ...)` adds the motifs an expression
stands for, each with one fixed expansion (the module's docstring has the table); `hold`, `until`, `floor`, `drive`,
`encode`, `decode`, `pair`, `wta` and `register` cover latches, extra inhibitions, biases, relays, patterns and
permutations. Written in the order of the `Net` calls it replaces, it gives the same circuit:
`experiments/lif/08_tokens/l62_logic.py` is L62's, with the same fingerprint (`tests/test_lang_logic.py`). `view()` prints
the circuit as equations, copies folded with their indices:

```
.venv\Scripts\python experiments/lif/08_tokens/l62_logic.py
```

With `--check`, each operator, with each set of values the circuit uses it with, is run alone on Brian2
(`Logic.check`, `logic.regime`; about a minute): up to which rate of its source a gate stays shut, what it relays
open, from which rate a NOT stops. L62's (seed 0, 300 ms per rate):

```
gate  rec_0 +23      w_hold=30, w_relay=8                 shut up to 231 Hz of its source, leaks 6 Hz at 329 Hz
gate  w0_0 +295      w_hold=30, w_relay=20                shut up to 48 Hz of its source, leaks 6 Hz at 128 Hz
gate  mx_0_0 +63     w_hold=90, w_relay=20, w_release=45  shut up to 231 Hz, leaks 4 Hz at 329 Hz
gate  read_0_0 +63   w_hold=150, w_relay=20, w_release=75 shut up to 405 Hz
gate  sr_0_0_0 +191  w_hold=60, w_relay=20, w_release=30  shut up to 128 Hz, leaks 10 Hz at 231 Hz
not   in_off +8      tonic=12, silence=8                  63 Hz alone, silenced from 130 Hz of its input
```

It is a test in isolation: whether a gate holds in the circuit depends on how fast its source fires there. It
says why L62's fixes were needed (the write gate leaks past 48 Hz, so the features at 400 Hz could not be its
source; the agent's units at 340 Hz needed a tighter hold, the token reached a tighter still).

The design and what is deferred: `docs/design/network_dsl.md`.

### A circuit written as text (`proto.lif.lang`)

A circuit can be a folder of three files: `circuit.net` (the logic, no number), `circuit.consts` (counts, codes,
permutations: what changes the graph) and `circuit.params` (sets of values, each with the environment variable that
overrides it, `?L62_WIRE`, then the values of each role of the circuit). L62's, `experiments/lif/08_tokens/l62_bound_links/`:

```
module token : MODULES, cleared by clear_prog
in token:                                     # run for each token, k its number
    state taken
    state unit : UNITS                        # latches, made once everything is written into them
    free = !taken
    recruited = shown & free & !gap & !any(token[<k].free)
    unit <- recruited & feature               # a gate a unit
    taken <- any(unit) & gap
```

with, in `circuit.params`, `token.recruited : GATE, veto=W53.veto` and `token.unit : HOLD, ..., floor=WIRE.floor,
write=WRITE`. `lang.compile_net(folder, condition)` gives `(config, net, logic)`, `lang.build(folder)` an
`Experiment`'s `build`; the module's docstring lists every statement and every key of the values.

The readable L62 is L62's network with other names and in another order: one **shape**
(`proto.lif.circuit.shape`, a hash of the graph blind to names and order) with `net_of`, not one fingerprint, so it
gives other numbers seed by seed and the same means (`python -m proto.lif.lang run experiments/lif/08_tokens/l62_bound_links` runs it with its protocol). `l62_bound_links/faithful/` is
the line-for-line copy, with `net_of`'s names and order, and its fingerprint (`tests/test_lang_text.py`). From the
command line, the equations, the size and the fingerprint (`--check`: the operators' regimes, as above):

```
.venv\Scripts\python -m proto.lif.lang experiments/lif/08_tokens/l62_bound_links --condition bound
```

### An experiment written as text (`circuit.protocol`, `proto.lif.lang.runner.run`)

Beside its circuit, a folder can hold its protocol, `circuit.protocol`: the experiment's name, conditions, seeds and
measures, then the schedule of one seed (`proto.lif.lang.runner.protocol`, whose docstring lists the statements):

```
measure none = correct("none")
schedule:
    on tonic
    for trial in TRIALS:
        rng = draw(62, trial)                   # seeded by the seed and these numbers
        x, a, b, c = rng.choice(OBJECTS, 4, replace=False)
        show(x, None)                           # a function of the protocol: pulse object[o] for SHOW, wait ...
        read answer over 100 above 20 as "one" expect a
```

Lines that are none of the protocol's statements (`pulse`, `on`, `off`, `wait`, `read`) are Python; durations come
from `circuit.params`. The folder then runs with no Python file of its own:

```
.venv\Scripts\python -m proto.lif.lang run experiments/lif/08_tokens/l62_bound_links --gpu 8
```

A `circuit.net` can include another folder's: `use "../l62" @ 7c5e4d3b8ee5` puts L62's circuit there, and the
pin stops the compiler if L62's circuit no longer has that shape (`proto.lif.lang.compiler.compile.shape_of`); an error inside
the included file points at its own line. `circuit.params` and `.consts` take `use "../l62"` the same way, and a
role given again replaces L62's. L63's folder is L62's with what L63 adds (`recruited until back` adds a veto to
L62's recruitment). `python -m proto.lif.lang FOLDER --expanded` prints the circuit with its uses expanded, and the
page shows it first.

`python -m proto.lif.lang flat L101` writes a circuit built on a chain of libraries as one block to read
(`results/flat/L101.net`, not committed; `--condition`, `--bare` without comments, `--print`): each population once,
followed by every line that changes it, whichever library holds it, each line with its file and number and its own
comment on its right. The lines outside the modules come first, then one `in token:` (one per module) holding the same
parts; a population declared on one side and changed on the other has a group on each, with a line that points to the
other. The lines taken out by a `without` or turned off by a constant are left out. `--declarations`: each part's
declarations first, a blank line, then the rest (a survey of what each part declares). It is generated, never edited
or used, and does not compile as it is shown (a write into a state may come before its declaration); with those
writes put last, it compiles to the circuit's own shape (`tests/test_lang_flat.py`; L62 to L102 checked). The run's page (`view`, `page`) shows it as
the first of its sources, `circuit.net, one block (flat)`, kept in `results/traces/cache` under the text of the files.

L62's protocol gives the events, reads and measures of its Python experiment, seed by seed
(`tests/test_lang_protocol.py`). A condition's lesion is written in `circuit.net` by the cut points it removes, a role
and a part (`lesion "no veto": reached.veto`, `lesion "no memory": slot.seen.recurrent`, `slot[1]...` for one copy;
the parts: `proto.lif.lang`'s docstring), and gives the projections the Python declared (L62's fingerprints kept).

### A page of an experiment written as text (`proto.lif.lang.viewer.view`) and the playground

`python -m proto.lif.lang rates FOLDER --read n --gpu` runs one seed (a tuning seed, 0 by default) and prints each
line of the files with the mean rates of the populations it made over that read's window (copies folded as lowest,
median, highest), then the leaks: every gate firing above 5 Hz in the 10 ms bins where its opener is under 2 Hz, with
its source's rate there and its hold. `--trace a,b` adds those populations' rates in bins of 50 ms, `--window t0:t1`
another window. Written after L64, where each fix was a leak found by hand this way.

`python -m proto.lif.lang tune FOLDER --knob NAME=v1,v2 [--knob ...] --gpu 2` tunes values (the procedure and its
reasons: `docs/design/tuning.md`). Each value of each `?NAME` knob is run alone (`--grid`: every combination) on the
search seeds (tuning seeds 0 to 11, `SEARCH_SEEDS`) beside the values as written, and judged on the difference with
them seed by seed, with its standard error: `gain` or `loss` over 2 standard errors, else `noise`, not to be kept.
What is kept is run once with `--seeds validation` (tuning seeds 12 to 19, which no search sees) and kept only if it
gains there too. `--objective` names what is judged: a measure, `condition:measure`, or a gain over a control
(`"tokens:before-types:before"`, with `--condition tokens,types`); `--base NAME=value` sets a knob in the base too;
`--dry` prints the settings, their fingerprints and the jobs left to run. Every job is kept in
`results/tuning/<folder>.jsonl` (by fingerprint, protocol, knobs, condition, seed and simulator), so nothing runs
twice. Without `--gpu` the jobs run on Brian2. Each setting runs in a process of its own (the knobs are read from the
environment when the circuit is compiled). Written after L65, whose values set by hand on eight seeds lost 0.19 on
the report seeds.

`python -m proto.lif.lang sensitivity FOLDER --gpu 2` moves every `?NAME` the values files read (a set's by each of
its numbers) by ±20 % (`--step`), one at a time, and ranks the knobs by the larger of their two paired differences
with the values as written, in standard errors, each with its shape (`flat`, `slope`, `peak`, `edge`);
`python -m proto.lif.lang pairs FOLDER --gpu 2` runs the first three that matter (`--top`, or `--pair A,B`) two at a
time on the grid {-20 %, 0, +20 %}² and gives each corner's interaction. Both use `tune`'s store and seeds, and
describe the settings (a compile each, 20 s for L65) in parallel processes, kept in
`results/tuning/<folder>.prints.jsonl` (not committed) under a hash of the sources. Cost: a knob is two settings, each
the search seeds times the conditions (L65's 61 numbers: 122 settings, about 4 h on the GPU at `--gpu 2`; pick some
with `--knob`); a pair four settings more. On the GPU the settings share batches (since 2026-12-30: `--gpu 48`
takes four settings of 12 seeds at a time), with the rows a run a setting gives. On the selection bench (Brian2, 12 jobs of 6 s simulated): 2 min a setting.

`python -m proto.lif.lang lint FOLDER` checks a circuit before it runs (`docs/netlang.md`): no simulation, about 1 min
for L65 (two compiles and the protocol's schedules; a thousand plays of a protocol that waits, its waits answered by
chance, take 3 to 6 s). A bench (`only "part", ...`, `experiments/bench/`) runs a
library's module alone on synthetic inputs: the selection's bench, 49 populations, 16 jobs in 2.5 min on Brian2.

Every tool of the package (`proto.lif.lang`, `.view`, `.run`, `.rates`, `.page`, and `view.pyw`) takes its folder as
a path from the project, a path from `experiments/` (`lif/08_tokens/l64_bound_walk`), its id (`L66.2`), a folder's
name from before the ids (`l66_world`), a prefix only one id has, or a word only one folder's path or title has
(`proto.lif.lang.viewer.page.resolve`).

`python -m proto.lif.lang view FOLDER` runs one seed of a circuit's folder with its protocol, its main condition (the
protocol's first; since 2026-12-17 the default, `--all` for every condition), each condition a tab
(in a circuit of several agents, a tab per condition and agent, `said · a`, with that agent's blueprint, activity and
rates; the replay is shared),
and writes its page (results/traces/lif/<family>/, as experiments/ is laid out: `results/traces/lif/08_tokens/l62_s0.html`; a replay goes beside it; "The page", below). `--until` keeps the first ms of a long run, `--gpu` runs on the GPU. A page asked again is drawn from results/traces/cache/ in a few seconds, without simulating or
compiling: each condition's run and the page's data are kept under a key of what decides them (the folder's files with
those of the libraries they use, the environment's values they read, the seed, the options; not the code, which
other work edits all the time: a run kept under other code is drawn with a warning); `--fresh` runs again,
`--no-cache` neither reads nor keeps. The page carries its data compressed and inflates it as it opens (about a
second): L78's page went from 130 MB to 39 MB. `experiments/playground/` is a small circuit to try the language on (three lights, a memory,
a recall on a cue; its README says what to change):

```
.venv\Scripts\python -m proto.lif.lang view experiments/playground
.venv\Scripts\python -m proto.lif.lang view lif/08_tokens/l62_bound_links --until 6000 --only bound
```

**The page** (`proto.lif.view`: `motifs.html` the shell, `page.css`, `page.js`, with `blueprint.js`, `replay.js` and
`scenes.js`; `write_page` puts them in one file, which opens from the disk) is one screen with one time:

- *top*: the experiment, its conditions or agents, the tabs *Circuit*, *Rates and leaks* (with the number of gates that leak
  over the run) and *Sources*; *Full screen* leaves the blueprint and the time bar alone; *Light* or *Dark* is kept for every page;
  *About* has the circuit's description, what the run's reads gave and the help;
- *left*: the parts by group, each with a dot lit by its rate now, searched by name or by population; for a circuit of at
  most 60 nodes, its lines;
- *centre*: the blueprint (below, "A circuit as a blueprint"), its rarer controls under *More* (lesion, copies, nodes, holds,
  activity, legend);
- *right*: the world at this time, what the network holds, the image shown, then on a click the inputs, the links between
  tokens and what happened; under them the details of the part chosen and its rate over the run;
- *bottom*: play (space; the arrows move by 0.1 s, 1 s with Shift), speed, phases, next question, the last event; then the
  questions and answers, a track per display (per array of inputs on demand), and the score: a thin row per part over the whole run, coloured by
  the highest rate among its outputs, a group opened to named rows by a click. A click or a drag there sets the time. The band's upper edge is dragged
  to resize it.

*Rates and leaks* gives `.rates`' lines and leaks for the whole run or a read's window: the leaks by family (gates of one
name but for its indices, `match_k_wj`), opened on a click, the lines filtered by a name. Parts are named from
their sentences in `circuit.net`, or by a `parts.names` file (`docs/netlang.md`, "Short names for the pages").

`python -m proto.lif.lang pages` renders the pages of every experiment written as text that has none yet (ids given:
those only; `--fresh` runs them again; the main condition only, every condition with `--all`), newest first, one at
a time in a process of its own, each only once no other Python process has been on the GPU for a minute in a row (`nvidia-smi
--query-compute-apps`; `--quiet`): started as a job, it waits behind the other threads' runs without slowing them.
A run past `--timeout` (120 min) or failing is noted and skipped, its log beside the page. A render starts with `--free` (5 GB)
of memory at hand; one that holds over `--max-gb` (12) or leaves the machine under 2 GB is cut and put last, made
again on the main condition's first `--short` seconds once the lighter pages are done. A page made so says it at its top
(`Short version`) and in the index, from the file `view` writes beside it (`l78_s0.short.txt`). `results/traces/index.html`
lists the pages by family, rewritten after each one (`--index` writes it alone). Open it in the browser, or serve
`results/traces` (`python -m http.server 8765 --bind 127.0.0.1`) for the built-in browser.

```
.venv\Scripts\python -m proto.jobs start pages -- .venv\Scripts\python -m proto.lif.lang pages
```

### A replay of the agent in its world (`proto.lif.lang.viewer.replay`)

`python -m proto.lif.lang replay L76 --gpu --seed 0 --open` runs one seed with every spike kept and writes a page:
the scene as the protocol declares it (`world` lines: places, links, things, the agent, notes), what it chose to
show of the network (`display` lines: a flag, one of several, a set), every input given to the network with its rate
(an array drawn as an image with `display x as image width n`), a log of the questions and reads, and a strip
per display and per input over the run, with a cursor to play or drag. The page holds its data and needs nothing else, so it can be
sent or put on a site as it is. It is driven by the data alone (`docs/netlang.md`, "A replay of the agent in its
world"): another world or other populations need lines in the protocol, not a change to the page. The experiment's
own page (`python -m proto.lif.lang view L76 --gpu`) shows the same replay in its right panel, for each condition it
ran (a protocol with no `world` line shows the inputs and the displays), at the page's time; there each
display has a *link* that opens on the blueprint the part holding the populations of the value shown, its node chosen
and centred. Both draw it with one component (`proto.lif.view`'s `replay.js`), the scene at the size it is shown at: a place is
a box around its name, cut to the room it has (the whole name on hover).

### A circuit as a blueprint (`proto.lif.view.blueprint`)

`net.graph()` reads a `Net` as a graph of motifs: a node per motif, its inputs (the populations passed to it)
on the left, its outputs (its own populations the rest reads) on the right, and links between ports for the
projections. Each projection is counted once, inside a node or in a link (`tests/test_net.py` checks it).
`proto.lif.view.blueprint` draws it as a page:

```
.venv\Scripts\python -m proto.lif.view.blueprint l32_lif_program --condition program --out results/blueprints/l32.html
```

The page lays the graph out left to right with ELK (elkjs, from a CDN: the page needs the network when it is
opened; offline, it falls back to columns). The blocks of `net.part` are frames; nodes made in a loop (`give_0`
to `give_6`) are folded into one (×7) and unfold on a click on their badge. Links excite (arrow), inhibit (bar)
or are learned (dashed); several projections between the same ports are one link, its count and weights on
hover. A menu shows what a lesion cuts: links dotted, cuts inside a node on its title. A click on a node lists
its ports, its populations with their kinds, what it holds inside and its links; nodes drag, the view pans and
zooms. A node of more than one population opens (⤢; "open all" opens every one shown): its populations become boxes inside it, its own projections
are drawn between them (self-excitation as a loop over a box), and its ports stay on its border, each joined to
the populations it really reaches or leaves from. A gate by disinhibition is drawn as one box with a lock: its
hold is hidden, and what inhibits the hold is drawn as a dotted link to the lock ("opens"); "show holds" draws
the holds as boxes. A click on a box tells what keeps it shut, what opens it, and its projections inside and
out. Long chains (the pointer's places) wrap into rows, and each column keeps the motif's order. `graph()` gives
each node its projections with their ends (`inner`), each link its ends, and each hold its gate (`holds`);
`tests/test_net.py` checks them. Any experiment with `net_of(condition)` can be drawn (L30 to L45). The drawing is a component
(`blueprint.js`, `blueprint.css`, `assets()`): this page is a shell around it, and an experiment's page has it at its centre.

With a recording (an experiment's page), a node's header is lit by its outputs' rates, its ports by theirs, the
populations of a node opened by theirs, a link by its sources'; a gate's lock opens (🔓) while what opens it fires, and the
links from what opens it (onto its hold) turn from faint dots to a solid red stroke. A click on a node or a population charts
its rate over the run beside the drawing; a click in a chart sets the time. A right click (without dragging) offers to track
it in a window over the blueprint, moved by its title and resized by its corner, as Nengo's probes; a window can be
minimized to its title, or pinned to the canvas, so that it moves and zooms with the drawing.
A large circuit (over 60 nodes) starts with a card a part. Under a zoom of 0.5 a card is a plain node lit by the highest
rate of its part, the links thin lines, and only these parts are named: the one chosen, the one under the pointer with its neighbours
(what comes in in blue, what goes out in green), and those lit well above their own median at this time. The gaps between
the layers of parts are widened to the shape of the view.
Drawing stays fast on large circuits: the blueprint repaints only the attributes whose value changed, moves
its view at most once a frame, hides the labels under 4 px on screen when zoomed out below 0.4, tests nothing under
the pointer while panning, and on a hover changes only the opacities that differ, at most once a frame, waiting
120 ms before it leaves a node or a population.

## Running an experiment (`proto.lif.experiment`)

From L33 on, an experiment is its circuit (`build`), its trials (`schedule`) and its measures (`measure`); the
rest is `proto.lif.experiment.Experiment`: a job (condition, seed) played on Brian2 (`run`) or, many at a time, on
the GPU (`run_gpu`), the jobs run in parallel processes or in batches (`results`), and the table of means with
standard errors (`main`, with `width`, `column`, `digits` and an `after` hook for a row's extra lines). The
environment is read by the experiment's name: `L45_GPU=auto` (batches sized by the circuit, below), `L45_GPU=1` (one
network), `L45_GPU=n` (n copies at a time), `L45_ONLY`, `L45_ALL` (its `extra` conditions too), `L45_TRACE`. `events_of(phases, window)` turns phases (inputs on, ms, learning, read) into the events
`Bench.play` and `GpuBatch.play` take, each read recorded over the last `window(read, ms)` ms of its phase (L32,
L34 to L42). Before this, each experiment carried its own copy of them; the migrated experiments were checked to
give the same results to the bit, on the GPU (every condition, one seed each, L32 to L46) and on Brian2 (L38, one
job). L33's schedule (a read at the start of a phase) and those before L33 are still their own.

**Stopping early.** An experiment with `contrasts` (a protocol's `contrast past: "tokens", "types"` lines: the
measure, the condition, its control) is run for those differences, and `main` stops adding seeds once they are
established. The seeds are taken in their order, 12 then 4 by 4 (`EARLY_FIRST`, `EARLY_STEP`), every condition on the
same ones; at each look each contrast is tested on the seeds run so far, the two conditions compared seed by seed
(Student's t on the differences, two-sided: `report.paired_test`), and the run stops when every one has p under 0.05
divided by the number of looks planned (8 for 40 seeds: 0.00625, about 3.3 standard errors at 12 seeds and 2.9 at 40).
Dividing by the looks (Bonferroni) keeps the chance of ever calling a contrast that is no difference under 0.05
whatever the looks share; simulated on shares of three questions a seed with no difference, 2.3 % of runs stopped.
A gap such as 0.68 against 0.24 stops at 12 to 16 seeds (13.5 on average in that simulation), one of 0.65 against 0.46
runs 31 seeds on average and all 40 a third of the time. The table is over the seeds run, and the lines under it say
how many and what each contrast gave (`16 of 40 seeds run (100 to 115), stopped early`, then `past: tokens − types =
+0.44 ± 0.09 on 16 seeds, p = 0.0002`). A run stopped early stopped because the difference looked large, so its means
overstate the difference somewhat: what it establishes is the sign, and a number meant to be quoted for its size is
run with `--full` (`{name}_FULL=1`). `--only` conditions that leave no contrast run every seed. L65 to L67 have their
contrasts; the experiments before have none and run as before.

`main` prints under the header a line `circuits: bound c29c66b6cb07, ...`: each condition's fingerprint
(`proto.lif.circuit.fingerprint`), a hash of the circuit (every population and projection, all fields, in order)
and of the `LIFConfig`. Two circuits with one fingerprint are the same network for a seed, so a results file says
which circuit gave its numbers, and a rewrite of a circuit (`proto.lif.lang.compiler.logic`) can be checked against the one it
replaces without running anything. Results written before 2026-12-02 have no such line.

## Compiled circuits kept (`.cache/compiled`)

`compile_net` keeps each circuit it compiles (config, net, logic, pickled) in `.cache/compiled`, under a hash of what
a compilation reads: every file of `experiments/` (libraries and pinned copies), the folder, the code of `src/proto`,
the condition, and the environment variables a `?NAME` of those files names. A circuit is compiled again only when one
of them changed (a folder outside `experiments/`, a test's, is compiled each time); the shapes that pins check (`shape_of`) are kept beside them. The 60 most recent are kept (a circuit
of L83's size is 17 MB). `LIF_COMPILE_CACHE=0` compiles every time. Within a compilation, the print of a pinned values
file is made once (`values.printing_once`: a chain of pinned libraries printed each level's whole chain again, 638
times for L83). L83: 20 s a condition in a fresh process before; 2.6 s for a condition not yet kept once the pinned
shapes are, 0.3 s for one kept; 1.8 s compiled again in a process that has compiled it once.

## A circuit run as logic (`--lite`, `proto.lif.sim.lite`)

    .venv\Scripts\python -m proto.lif.lang run L62 --lite                 # every seed and condition, on the CPU
    .venv\Scripts\python -m proto.lif.lang timeline L66.3 --lite --window 2500:5000   # one seed, step by step

The circuit a text experiment compiles to (its lesions and agents too) and its protocol (events, `wait until`, reads,
measures, expectations, triage) unchanged, with each population a boolean instead of its neurons, a step of 5 ms a
layer. The kind of each population (set by its motif) gives its rule: a gate open while its source fires and nothing
inhibits it, a latch set by its input held 10 ms and held by its own loop until a clear, a register or a selector
taking the strongest input held 20 ms (a selector keeps its winner while its input holds), a NOT shut by any input, a
`decode` weighing its vetoes against its code as the weights give (so that superposed links are read as in LIF),
`atleast n` by the `n` of the file, slow synapses as timers (a weak `slow` projection fires its target after w p N
gathers 245 mV ms: about 350 ms for L65's `STALL`), `<~` synapses written while their three ends fire at 50 Hz or
more, a ring's phase for the time its hold gives. When nothing changes the run jumps to the next event: L62's three
conditions on 40 seeds take 36 s with their compilation (about 0.1 s a seed), against about 5 s a seed on the GPU.

What it is for: the logic of a circuit before a run (a line that never fires, a lesion that changes nothing, a
protocol waiting for what never comes), in seconds and with no GPU; and the losses of the LIF run that are not the
logic's. It reproduces what the lesions do (L62: one key, none 0.00 and wrong 0.33 against 0.14 and 0.31; no veto,
nothing right; the playground's memory lost without its loop; L66.3 without the moves known, 0.33 of the torus
against 0.41) and gives every seed the same answer where the logic is right (L62 1.00 at one to four steps, against
0.88 to 0.74). A loss of the LIF run that lite does not have is a loss of rates or noise; one that lite has too is the
logic's: L65's walk, which tries its moves in a fixed order and remembers no place passed, goes round a loop of four
tokens until its window ends (lite: 0.49 of the goals before the look-alike, LIF 0.69), and noise is what gets the LIF
walk out of it.

On the circuits after them (2 to 4 seeds each): L77's two doors solved with their goal on every seed, and nothing
solved without what is seen to bar or without the goal kept, as in LIF. L83 solves every puzzle, writes its rule after
two successes and opens the third door with no search, and not without its rule part. L93 and L101 as in LIF: the
rules found and told read back (`gate_rule`, `hatch_rule` 1.00), the third episode in six walks and no coin; L101
without its sentence kept finds the hatch's rule by trying (eight walks, then six); L93 without credit solves only its
first episode, and nothing without its setting aside (LIF: half of the first). L99 and L100, whose world has its own
clock, are lost (pass 0.00 to 0.12): their timing is rates and depression, which lite does not have.

Two rules came from these (2026-12-15). `x & tonic` compiles to `x` vetoed by a NOT of the tonic input, a NOT the
tonic both drives and inhibits more: never on in LIF, and lite turned it on until a NOT was shut by the tonic too when
it inhibits more than it drives (every rule written on the door's kind in lib/kinds/kind_rules was lost). A gate's output
drives its targets at its source's rate: L83's call (`choose`, 100 Hz, through a gate onto `kind_id`) passes a floor
that the same weight at 47 Hz does not, and without it nothing answered the call (L83's third door, and in L101 a key
held lost, so `rule_fails` held the hatch's rule unwritten). A floor (the tonic input under a population) is passed by
an excitation as strong as it (a kind resembled onto its identity, five units of an identity in L83's `answers`);
floors were tuned at the rates of their sources, so a source whose rate lite does not know can still be wrong here.
The run's page draws a lite run as it draws a run on the GPU (`page L83 --lite`, `view --lite`; `..._lite.html`,
kept under its own key): the blueprint's activity, the rates by line, the replay of the world, each population on
firing at 200 Hz (a spike a step), off silent. Its summary line says that it ran as logic.

Speed. Each condition is compiled once, for the table's fingerprints and the run (`build.compiled`). The rules of a
step run in Cython (`sim/_lite_step.pyx`: each population's own rule, the competitions, the levels, the bound
synapses), built at the first step by pyximport with the compiler Brian2 uses: from PowerShell, where MSVC is found
(once built, `~/.pyxbld` serves it from any shell); without a compiler the same rules run in NumPy (`LITE_NUMPY=1`
asks for them), with the same toggles step for step (a test). L83 (13,800 populations, 5,900 bound synapses, 20,000
steps a seed): 4 seeds of its three conditions in 81 s with Cython, 162 s with NumPy (about 5 s a seed in the steps,
against 11; 28 s a seed before both changes). L62: about 0.1 s a seed.

What it does not model: rates (a gate that leaks a fast source, a latch grown from its noise, a NOT a weak input does
not silence), noise, the depression that times a phase (`RING_MS`: 4 mV about 100 ms, 16 about 200), weights by a
matrix (the eye of L82: lite runs what comes after the pixels, not the pixels). Its constants (`THETA`, `KAPPA`,
`GN`, `CHARGE`, `SETTLE`) were set on the playground, L62, L65, L66.3, L83 and L101, not tuned per experiment. Never a result
to report: a row of a lite run says so in its header (`as logic (--lite: a check, not a result)`).

## A circuit run as its gates (`--gates`, `proto.lif.sim.gates`)

    .venv\Scripts\python -m proto.lif.lang run L83 --gates               # every seed and condition, as its gates, on the CPU
    .venv\Scripts\python -m proto.lif.lang gates L62 --only "^unit_"     # the circuit as boolean equations
    .venv\Scripts\python -m proto.lif.lang timeline L66.3 --gates --window 2500:5000
    .venv\Scripts\python -m proto.lif.lang page L83 --gates --main          # the run's page, as its gates (`..._gates.html`); view.pyw: Run on

The logic of the circuit read off its wiring (Mathias, 2026-12-17): one node per operator, not per population. The
populations a motif adds to make an operator out of neurons are folded back into it: a gate `a while b` (its source
excited, a hold that the opener inhibits, the hold inhibiting the gate) is the node `a & b`, the double negation read
as a clause; a conjunction `a & b` (its source vetoed by a NOT of `b`) is `a & b` too; a NOT is `tonic & !any(xs)`; an
OR whose inputs each pass its threshold and its floor alone is `any(xs)`, the weights read once and dropped. What the
weights still decide stays a threshold gate, its sum against its threshold (a decode, `atleast n`, inputs that need
each other: in L83, 152 of 7,062 gates and ORs). A state is a set-reset flip-flop, a bound synapse (`<~`) a one-bit
cell, `w <- (w & !clear) | (src & tgt & gate)`, adding its weight to its target while `w & src` (writing, a write
gated by surprise and an erasure are this one rule, with what gates and clears it); a slow projection is a timer, on
once its source has been on long enough. Registers, selectors and rings keep `--lite`'s rules. `gates FOLDER` prints
the nodes as equations: `unit_0_3_w0 = recruited_0 & feature_3`, `feature_4 = any(object_1, object_4, ...)`.

The run is event by event, whole in compiled code (`sim/_gates_kernel.pyx`, built by pyximport as `--lite`'s rules):
a step reads the values of the step before and evaluates only the nodes whose inputs changed; nothing moving, it jumps
to the next event. Timing is kept: a step is 10 ms and a folded clause changes a step after what it reads, as the hold
it replaces did. Without that delay L83 fails: a read answers in the one step between the end of a write and the end
of what it reads, which a gate a step faster closes (a race of the circuit, which LIF's slower gates leave open).

A step of 10 ms (2026-12-18; 5 ms before, as `--lite`'s, `GATES_DT=5` to have it back): a node on fires once a step,
100 Hz, the rate of a LIF population on, and a slow projection gathers at that rate. At 5 ms every stage ran about
twice as fast as on the GPU and lost the races a protocol's world sets against the network: L123's next supposition
was refuted by the world's `shut` on the last (200 ms), every need lost. At 10 ms L123 gives 34 questions of 34 on
two seeds, its needs met in 3.2, 6.6 and 8.9 s (GPU 3.4, 7.0, 9.6), and G01 (L77) has the GPU's times: a question
850 ms (1048), a wave 17.7 s (17.5), a puzzle 126 s (128); L62, L66.3, L83, L101, L103, L119 to L122 give the rows
they gave. Not modelled yet: a strong slow projection (w 0.7 to 0.8, `lib/agent/needs_suppose`'s POSE, "some 250 ms") fires
here in some 60 ms, so L124 to L129 end a look before their protocol waits for it ("a look did not end"); a floor of
250 ms on every slow projection fixes the looks but breaks L65's and L66.3's walks (their `next` timers): a timer's
time against its weight, read on the GPU, is owed.

A selector with no loop of its own (`w_self: 0`, L122's `called`) was held on as if it had one, by `--lite` and here
(fixed 2026-12-18: a loop of no weight is none): every relation pattern was read as the first way's, and L122's
`taken` lost 10 questions of 11 as its gates; now 11 of 11.

Against `--lite` (2026-12-17, 2 seeds of every condition, the same rows on every job): playground, L62 (x5.6),
L66.3, L77 (x5.3), L83 (x10), L101 (x10), L119 (x6), L122 (x4.7), L124 (x6.4). The simulation itself is about 50 times faster (L83: 0.09 s a
seed in the steps, against about 5); what is left is the protocol (its waits and reads, in Python) and building the
nodes (about 0.3 s a condition).

Rates. Nothing is a rate during the run: an input whose role declares a rate (`circuit.params`, `choose : rate=100`)
weighs on its targets by it, twice an input at 47 Hz, and a gate relaying it as it does, weights fixed when the gates
are built (`GATES_RATES=declared`, the default; `gates FOLDER` shows them in the sums). With that, L83 and L101 give
`--lite`'s rows (2026-12-17). `GATES_RATES=none` makes every source weigh as one: L62, L77 and L122 still give the
same rows, their logic alone does what they do; L83 and L101 do not, since their call (`choose`, through a gate)
passes the floor of the kinds' identities only at its weight (L83: the rule written but the third door not opened;
L101: 8 walks for the later doors against 6, a coin taken, the hatch's rule not found without its sentence kept;
`tests/test_gates.py`). `GATES_RATES=run` takes the rate an input is set at as the run goes, as `--lite` (a
protocol's `at` drive too).

Never a result to report, as `--lite`. A change of a rule of `--lite` goes into the kernel too (`docs/tech_debt.md`).

Gate experiments (`experiments/gate/gNN_<slug>/`, ids G01 on, `experiments/gate/README.md`): circuits developed only
as their gates. Every tool runs them so whatever it is asked (`run`, `timeline`, `view`, `page`, `replay`, `diff`,
`tune`; `--gpu`, `--lite` and Brian2 left aside: `ids.gate_only`), their table headed `as its gates (a gate
experiment)`, their pages in `results/traces/gate/`. Which circuits run as their gates (2026-12-18, one or two seeds
each): L77 (all 14 questions, 20 s for 2 seeds and 3 conditions), L66.3, L101, L103 (two agents, 45 s), L119 to
L123 give their rows; L104 and L105 (signs agreed, heard) give part of them; L124 to L129 lose their needs at the
end of a look (a strong slow timer, above), and L125 on cannot see (the eye's pixels are rates). G01 is L77 copied,
the base of the pushing puzzles.

## Reading a network without its names (`proto.lif.decode`)

    python -m proto.lif.decode recruited --seeds 0:3 --only "load 18"   # S03's tokens and facts, from its synapses
    python -m proto.lif.decode wired --seeds 0:3                        # L62's, from its wiring and its state

`docs/design/decoder.md` says what each reader is given and how far it was tried. On another network with S03's store:
`record.record(folder, condition, seeds, writes=...)`, then `written.read_synapses(hidden)`. About 1.5 min for a condition of 12
seeds at 6 to 18 things, 4 at 48, and 1 min a seed for `wired`; up to 7 GB.

## Waiting for a long run

`proto.jobs` starts a run that outlives the Claude session, and wakes the session when the run ends:

    .venv\Scripts\python -m proto.jobs start L101 --out results/l101_rule_told_gpu.txt --env L101_N=12 -- python -m proto.lif.lang run L101 --gpu --save results/l101_rule_told_gpu.json
    .venv\Scripts\python -m proto.jobs start L102 --after L101 -- python -m proto.lif.lang run L102 --gpu
    .venv\Scripts\python -m proto.jobs wait L101        # as a background command of the session
    .venv\Scripts\python -m proto.jobs status

- `start` runs the command detached and hidden. `--after` starts it when another job has ended, well or not, so one
  that fails does not leave the GPU idle. States, errors and outputs without `--out` are in `results/scratch/jobs/`.
- **A job is stopped by its own watch when it and all it started hold more than its ceiling**: 12 GB, or `--ram GB` (private memory, looked at every 5 s). It says so in its errors; the most it held is in `status` and `wait`.
  - A lower `--ram` leaves room beside it: a job starts only when its ceiling and those of the jobs running stay under 12 GB together (20 from 1:00 to 12:00), and is `queued` until then. Two jobs left at 12 follow each other. The sum is not brought down at noon: give jobs that may run past it ceilings that hold in 12 together.
  - A higher one, up to 20, is taken at night only, from 1:00 to 12:00 local, or before with `--asleep` once Mathias has said he is going to sleep. It ends at the next 12:00: from then on the ceiling is 12, and a job over it is stopped. Plan a night job to end before.
  - A run on Brian2 that waits on the network (`live`) read every spike since its start again at each step of 50 ms, until 2026-12-26: its time grew as the square of its length, and its memory with it. The spikes are now taken as they come (`Bench.take_spikes`), the reads identical.
    A life of S06's bench (some 2,000 neurons), four processes at once: 39 acts in 244 s before and 228 s now, 120 acts in 806 s and 0.49 GB before, 645 s and 0.24 GB now, 5.4 s an act at both lengths. Time a long piece at two lengths before multiplying. How much many processes slow each other is not measured apart.
    Keep NumPy to one thread in each (`OPENBLAS_NUM_THREADS=1`): 0.2 GB reserved in place of 0.9.
  - Such a run keeps, since 2027-01-02, the spikes of the populations its protocol reads only (`Bench.watch`), as the GPU does; `--record-all` keeps every one. At 53,000 neurons every population's spikes take
    some 8.5 MB a simulated second: S18's check, four lives of 400 s, was stopped for its memory. The 410 populations of 2,347 that its protocol reads take 1.5 MB a second: some 1.2 GB for such a life, for 4.4.
    Checked on the first 20 s of it played both ways: the same 3.6 million spikes, the same weights.
  - At any hour a job over 12 GB is stopped if the machine has less than 3 GB free.
  - Only the jobs of the same checkout are seen (`results/scratch/jobs/` of each worktree), and none started without `proto.jobs`: for the others there is only the 3 GB floor.
- The memory of a run is
  estimated before its launch, as its time is, from a piece measured. It is mostly the spikes kept on the host: 4 bytes each, over the whole run. Measured: 5.2 GB at most for 32 lives of S06's bench run together
  (some 900 neurons kept a life, up to 900 acts each); 18 GB for one life at a time of S07's agent with all its 264,354 neurons kept.
- `wait` exits, which is what wakes the session, when one of its jobs is done (exit code 0), has failed or was killed
  (1; a job cut by a restart of the PC is "lost", found by its lock), or after 40 minutes with all still running (3).
  In that last case the session starts the same wait again before ending its turn.

Why the 40 minutes: the desktop app closes a session left silent for about an hour, and its background commands with
it. In the transcripts of 12 to 14 December 2026, waits with up to 56 minutes of silence were heard of, and the seven with 63
minutes or more were reported as stopped only when the user next wrote. On the night of the 14th this left the GPU idle
from 6:12 to 13:34. A turn every 40 minutes keeps the session open: on the 14th, a
job of 100 minutes with nobody writing woke its session at 40 and 80 minutes, then when it ended.

What it does not cover: the app closed, the PC restarted or offline, or a usage limit reached. The queued jobs then go
on if the PC does, and the thread learns of them at its next message. A job on Brian2 is compiled like any other run.

## A rented GPU (`proto.remote`)

`python -m proto.remote run` rents a machine at Lium.io, sends the code, runs a command there, prints what it prints,
brings `results/` back and removes the machine:

    .venv\Scripts\python -m proto.remote machines                     # what is free, the cheapest first (--gpu RTX4090)
    .venv\Scripts\python -m proto.jobs start NAME --ram 3 --out results/FILE.txt -- '.venv\Scripts\python' -m proto.remote run --hours 2 --env K=V -- python -m proto.lif.lang run FOLDER --gpu
    .venv\Scripts\python -m proto.remote attach 2ec34a44              # a run whose follower was stopped here: it goes on alone there; this follows it to its end
    .venv\Scripts\python -m proto.remote pods                         # what is rented now, and what is left on the account

- **Billing stops by itself.** `--hours` is given to Lium with the renting: the machine is removed then even if this PC
  is off, and what it had not sent back is lost (`results/` comes back every 5 minutes). Give about twice the time
  expected. If the command fails here, the machine is removed at once. A job killed by `proto.jobs` (or by hand) removes
  nothing: look at `pods`, then `.venv-lium\Scripts\lium rm POD -y`.
- **A refused connection is not the end of a run.** The command goes on alone on its machine, so the follower asks
  again for 10 minutes (`PATIENCE`), then gives up and removes the machine; `--hours` still ends it whatever happens
  here. Before 2026-12-31 it gave up after four tries in under a minute or so: two runs were lost at 22 minutes,
  both on machine `1663953b` (US, 63 GB), which refused our key from the 21st minute of each pod, for a reason we have
  not found: the same machine had let runs of 23 to 53 minutes end earlier that day. A machine where a run is given up so
  is not rented again: `results/scratch/remote_refused.txt`, on this PC only, one a line; take the line out to let it in. `run --avoid ID` (the start of the id
  is enough) leaves one out for once, and `machines` shows the ids and which are left out.
- **The money.** No machine is rented that could bring the day over $2 (UTC day; `DAILY`, Mathias, 2026-12-30), by Lium's
  own ledger, every thread's machines counted to the end of their `--hours`; nor one the balance would not pay to its
  end. A thread that reads `LOW BALANCE` in a run's errors or in `pods` (under $3 left for new machines) tells Mathias.
  At a balance of 0 Lium stops the machines 2 minutes later and keeps `/root` 24 hours: the run is lost.
- **A faulty machine.** Lium writes "A GPU stopped responding" when its check finds a hardware fault on the node. On the
  first night one machine had it at each of its three rentals, the seven others never. The two runs it touched
  that could be compared gave the numbers of a sound card: the first trial (S10.1 and S10.4) those of the RTX 4070 in
  every field, a second S10.4 those of another 3090 as far as both went (4 seeds, 6 needs). `run` no longer rents a machine so
  reported, and says `GPU FAULT` at the end of a run where it came: play a few of its seeds again elsewhere.
- **One large batch, on one machine.** Give a run all its conditions and seeds at once, not a machine each: `--gpu`
  there makes batches of 1 million neurons (`remote.BATCH_NEURONS`; 400,000 here), about 31 copies of S10.4: what holds
  in a machine of 30 GB. More (`--gpu 64`) needs `--ram 60`. Two
  processes on one card are slower than one batch. Nothing comes back before a batch ends.
- The machine is a third party's: only `src/`, `experiments/`, `pyproject.toml`, `README.md` and the commit's number go
  there, from the working tree (files not committed included, those git ignores not). No repository, docs, results or key.
- Setup, once: `lium.io` installed in `.venv-lium`, the login of `lium init` (kept in the home folder), an SSH key of
  its own without a password, `~/.ssh/lium_ed25519`.

**Measured on 2026-12-30: an RTX 3090 (24 GB, $0.16 an hour) against the RTX 4070 Laptop.** Every measure and every
question of the runs below is the same on both, seed by seed; the circuits' fingerprints too.

| Run | RTX 4070 Laptop | RTX 3090 |
|---|---:|---:|
| S10.1's report (9 commands, 12 or 6 seeds each) | 3 min 40 s | 4 min 07 s |
| S10.4, 4 seeds of one condition | 26 min 42 s | 29 min 48 s |
| L65 (201k neurons), per copy and step: 1, 2, 4, 8 copies | 22.6, 23.2, 30.9, 55 µs | 30.2, 29.5, 26.5, 24.5 µs |

The 4070's L65 figures are those above ("Report runs made faster", "The inputs read only where a synapse reached"),
not taken back to back. So at the batches used on the 4070, a 3090 is no faster. **It is when its batch is large**: a step
of 64 copies takes three times one of 4. S10.4 (32k neurons a copy), the first seconds
of the run, one batch:

| Copies | µs a step | µs a copy and step | Memory of the card |
|---:|---:|---:|---:|
| 4 | 54 | 13.5 | 1.1 GB |
| 16 | 90 | 5.6 | 4.0 GB |
| 32 | 116 | 3.6 | 6.1 GB |
| 64 | 170 | 2.7 | 17.5 GB |

A whole run (6 needs a life) took 1055 s with 4 seeds, 1903 s with 32 and 3143 s with 64: 264, 59 and 49 s a seed, so 4.4
and 5.4 times the work an hour, some 85, 380 and 460 lives a dollar (at $0.16 an hour). The seeds two runs share are the
same in both. 32 copies held 14 GB of the host's memory, 64 held 30, and lives of more needs hold more: with 64
copies ask for `--ram 60`. A batch of 36 was once killed 35 s after its start (code 137) on a machine listed at 63 GB; the
same batch built on another in 21 GB at most, so the memory a machine allows can be less than what is listed (not confirmed).
**The memory of the building is what limits a batch**: 0.3 to 0.6 GB a copy for the circuits with a recruited store
(S10.4: 36 copies 21 GB; 96 copies of S10.3 were killed at 55 GB). Two processes of 32 copies gave 4.25 µs
a copy and step, one of 32 alone 3.6. The same batches have not been timed on the 4070 (8 GB). Installing takes 1 to 4 minutes a machine, by its connection. No faster card (RTX 4090, 5080) has been tried.
On Linux the tests pass but for the six that read `docs/` or a file not committed.

## Sleep during a run

On Windows, `Experiment.results` (every run, Brian2 or the GPU) and each task of the suite keep the computer from
sleeping while they run (`proto.awake`, `SetThreadExecutionState`). The request belongs to the process and ends
with the run, killed or not: no power setting is changed, and the screen may still turn off. A run started from
code older than this is not covered.

For anything else (a script that does not go through `Experiment`, older code, a whole night),
`scripts\keep_awake.ps1` holds the same request from PowerShell: by default while any python process runs,
`-Forever` until `-Stop`, `-Id` for given processes, `-Background` in a hidden window, `-Display` to keep the screen
on too. `-Status` shows the power plan's sleep timeout; `-SleepAfter N` changes it (the one option that does), for
instance to undo an earlier `powercfg /change standby-timeout-ac 0`. Where the execution policy blocks `.ps1` files,
`scripts\keep_awake.cmd` runs it with `-ExecutionPolicy Bypass` (no setting changed) and passes its arguments on;
with none, as on a double-click, it starts `-Background`.

## The suite (`proto.lif.suite`)

A small fixed set of tasks, run on a circuit of the search (L39 on) with its lesions, so that a fix that breaks
another is seen at once (roadmap, item 1). The circuit is an experiment's `EXPERIMENT`, run as it stands on the
report seeds, on its `SUITE_CONDITIONS` if it has them (L49: "pulsed", "no facilitation", "L45", the margins left
out), else on all its conditions:

    .venv\Scripts\python -m proto.lif.suite l45_lif_amplified_steps --gpu 10
    .venv\Scripts\python -m proto.lif.suite l49_lif_pulsed_registers --gpu 10 --against l45_lif_amplified_steps:amplified

| Task | What it runs |
|---|---|
| as tuned | L42's facts (6 objects in facts, 2 relations), the paths of two steps between them: L46's first task |
| mirror | the same draws with every fact stored reversed ("B r A" for "A r B", `L30_REVERSED=1`): the question A to C of "as tuned", linked by (r1, r2), is here C to A, linked by (r2, r1) |
| more objects, more relations | L46's other two tasks (9 objects; 3 relations and nine programs), by `--tasks` only: hours each |
| three steps | the pairs at a distance of exactly three (`SUITE_STEPS=3`, read by the circuit's questions); run only on a circuit whose `PATH_STEPS` is 3 or more (L50 on); for L39 to L49 the suite prints that the programs are wired for two |

"as tuned" and "mirror" run by default. Each task prints the experiment's measures and `none` (the linked
questions per seed that end on nothing; the unlinked questions are the measure `unlinked`). Systematicity comes
from the two tasks paired question by question: the paths found in the mirror less those found as tuned (paired by
seed), and `agree`, the share of linked questions found in both or missed in both, beside `chance`, the agreement
of independent outcomes with the same shares: a circuit whose misses depend on the order of the roles agrees no
more than chance. The questions are all on pairs never stored together, as in the search.

Each task runs in a process of its own (the facts' sizes are read when L30's module is imported). A run is saved in
`results/suite/<experiment>.json`, merged with an earlier run on the same seeds; `--against <experiment>[:<condition>]`
prints each condition's paths found against a saved run, paired by seed (a seed's draws are the same whatever the
circuit), and the linked questions found there and lost here, or gained. `--only`, `--seeds` (n, or `tuning`) and
`--tasks` cut a run down. Chains (L35, L36) are another circuit's task; they join the suite with "one step
repeated", when the search's circuit can run them.

## The motifs on a GPU

`proto.lif.sim.gpu.GpuBench` runs the circuits of `proto.lif.motifs` on an NVIDIA GPU, with the methods of
`motifs.Bench` the experiments call. Brian2 stays the reference; the GPU simulator is written for the motifs
alone (one neuron, plain, depressing, facilitating, plastic and bound synapses), and does each step as Brian2 does it
(see the module's docstring). It draws the same synapses as `Bench` for the same seed; only the noise differs. It
computes in single precision, and sums the inputs of a step in fixed point, so that a run is reproducible to
the bit.

**Bound synapses** (`motifs.bind`, written `x <~ y when g cleared by c` in a circuit: `docs/netlang.md`) are the one
rule with three factors: a synapse at 0 until its two ends (two spikes each) and a neuron of a third population fire within 20 ms, then
at its full weight until a spike of a fourth clears it. On the GPU they are a group of their own in the kernel of
the presynaptic spikes (compiled in only when a circuit has some: the circuits without are bit-identical to what
they were, checked by hashing spikes and state on three of them); in Brian2 the third and fourth populations stamp
a time on each synapse through synapses onto synapses. `tests/test_gpu.py` checks, without noise, that both give
the same weights and the same spikes. Not checked statistically on a circuit yet (`docs/tech_debt.md`).

**The batch's size (profiled after L49).** Copies run together share the step, so a batch is faster per copy
up to a point, then slower. On L45's circuit (18.8k neurons a copy; 20 s of a seed's schedule, `L45`'s first),
per copy and step: 24 µs alone, 5.4 with 5 copies, 3.8 with 10 and with 15, 4.9 with 20, 7.2 with 25, 9.8 with
30, 10.7 with 40. Below 10 copies the launches from Python bound the step (three kernels of about 7 µs each to
launch). Above 15, the neurons' state (about 100 bytes a neuron read or written each step: potential,
conductances, the inputs in fixed point, the noise's keys) no longer fits the GPU's L2 cache (32 MB on the RTX
4070 Laptop), and the neurons' kernel runs at the speed of the device's memory: 17 µs a step with 10 copies,
347 µs with 40. So batches of 10 to 15 copies of a circuit of this size are best (`{name}_GPU=10`): end to end,
L49's two conditions on 20 seeds took 21.5 min in batches of 10 against 45.5 in batches of 40, with the same table
to the bit, since a copy's run does not depend on its batch. For another circuit, aim at about 200 to 300k
neurons a batch. The synaptic kernels' warps (256 to 2048) change nothing. On L52b's circuit (27.2k neurons a copy;
`python -m proto.lif.sim.profile_gpu l52b_lif_selected_storage_walk --copies 8`, which times each kernel with CUDA
events, no profiler needed): per copy and step 5.6 µs with 4 copies, 4.6 with 8, 8.2 with 16, the neurons' kernel
18 µs a step at 217k neurons and 98 at 435k while the synapses' grow 1.4 times; recording every population instead
of the 24 read costs 3 % of the step, but 17 times the spikes.
Since e8094e5 a neuron's drive and noise keys are read from a table per population (2 bytes a neuron instead of
16), the same runs to the bit: back to back at 8 copies 56.4 µs a step against 58.4 before, and per copy 7.0 µs
with 8, 10, 12 and 16 copies alike (16 copies 110.7 µs a step, 131.4 before). That evening the GPU ran the same
code half as fast as in the afternoon (the neurons' kernel 33 µs at 8 copies against 18; on mains, high
performance, other programs open): compare timings only back to back.

**The inputs read only where a synapse reached (after L65).** L65's report (160 copies of 201k neurons, 49 s
simulated each, `--gpu 8`) took about 3 h. Profiled (`python -m proto.lif.sim.profile_gpu experiments/lif/08_tokens/l65_tour_walk
--copies 8`, which takes a folder written as text too): 1.6M neurons a batch, 804 µs a step, 90 % of it the
neurons' kernel, bound by the device's memory. Most of what it moved were the inputs in fixed point (three 8-byte
counters a neuron, read and zeroed every step), though in a step only a few neurons in a hundred get any. Now the
synapses' kernel marks the neurons it reaches (a byte each, `touched`), and the neurons' kernel reads and clears the
inputs of those alone; the conductances are written only when a step changes them (a silent neuron's decay to a
value the step leaves as it is). About 27 bytes a neuron a step instead of about 86. The sum is written as one fused
multiply-add, as the compiler fused it before: written as a product then a sum, it rounded twice and one conductance
in a million came out one unit in the last place off. The same run to the bit: every spike and the final state of
4 copies of L65 over 4 s (two conditions, two seeds) hash the same as before, the GPU's tests and the motifs' tests
(`PROTO_GPU=1`) pass, and L65 on 4 tuning seeds gives the same reads seed by seed. Each condition's circuit is now
also made once per run (`Experiment.run_gpu`), not once per copy: compiling L65's text takes 8.8 s, more than a copy's
synapses (0.6 s).

Per copy and step on L65 (5 s of its schedule, back to back): 25.6 µs alone, 23.5 with 2 copies, 25.8 with 3, 29.7
with 4, 43 with 6, 55 with 8 (before: 100 at 8). The state of about 400k neurons still fits the L2 cache; past it,
memory bounds the step again. So run copies of 200k neurons two at a time (`--gpu 2`): L65 on 4 tuning seeds took
1 min 20 s against 4 min 17 s before (`--gpu 4`), with the same table; the report should take about 35 min instead
of 3 h. The rule of thumb above, about 200 to 300k neurons a batch, now reaches about 400k.

**Report runs made faster (after L67).** L65 run again on `lib/map/map` (365k neurons a copy, 160 jobs, `--gpu 4`) took
3 h 26 min. Five changes, each giving the same runs to the bit:

- *Batches sized by the circuit.* `--gpu` without a number (`{name}_GPU=auto`) takes as many copies as hold in about
  400k neurons (`experiment.BATCH_NEURONS`), down to one: `--gpu 1` still means every job as one network. Per copy and
  step, L65 (201k neurons): 22.6 µs alone, 23.2 with 2 copies, 30.9 with 4; a copy of 365k neurons alone, 42 µs, where
  the run at 4 copies came to about 150 a copy.
- *Text circuits compiled in seconds.* `Net` added each motif with `Circuit.__add__`, which copies every population and
  counts every name: quadratic, 30 s a condition for L65 on `lib/map/map` (17,800 populations), and a run compiled each
  condition twice (its fingerprint, its batches). Now lists and a set of names, about 4 s, the same fingerprints, and
  one compile a condition a run (`Experiment.main` hands the circuits made to `run_gpu`).
- *A copy that has ended is frozen* in a batch that waits on the network (`_Copy.freeze`, `live.FREEZE`): its neurons
  are skipped. L66.1 on 4 seeds, `--gpu 2`: 49 s to 44, the same reads.
- *An agent that only waits is at rest* in a run of several (`rest "b"`, `rouse "b"` in the protocol; `_Copy.rest`):
  its populations are flagged as a copy that has ended is, so its neurons are not computed, and roused it goes on from
  the state it was left in (the inputs of its last spikes are kept aside and given back; what the other sent it
  meanwhile is dropped). Not the same run to the bit: the noise and the decays of the agent at rest stop with it.
  Measured on 2 report seeds, one condition, every agent computed (`PROTO_NO_REST=1`) against the rests: L102 "said"
  18 min 02 to 10 min 22 (8 min 52 run again), L103 "answered" 12 min 14 to 7 min 38 (other runs shared the processor, not the GPU), about
  1.7 times and 1.6 times faster. The reports on twelve report seeds with the rests
  (`results/l102_rule_said_rest_gpu.txt`, `results/l103_places_asked_rest_gpu.txt`) against the ones without: every
  measure of L102 the same to the last digit; L103 the same but the time of an exchange, 4423.96 +- 4.20 ms against
  4422.92 +- 4.31 (one tick on one exchange). L104 to L108 have no stretch to rest in: the speaker's sign has to go
  on firing while the listener hears it, and both hear the success.
- *The magnesium block's exponential skipped* for a neuron with no slow input (its value then multiplies 0): 5 % of a
  step on L65, every spike and the final state of L62, L64 and L65 hashing the same.
- *Fewer copies of the spikes to the host* under a fixed schedule: when the device's record fills and at the end, not
  between every two events (each copy keeps a bound per neuron: 42 stretches became 14 on 10 s of L65).

End to end, L67.1 on 4 seeds, one condition (381k neurons, a protocol that waits): 481 s before with `--gpu 4`, 165 s
now with `--gpu`, the same reads seed by seed. The host's memory goes with the batch: it is the spikes of every
population over the windows recorded, kept until the batch is measured, 12.7 GB at 4 copies and 3.1 GB at one (L65's
run at 4 copies held 10.8 GB). A protocol's `extra` conditions (`docs/netlang.md`) are left out of a run: L65's report
is 120 jobs, not 160.

*Only the populations a protocol may read are recorded* on the GPU (`Experiment.reads`, from
`runner.protocol.referenced`): those its text names, in a read, a wait, an expectation, a `watch`, a cause of the
triage or anywhere else (its inputs too), a stem standing for its populations (`answer` for `answer_0`...), a pattern
or an f-string for those it matches, and any word of a text that is a population's name (a cause's condition is text).
L67.1: 759 populations of 18,575, 29k neurons of 381k; on 4 seeds the host's memory goes from 3.1 GB to 1.2, the same
reads seed by seed. A name built some other way is not seen: reading it then fails at the measure and says so;
`--record-all` (`{name}_RECORD_ALL=1`) keeps every population. The viewers (`view`, `rates`, `timeline`, `diff`) run
one seed with every spike, as before: a run is reproducible to the bit, so a seed and a window that the triage points
at can be run again with everything recorded (`triage` prints the command under each failed question: `docs/netlang.md`). Not done: ending L67's surveys once their moves are asked (the wave paced by the network, L70).

**CUDA graphs (after L49).** A step is four kernels (the neurons, the two pathways of the synapses, the step's
number advanced on the device, where the kernels read it). Each whole stretch of 500 steps (`FLUSH`, the 50 ms
between two events of a schedule) is replayed from a CUDA graph of them, captured once per network, and the rest
launched one by one (`gpu.GRAPHS`, on by default). The run is the same to the bit: `tests/test_gpu.py` with
graphs and without, and every condition of L26, L33, L37, L45, L48 and L49 on one seed gives the same measures.
The time saved is the launches': with all of an experiment's conditions as one batch, L48 (14 small copies)
7 s → 2 s, L33 (4) 123 → 59 s, L45 (4) 289 → 164 s, L37 (5) 149 → 115 s, L49 (10) 517 → 398 s, L26 (6) 238 →
216 s. The gain shrinks as the batch grows, where the GPU's work fills the step.

**Facilitating synapses (L48).** A facilitating synapse is a depressing one whose share used grows at each
spike (`excite(..., facilitate=...)`); the GPU keeps them with the depressing synapses, a decay of 0 marking those
that only depress, so that a circuit without facilitation runs as before to the bit (the circuit of
`tests/test_gpu.py` with every synapse, 1 s; L45 on seeds 100 to 107). Without noise, the GPU and Brian2 give the
same spikes through them to within 0.15 ms (`tests/test_gpu.py`). On L48's 14 conditions and 40 report seeds,
none of the 57 measures that vary differs from Brian2's by more than two standard errors of the difference, and
39 fall within Brian2's own standard error (68 % expected); the mean difference is +0.17 ± 0.09 of them.

**Draws keyed by name (from L46).** Each projection's synapses come from a generator of its own, keyed by the
run's seed and the projection's name (`motifs.draw`), on both simulators; on the GPU each neuron's noise is keyed
by its population's name and its place in it. A population or projection added or taken away then leaves the rest
of the circuit as it was: L45's "not amplified", L44's circuit with idle gates, gives L44's runs to the bit
(`tests/test_gpu.py`), where before it differed on 65 linked questions of 292. Brian2's noise still comes from one
generator for the whole network, so on Brian2 a change to the circuit still changes the noise. L1 to L45 were run
with one generator for the whole circuit, drawing the projections in order; run again now, they give other
numbers: L44's "held registers" on its 20 seeds gives 0.95 ± 0.02 of the paths, against 0.94 ± 0.02 (+0.008 ±
0.032 paired by seed). Their commits give the runs they report.

**Seeds.** From L46, settings are tuned on `TUNING_SEEDS` (0 to 19) and results reported on `REPORT_SEEDS` (100
to 139), never used for tuning (`proto.lif.config`); a second set, `MORE_REPORT_SEEDS` (140 to 179), is taken by name only
(`docs/methodology.md`).

It needs CuPy:

```
.venv\Scripts\python -m pip install -e .[gpu]
```

Checks so far (RTX 4070 Laptop):
- the motifs' tests pass on it (`PROTO_GPU=1`, in PowerShell `$env:PROTO_GPU = "1"`, then
  `.venv\Scripts\python -m pytest tests/test_motifs.py`), and `tests/test_gpu.py` checks the synapses
  against Brian2's and that a seed gives the same run twice;
- L19's tables on 20 seeds fall within one or two standard errors of Brian2's, every condition (the AND's
  rates and selectivity, the latch's phases, the lesions);
- L26's exploring circuit (11 950 neurons, 2.4 M synapses) runs at 0.28 s per simulated second on one network,
  against 3.2 s with Brian2 (Cython) on one core, at the same mean rate (13.6 against 13.7 Hz).

How the GPU is checked against Brian2, from L45 on:
- **When the GPU simulator changes** (a new kind of neuron, synapse or plasticity), an experiment that uses it is
  run on both over its seeds, and every measure must fall within Brian2's standard errors, as for L19, L25, L26
  and L31.
- **An experiment that only composes the motifs** inherits that check. Seed 0 on Brian2, as done for L32 to L44,
  is no longer run: a seed draws the same synapses on both but not the same noise, and a spiking network soon
  diverges, so one seed compares two draws of the noise. Even idle populations change 65 linked questions of 292
  (L45), as much as the differences seen on seed 0.
  `experiments/lif/08_tokens/crosscheck_seed.py` still compares one job on both, when asked: what the protocol read
  and scored, then the rates of every population, by read and over the run (L84's "seen", seed 0: 16 h 11 on Brian2
  with Cython, 6 min on the GPU). It shows that a circuit does the same thing on both, not that its rates of success
  are the same.
  `experiments/lif/08_tokens/crosscheck_rows.py` compares two files of rows already saved (`run ... --save`), a Brian2
  run on about 8 report seeds against the GPU report's own rows: each measure paired by seed, and each
  condition's gain over the first on both (L104 to L106, 2026-12-15: 55 min, 1 h 44 and 18 min on Brian2).
- **In two cases only** (since 2026-12-04: a result about to be shown to a supervisor or written into the essay, and a
  change of the GPU simulator's dynamics), a statistical check; until then it was every four or five experiments: about 8 seeds of the latest condition and of the one
  before it on Brian2, and the gain paired by seed, with its standard error, against the GPU's on the same seeds.
  The effects of L44 and L45 lift rates just over a threshold, and an effect that holds only on one simulator is
  fragile.
  Done for L43 against L44 (seeds 0 to 7: Brian2's gain +0.022 ± 0.042, the GPU's +0.099 ± 0.041, not
  settled) and for L45 against its lesion (report seeds 100 to 107: +0.037 ± 0.023 against +0.033 ± 0.017, the
  same; about 5 hours on Brian2 for 16 runs four at a time, 12.5 minutes on the GPU), and for L49's "pulsed"
  against L45 (report seeds 100 to 107, after the CUDA graphs: Brian2's gain −0.083 ± 0.031, the GPU's −0.016 ±
  0.010, the difference −0.067 ± 0.036; L45 alone the same on both, +0.013 ± 0.037, so the pulsed registers do
  worse on Brian2; 3 h 20 min on Brian2 for 16 runs at once on 24 cores, 8 minutes on the GPU), and for L53 to L55
  (`experiments/lif/08_tokens/crosscheck.py`, report seeds 100 to 107, two conditions each): L53's tokens over types
  on the repeats, Brian2 +0.812 ± 0.062 against the GPU's +0.906 ± 0.046 (difference −0.094 ± 0.081); L54's tokens
  over no labels, differences −0.063 ± 0.030, +0.042 ± 0.042, +0.042 ± 0.042 on one, two, three steps; L55's token
  step over types, +0.583 on both at the first A (0.000 ± 0.063), 1.000 against 0.958 ± 0.042 at the second; 4, 18
  and 19 min on Brian2 for 16 runs each on 32 cores.
  For L56 to L62 (the same script, two conditions each, report seeds 100 to 107, 26 to 74 min on Brian2 each): five
  differences of the gain within one error, two near two: L56's step over the content step at four steps
  (−0.167 ± 0.089, the content step better on Brian2) and L59's freeing on S3 (−0.125 ± 0.061, the freeing gains
  less on Brian2); L62's path is walked less surely on Brian2 in both its conditions (0.83 against 0.96). For L65
  (tokens over types, report seeds 100 to 107, 187 min on Brian2, Brian2 run first so that the GPU could finish a
  report meanwhile): before −0.146 ± 0.146, past +0.031 ± 0.192, within one error.
  Until then `Experiment.run` kept every spike on Brian2, since a monitor switched inside a run does nothing
  (Brian2 fixes the objects it runs at the start of a run): a run of L45's circuit grew by about 19 MB a minute and
  16 at once did not fit in 32 GB. Since L49's check `Bench.play` takes the "recording" events: it splits its run
  at them (each applied at the next tick, as on the GPU), with its event handling kept across the parts, and
  switches the monitor between them, so that only the windows' spikes are kept, the same spikes as an unsplit run
  (seed 100 of L49, 40 s: 989 570 spikes, against 17.2 M kept by the whole run; `tests/test_motifs.py`), 1.3 GB at
  most a run. `Experiment.run` passes them, except with `watch` (Brian2's one monitor cannot pick populations).

Small circuits leave the GPU idle: L19 takes 173 s on it, one seed after another, against about a minute
for Brian2 on 24 cores.

`proto.lif.sim.gpu.GpuBatch` runs many circuits at once, each with its seed, as one network; a copy gives the run
it gives alone, to the bit (`tests/test_gpu.py`). An experiment then states each run as its events from the
start and reads its measures afterwards. L25 does (`L25_GPU=1`; `L25_GPU=30` for 30 copies at a time): its 6
conditions and 10 seeds as one network of 60 copies (490 000 neurons, 73 M synapses, 1.8 GB on the GPU) take
30.5 minutes against 3 hours 55 with Brian2, and every measure falls within Brian2's standard errors
(`docs/experiments/lif/02_motifs/l25_lif_learned_transitions.md`). L26 does too (`L26_GPU=1`): its 50 explorations as
one network (600 000 neurons, 120 M synapses), then its 60 walks as another, each copy's learned weights
carried over synapse for synapse; 29.8 minutes against 4 hours 54, every measure within Brian2's standard
errors (`docs/experiments/lif/02_motifs/l26_lif_learned_planner.md`). L31 does too (`L31_GPU=1`): its 80 runs as one
network, 5 minutes against 64, every measure within Brian2's standard errors. Its spikes are recorded only
over the windows its answers are read in: recorded throughout, 80 copies of a few thousand neurons over
minutes of simulated time fill tens of GB of memory. L32 was written for both (`L32_GPU=1`): its schedule is
the same events for `Bench.play` and `GpuBatch.play`; its 80 runs take 26 minutes on the GPU. L33 too
(`L33_GPU`): its chains run 10 s each on the network's clock, and only the populations its measures read are
recorded throughout (`copy.watch(names)`, a mask on the neurons whose spikes are kept); 16 minutes. L34 too (`L34_GPU`), 7 minutes; L35 (`L35_GPU`), 13; L36 (`L36_GPU`), 30; L37 (`L37_GPU`), 60; L38 (`L38_GPU`), 6; L39 (`L39_GPU`), 11; L40 (`L40_GPU`), 11; L41 (`L41_GPU`), 24; L42 (`L42_GPU`), 68; L43 (`L43_GPU`), 44; L44 (`L44_GPU`), 64; L45 (`L45_GPU`), 72 for two conditions of 40 seeds. The
other experiments still run on Brian2 only.

