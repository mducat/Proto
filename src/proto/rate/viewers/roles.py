"""Record experiment 18's four learners, or experiment 19's five, on one seed and write a page to inspect
them (§9.7, §8).

For each condition (experiment 18: order, order without its scan origin, areas, one area; experiment 19,
`--experiment 19`: flat, concepts, nodes, both, both with area inhibition) the page shows:

- the links learned between the groups of units, after each round of facts: symmetric links and
  successor links, against the facts themselves;
- every question asked (forward, backward, reversed, and the chain read from the forward answer), with
  its answer;
- the trace of any presentation or question: what the senses send to each group, the activity of each
  group, the states that held the workspace, where attention looks, and the residual of the input
  with the surprise that gates learning.

It also shows what the senses deliver: how close a noisy view of an object is to the object, and how
close the objects are to each other. Recording only observes: the system's steps are wrapped, not
changed, and the learners are the experiment's.

Run from the project root:

    .venv\\Scripts\\python -m proto.rate.viewers.roles --world place --seed 0
    .venv\\Scripts\\python -m proto.rate.viewers.roles --experiment 19 --world time --seed 0
    .venv\\Scripts\\python -m proto.rate.viewers.roles --experiment 20 --world time --seed 0

and open the page it writes (in results/traces/).
"""

import argparse
import json
import time
from importlib import resources
from pathlib import Path

import numpy as np

from ..mesh import normalize
from ..roles import (CONDITIONS, HIERARCHY, RELEASE, SCAN, SOURCE, TARGET, WORLDS, RoleLearner, RoleWorld, answer,
                    condition, hierarchy_condition, release_condition, scan_condition)

VIEWS, GAP, CUE, FREE = 5, 400, 100, 1500  # as in experiment 18


class Tracer:
    """Watches a learner's system step by step: activity and input per group, states, attention."""

    def __init__(self, learner: RoleLearner, every: int):
        self.learner, self.every = learner, every
        self.samples: list[list] = []
        self.states: list[list] = []
        self.segments: list[dict] = []
        self.looking: int | None = None
        self._stimuli = ()
        self._open: list | None = None
        system = learner.system
        step = system.step

        def traced_step(stimuli=(), learn=True):
            self._stimuli = stimuli
            return step(stimuli, learn)

        system.step = traced_step
        system.observers.append(self.observe)
        fixate = learner.attention.fixate

        def traced_fixate(system_, scene, steps=None, strength=1.0, learn=True, focus=None):
            # the region is chosen inside `fixate`; it is read back from attention once a step has run
            self.looking = -1
            try:
                return fixate(system_, scene, steps, strength, learn, focus)
            finally:
                self.looking = None

        learner.attention.fixate = traced_fixate
        run, scan = system.run, learner._scan
        self._scanning = False

        def traced_run(steps, stimuli=(), learn=True):
            # a scene scanned in the areas design (experiment 21): attention looks while there is input
            if self._scanning and stimuli:
                self.looking = -1
                try:
                    return run(steps, stimuli, learn)
                finally:
                    self.looking = None
            return run(steps, stimuli, learn)

        def traced_scan(fact):
            self._scanning = True
            try:
                return scan(fact)
            finally:
                self._scanning = False

        system.run = traced_run
        learner._scan = traced_scan

    def group_of(self) -> dict[int, int]:
        return {int(u): g for g, units in enumerate(self.learner.system.mesh.groups) for u in units}

    def observe(self, record) -> None:
        system = self.learner.system
        workspace = system.workspace
        if workspace.ignited:
            groups = sorted({self.group_of()[int(u)] for u in workspace.units})
            if self._open is None or self._open[0] != workspace.onset:
                self._open = [workspace.onset, record.t, groups]
                self.states.append(self._open)
            self._open[1], self._open[2] = record.t, groups
        else:
            self._open = None
        if record.t % self.every:
            return
        mesh = system.mesh
        activity = [int(round(100 * float(record.activation[units].mean()))) for units in mesh.groups]
        patterns = np.array([mesh.group_pattern(g) for g in range(len(mesh.groups))])
        drive = np.zeros(len(mesh.groups))
        for stimulus in self._stimuli:
            drive += stimulus.strength * np.clip(patterns @ normalize(stimulus.pattern), 0, 1)
        inputs = [[g, int(round(100 * v))] for g, v in enumerate(drive) if v >= 0.05]
        focus = None
        if self.looking is not None:
            focus = self.learner.attention.focus
        weights = [round(float(w), 2) for w in self.learner.attention.weights]
        self.samples.append([
            record.t, activity, inputs, round(float(system.residual), 3),
            round(float(system.surprise_trace), 3), round(float(system.plasticity()), 3), focus, weights,
        ])

    def segment(self, kind: str, start: int, **info) -> None:
        self.segments.append({"kind": kind, "t0": start, "t1": self.learner.system.t, **info})


