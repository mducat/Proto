# Gate experiments

Experiments developed and run only as their gates (`proto.lif.sim.gates`, `docs/tools.md`, "A circuit run as its
gates"): one node per operator, a bound synapse a one-bit cell, event by event in compiled code, on the CPU, 5 to 10
times faster than `--lite` and with no GPU. Made for what needs many quick tries: the pushing puzzles (sokoban levels
of one box and two or three pushes) and two agents that talk (Mathias, 2026-12-18).

A folder here is written as any experiment in the text form (`circuit.net`, `.consts`, `.params`, `.protocol`,
`docs/netlang.md`) and named `gNN_<slug>/`, with steps and variants as subfolders: `g01_push_one_box/` is G01,
`g01_push_one_box/2_two_pushes/` is G01.2. There are no families: the number alone orders them. It `use`s only
`lib/`, as every experiment. Its doc is `docs/experiments/gate/gNN_<slug>.md`, its line in the status table under
*Gate experiments*.

Every tool runs a gate experiment as its gates, whatever it is asked (`run G01`, `timeline G01`, `page G01`,
`replay G01`, `tune G01`; `--gpu`, `--lite` and Brian2 are left aside, `proto.lif.lang.experiments.ids.gate_only`):

    .venv\Scripts\python -m proto.lif.lang run G01
    .venv\Scripts\python -m proto.lif.lang timeline G01 --window 0:5000
    .venv\Scripts\python -m proto.lif.lang gates G01 --only "^push"      # the circuit as boolean equations
    .venv\Scripts\python -m proto.lif.lang page G01

What gates cannot hold, and so what a gate experiment must not lean on: rates (a clock of rates, depression,
`atleast` read as a count over time), noise (a walk that loops without it loops here), the eye from pixels (L82: what
comes after the pixels runs, not the pixels), and a strong slow timer's 250 to 300 ms (here some 60: L124 to L129
end a look before their protocol waits for it, `docs/tools.md`). L123 and those before it that were tried run here
(2026-12-18): a base for a gate experiment is taken from one that runs here, or written here.

What a gate result is: the network's logic shown to do the task, the step before a spiking one. A gate experiment
that works is moved to `experiments/lif/<family>/` as an L experiment and run on the GPU for its report; its gate
rows are said to be gate rows wherever they are quoted. The rules of seeds stay (tuning seeds to develop, report seeds
for the table, a lesioned control, standard errors), runs being cheap is no reason to tune on report seeds.
