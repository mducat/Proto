# Proto

Computational experiments for the essay *An Architecture for a Cognitive System Built Around a
Workspace of Coherent States* ([docs/essay_v0.0.3.md](docs/essay_v0.0.3.md)).

The essay says to build the workspace first and grow the rest around it (§5.1). This code does that in two
stages. A rate model (e01 to e26) is a minimal automaton of mesh, inhibition, workspace and recorder. A spiking core
(L01 to L109), LIF neurons in Brian2 and a GPU simulator of the same equations, replaces its hand-written rules with
local mechanisms one at a time; since L64 its circuits and protocols are written in a small text language
(`proto.lif.lang`). It has grown from single motifs to networks of a few hundred thousand neurons that store facts
shown once, reason over them under their own control, act in a small world, induce rules from a few successes and,
last, agree on signs with a second network. [docs/synthesis.md](docs/synthesis.md) gives the account. Every result
here is a functional marker, not evidence of experience (§9.3, §9.4).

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
.venv\Scripts\python -m pytest -n auto      # in parallel (pytest-xdist): about 5 min, against 16 in one process
```

```bash
.venv\Scripts\python experiments\rate\e01_workspace.py
```

The spiking core is faster with Microsoft C++ Build Tools installed, from PowerShell or cmd
([docs/tools.md](docs/tools.md)).

## Documentation

| File | What it holds |
|---|---|
| [docs/essay_v0.0.3.md](docs/essay_v0.0.3.md) | The essay: the architecture and its claims C1 to C16 |
| [docs/synthesis.md](docs/synthesis.md) | A short account for a prospective supervisor: the question, results so far, limits, next steps |
| [docs/synthesis_emergent.md](docs/synthesis_emergent.md) | The same for the circuits that learn their wiring (S01 to S07): what came through, what it costs, what is still given |
| [docs/presentation/](docs/presentation/index.html) | A 15-minute tour in French for people new to the project (open `index.html`): eight pages on chosen experiments. `data.py` rewrites its data from the recorded runs, `node check_lif.js` checks its simulator against L19, L20 and L22 |
| [docs/positioning.md](docs/positioning.md) | Where the project stands against the literature, and what it could add |
| [docs/experiments/](docs/experiments/README.md) | The status table, one line per experiment with its main result; then one file per experiment, setup, controls, results and its own limits: `rate/` for the rate model (e01 to e26), `lif/` for the spiking core (L01 on), by family (`01_core` to `17_agent`, each with a README); `gate/` for the gate experiments (G01 on), run only as their gates; `emergent/` for circuits whose operators are not wired (S01 on) |
| [docs/experiments/lif/lif_core.md](docs/experiments/lif/lif_core.md) | How the spiking core is built |
| [docs/limits.md](docs/limits.md) | How much these results show, and known problems |
| [docs/tech_debt.md](docs/tech_debt.md) | Technical debt: shortcuts and known defects in the code, and checks owed |
| [docs/modelling-choices.md](docs/modelling-choices.md) | Choices the essay leaves open, made to get the code running |
| [docs/methodology.md](docs/methodology.md) | How an experiment is carried out, from the question to the pushed result |
| [docs/roadmap.md](docs/roadmap.md) | Where things stand, what was done last and what comes next |
| [docs/tools.md](docs/tools.md) | Running times, the simulators (Brian2, GPU, `--lite`, `--gates`), long runs, and the viewers and pages that show a run |
| [docs/netlang.md](docs/netlang.md) | A quick reference for writing a circuit and its protocol as text (netlang), as new experiments are |
| [docs/design/](docs/design/) | Designs agreed before an experiment was built (tokens, the map, tuning, perception, the text language), and the direction of circuits that emerge (`emergent_circuits.md`) |
| [docs/archive/](docs/archive/) | Documents no longer kept up to date: the essay's previous version, the orders of work followed until L109 |

## Status

One line per experiment, with its main result, in [docs/experiments/README.md](docs/experiments/README.md);
[docs/synthesis.md](docs/synthesis.md) gives the account. By family:

| Family | Experiments | What it asks |
|---|---|---|
| [rate model](docs/experiments/rate/) | e01 to e26 | The workspace, binding, chains, goals, worlds with needs, senses and the residual, attention, roles (20 seeds a condition) |
| [01_core](docs/experiments/lif/01_core/README.md) | L01 to L18 | The spiking workspace, chains, a world with needs: the rate model's results again in spikes |
| [02_motifs](docs/experiments/lif/02_motifs/README.md) | L19 to L26 | Small circuits tested alone and composed, a planner on a grid, its transitions learned |
| [03_facts](docs/experiments/lif/03_facts/README.md) | L27 to L31 | Facts held as roles, stored in one presentation, recalled in chains across relations |
| [04_programs](docs/experiments/lif/04_programs/README.md) | L32 to L37 | Programs of chains run by the network on its own clock, on units recruited by use |
| [05_search](docs/experiments/lif/05_search/README.md) | L38 to L47 | A path between two objects found by trying, guided by a wave; its generalization, margins |
| [06_memory](docs/experiments/lif/06_memory/README.md) | L48 to L49 | Working memory held in the synapses, read by pulses |
| [07_walk](docs/experiments/lif/07_walk/README.md) | L50 to L52 | A path walked one step at a time, the step repeated in place of the programs listed |
| [08_tokens](docs/experiments/lif/08_tokens/README.md) | L53 to L65 | Replicated modules: objects held as tokens in identical modules linked in a direction |
| [09_map](docs/experiments/lif/09_map/README.md) | L66 to L68 | Acting in a world, a map explored and stored, knowledge of other kinds placed on it |
| [10_questions](docs/experiments/lif/10_questions/README.md) | L69 to L75 | Questions of several relations held by the network, conclusions stored, definitions applied |
| [11_puzzles](docs/experiments/lif/11_puzzles/README.md) | L76 to L80 | A goal barred by doors: what is left to do, taken up again; facts found by trying |
| [12_rules](docs/experiments/lif/12_rules/README.md) | L81 to L97 | Kinds deduced from traits, rules on kinds learnt, revised, chained, used while exploring |
| [13_time](docs/experiments/lif/13_time/README.md) | L98 to L100 | Cycles foreseen, a clock of the network's own, when to leave |
| [14_communication](docs/experiments/lif/14_communication/README.md) | L101 on | Two agents: rules told and said, knowledge split, signs agreed, heard, taught, ordered |

## Layout

| Path | Essay | What it holds |
|---|---|---|
| `src/proto/rate/` | §2 to §5, §9.7 | The rate model, whole: its loop, its parameters, goals, senses and attention, role binding, its agent and its pages (`from proto.rate import CognitiveSystem, Config, Stimulus`) |
| `rate/mesh.py` | §2, §9.7 | Units with latent patterns, replicas, links, rate dynamics, Hebbian learning; concepts, conjunction nodes and recall groups |
| `rate/inhibition.py` | §3 | Inhibition with a weight per unit, global or by area |
| `rate/workspace.py` | §5.1, §5.2 | Coherence measure, ignition, broadcast, `CoherentState` |
| `rate/recorder.py` | §5.3 | Log of states and a decaying trace fed back to every unit |
| `rate/channels.py` | §5.2 | The input split into a match with the mesh's prediction and a residual |
| `rate/system.py` | §5.5 | `CognitiveSystem`: one step of the whole loop |
| `rate/config.py` | | Every parameter of the rate model (`lif/config.py` for the spiking core) |
| `rate/senses.py`, `attention.py` | §3, §9.11 | `senses.py`: latent objects made of parts, seen through noisy senses that each see a subspace; `attention.py`: inhibitory weights over the regions of a scene, moved by fixations |
| `rate/goals/` | §4 | `units.py`: goal units outside the mesh, each voicing how well the held content matches it; `deliberation.py`: draft a plan, let goals vote, move trust through inhibitory weights, retry |
| `rate/agent.py` | §4 | An agent in a world of places, whose needs set goal priorities and who walks accepted plans |
| `rate/roles/` | §9.7 | Role binding: `world.py`, facts with a source, a target and a relation (a cycle, a crossed set, a grid's transitions); `learner.py`, the designs, presentations and questions; `conditions.py`, the settings of experiments 18 to 22 |
| `rate/viewers/` | §8, §9.7 | `agent.py`, `agent.html`: record one agent's life and write a page to replay it; `roles.py`, `roles.html`: record the conditions of experiments 18 to 21 on one seed and show what each learned, its answers and their traces |
| `src/proto/worlds/` | §4 | `places.py`: a world of places joined by paths, some holding a resource; the rate agent and the spiking agent both live in it |
| `src/proto/lif/` | §2, §3, §4, §5.1 | The spiking core in Brian2: LIF assemblies, shared inhibition, adaptation, STDP links, end cells, onset transients of inputs, saturating recurrence, associations by the triplet rule, goal units, arousal, replicas, and an agent in a world of places (`agent.py`) |
| `lif/motifs.py` | §9.7, §9.9 | A library of motifs (AND, with depressing synapses as an option, a gate by disinhibition, latch, selector, gated register) and their compositions (a position register, a chooser of the move toward a goal, a value field built from the goal, a wave from the goal that sets pointers, a register and a wave whose transitions are learned), each a fragment of a circuit; each says what its populations are and what part its projections play (`kind`, `role`). The bench that runs one alone is `lif/sim/brian.py` (a few large Brian2 objects, `build_merged`), how synapses are drawn `lif/synapses.py` |
| `lif/net.py`, `net_legacy.py` | §9.7 | `Net`: a circuit of motifs being written, with handles, parts, lesions and the network of several agents; `net_legacy.py` keeps the motifs only the experiments written in Python use (L22 to L61) |
| `lif/sim/gpu.py`, `profile_gpu.py` | §9.9 | The motifs on an NVIDIA GPU (CuPy): `GpuBench`, with `Bench`'s methods, the same synapses and the same step as Brian2, single precision and its own noise; and `GpuBatch`, many seeds and conditions as one network; checked against Brian2 on the motifs' tests, L19, L25 and L26, which run on it in 30 minutes instead of 4 to 5 hours (`docs/tools.md`) |
| `lif/suite.py` | §9.7 | The suite: a fixed set of tasks (L46's, and the facts mirrored for systematicity) run on any circuit of the search with its lesions, saved and compared with another run (`docs/tools.md`) |
| `lif/experiment.py` | | `Experiment`: an experiment's circuit, trials and measures, run on Brian2 or the GPU, its table printed (`docs/tools.md`) |
| `lif/sim/lite.py` | | A circuit run as logic (`--lite`), each population on or off a step, for development: the same outcomes as the LIF runs on L62 to L101 except the clocks (`docs/tools.md`) |
| `lif/sim/gates.py` | | The same circuit as its gates (`--gates`, `gates FOLDER`): one node per operator, the motifs' double negations folded, bound synapses as one-bit cells, run event by event in compiled code; the rows of `--lite`, 5 to 10 times faster (`docs/tools.md`) |
| `src/proto/jobs.py` | | Long runs started detached and waited on (`python -m proto.jobs start`, `wait`, `status`) |
| `lif/circuit.py` | §4 | The spiking network described as data (populations and projections, with no control flow), and lesions; `python -m proto.lif` prints it; `fingerprint` hashes a circuit, printed under every experiment's header. A projection of motifs says what its synapses do as data (`Synapse`), from which Brian2's code is written and which the GPU and `--lite` read |
| `lif/lang/` | §9.7 | Circuits written as logic (`a & b`, `!x`, `any(...)`, states written into, patterns, modules as functions), in Python or as text (`circuit.net`, `.consts`, `.params` with values by role, and `circuit.protocol` for the trials and measures, run by `python -m proto.lif.lang run FOLDER`, tuned by `python -m proto.lif.lang tune FOLDER` (`docs/design/tuning.md`), and shown as a page by `python -m proto.lif.lang view FOLDER`; a playground in `experiments/playground/`; libraries in `experiments/lib/`, standing alone, the only folders an experiment `use`s (`use "lib/map/bound_links"`); L62's in `08_tokens/l62_bound_links/`, the same network as its Python by `circuit.shape`), each construct with one fixed expansion (`python -m proto.lif.lang FOLDER` prints the equations, `--sources` the populations each line made); each operator's regime tested alone (quick reference `docs/netlang.md`; `docs/tools.md`, `docs/design/network_dsl.md`); syntax highlighting for PyCharm and VS Code in `editors/proto-dsl/` |
| `lif/view/` | §8 | The agent viewer for the spiking agent (`viewer.py`, `viewer.html`), with spikes, voices, a neuron's variables and learned weights; circuits drawn as blueprints (`blueprint.py` and its page); `motifs/`, `motifs.html` (`python -m proto.lif.view.motifs`): replay the motifs of L19 to L32 (L25 and L26 on the GPU with `--gpu`) with a lesion each (the gate by disinhibition beside the AND it replaces), the rate of every population over time, the position register's walk, with ANDs and with gates, the move chooser's walk toward a goal, its walk around walls guided by a wave, the register's transitions learned by exploring (a pair as it learns, the map learned on the grid), then walked on, and the planner's wave links learned in the same exploration, then a walk planned on them with its pointers, facts held as roles, a fact and its reverse, six facts learned once and asked by a filler, recalls chained on them, facts of two relations bound by conjunctions, chains across relations, and their program run by the network |
| `lif/perception/` | §3 | What the spiking core sees: `glyphs.py`, things drawn as pixels; `eye.py`, the eye of L82 that turns them into input rates (`docs/design/perception.md`) |
| `src/proto/report.py` | | Means with standard errors, for the experiments' tables |
| `src/proto/parallel.py` | | `parallel_map` over seeds, and the request for fast cores on Windows |
| `experiments/` | | Numbered, runnable experiments: `rate/` (e01 to e26) and `lif/` (L01 on), in a folder per family as their docs; `gate/` (G01 on), circuits developed and run only as their gates (`proto.lif.sim.gates`, on the CPU, in seconds); `emergent/` (S01 on), circuits whose operators are not wired; `lib/`, the text libraries experiments `use` (`lib/CATALOGUE.md`); `bench/`, benches of single parts; `playground/` |
| `src/proto/experiments.py` | | The families of the spiking core's experiments; `on_path()` lets an experiment import an earlier one by name, from any family |
| `results/` | | Their figures, and pages written by the viewer (`traces/`) |
| `docs/` | | The essay, and the documentation above |