def blocks(learner: RoleLearner) -> dict:
    """Mean link and successor weight between every two groups, the strong ones only."""
    mesh = learner.system.mesh
    groups = mesh.groups
    out = {"links": [], "successors": []}
    for i, a in enumerate(groups):
        for j, b in enumerate(groups):
            if i == j:
                continue
            link = float(mesh.links[np.ix_(a, b)].mean())
            successor = float(mesh.successors[np.ix_(a, b)].mean())
            if link >= 0.02 and i < j:
                out["links"].append([i, j, round(link, 3)])
            if successor >= 0.01:
                out["successors"].append([i, j, round(successor, 3)])
    return out


def record_condition(name: str, world_name: str, seed: int, repeats: int, every: int, experiment: int = 18) -> dict:
    if experiment == 18:
        config, design = condition(name)
    else:
        make = {19: hierarchy_condition, 20: release_condition, 21: scan_condition}[experiment]
        config, design = make(name), "areas"
    world = RoleWorld(config, seed, WORLDS[world_name])
    learner = RoleLearner(config, world, seed, design)
    tracer = Tracer(learner, every)
    learner.learn_concepts(VIEWS)
    snapshots = [{"round": 0, **blocks(learner), "groups": len(learner.system.mesh.groups)}]

    present = learner.present

    def traced_present(fact, gap):
        start, looks = learner.system.t, len(learner.first_looks)
        present(fact, gap)
        label = tracer.group_of()
        seen = []
        for units in learner.perceived[-1]:
            for g in sorted({label[int(u)] for u in units}):
                if g not in seen:
                    seen.append(g)
        first = learner.first_looks[looks] if len(learner.first_looks) > looks else None
        tracer.segment("presentation", start, round=len(snapshots), fact=[fact.source, fact.target],
                       format=fact.format, perceived=seen, first_look=first,
                       blank=[start + config.fixation_steps, start + config.fixation_steps + config.role_blank],
                       end_input=start + 2 * config.fixation_steps + config.role_blank)

    learner.present = traced_present
    learner.learn_facts(repeats, GAP, seed, after_round=lambda r: snapshots.append(
        {"round": r + 1, **blocks(learner), "groups": len(learner.system.mesh.groups)}))

    areas = config.role_areas > 1
    questions = []

    def ask(kind: str, fact, cue: int, role: int, area: int, expected: int, rank: int = 0):
        start = learner.system.t
        came = learner.ask(cue, role, CUE, FREE, GAP)
        got = answer(came, area, rank)
        out = {"kind": kind, "fact": [fact.source, fact.target], "format": fact.format, "cue": cue,
               "cue_area": world.area(role), "area": area, "expected": expected, "answer": got,
               "came": [list(c) for c in came]}
        details = {k: v for k, v in out.items() if k != "kind"}
        tracer.segment("question", start, cue_end=start + CUE, free_end=start + CUE + FREE, question=kind, **details)
        out["segment"] = len(tracer.segments) - 1
        questions.append(out)
        return came

    for fact in world.facts:
        came = ask("forward", fact, fact.source, SOURCE, world.area(TARGET), fact.target)
        questions.append({"kind": "chain", "fact": [fact.source, fact.target], "format": fact.format,
                          "cue": fact.source, "area": world.area(TARGET), "expected": world.after(fact.target),
                          "answer": answer(came, world.area(TARGET), 1), "came": [list(c) for c in came],
                          "segment": len(tracer.segments) - 1})
        if areas:
            ask("backward", fact, fact.target, TARGET, world.area(SOURCE), fact.source)
        ask("reversed", fact, fact.target, SOURCE, world.area(TARGET), fact.source)

    labels = learner.labels()
    mesh = learner.system.mesh
    born = {}
    for sample in tracer.samples:
        for g in range(len(sample[1])):
            born.setdefault(g, sample[0])
    return {
        "design": design, "areas": int(config.role_areas), "scan_origin": config.scan_origin,
        "groups": [{"label": list(l) if l is not None else None, "born": born.get(g, 0)}
                   for g, l in enumerate(labels)],
        "facts": [[f.source, f.target, f.format] for f in world.facts], "novel": world.novel,
        "snapshots": snapshots, "questions": questions, "segments": tracer.segments,
        "samples": tracer.samples, "states": tracer.states,
        "first_looks": learner.first_looks,
        "concepts": sorted(int(g) for g in mesh.concepts),
        "nodes": sorted(int(g) for g in mesh.nodes),
        "recall": {str(int(r)): int(k) for k, r in mesh.recall.items()},  # recall group -> its concept
    }


def senses_data(world_name: str, seed: int) -> dict:
    """How close a noisy view of an object is to it, and to the other objects."""
    config, _ = condition("order")
    world = RoleWorld(config, seed, WORLDS[world_name])
    k = config.objects
    prototypes = np.array([world.prototype(i) for i in range(k)])
    views = np.array([[prototypes @ world.view(i) for _ in range(20)] for i in range(k)])  # object x view x proto
    return {
        "objects": prototypes @ prototypes.T,
        "own": [float(views[i, :, i].mean()) for i in range(k)],
        "other": [float(np.delete(views[i], i, axis=1).max(axis=1).mean()) for i in range(k)],
        "noise": config.sense_noise, "dim": config.dim,
    }


def write_page(data: dict, out: Path) -> None:
    template = resources.files("proto.rate.viewers").joinpath("roles.html").read_text(encoding="utf-8")

    def default(x):
        if isinstance(x, np.ndarray):
            return np.round(x, 3).tolist()
        if isinstance(x, np.generic):
            return x.item()
        raise TypeError(type(x))

    payload = json.dumps(data, separators=(",", ":"), default=default).replace("</", "<\\/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*DATA*/null", payload), encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--world", choices=sorted(WORLDS), default="place")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--repeats", type=int, default=10, help="presentations of each fact")
    parser.add_argument("--every", type=int, default=5, help="steps between samples")
    parser.add_argument("--experiment", type=int, choices=(18, 19, 20, 21), default=18,
                        help="18: the designs of experiment 18; 19: the hierarchy (concepts and nodes); "
                             "20: releasing a fact (settled states, tiring nodes, a recall area); "
                             "21: a place scene through two fixations")
    parser.add_argument("--out", help="page to write (default under results/traces/)")
    args = parser.parse_args(argv)
    stem = "roles" if args.experiment == 18 else f"roles{args.experiment}"
    out = Path(args.out or Path("results") / "traces" / f"{stem}_{args.world}_s{args.seed}.html")
    began = time.perf_counter()
    conditions = {}
    for name in {18: CONDITIONS, 19: HIERARCHY, 20: RELEASE, 21: SCAN}[args.experiment]:
        print(f"Recording {name}...", flush=True)
        conditions[name] = record_condition(name, args.world, args.seed, args.repeats, args.every, args.experiment)
    data = {
        "meta": {"world": args.world, "seed": args.seed, "repeats": args.repeats, "every": args.every,
                 "gap": GAP, "cue": CUE, "free": FREE, "experiment": args.experiment},
        "senses": senses_data(args.world, args.seed),
        "conditions": conditions,
    }
    write_page(data, out)
    print(f"Wrote {out} in {time.perf_counter() - began:.0f} s")


if __name__ == "__main__":
    main()
