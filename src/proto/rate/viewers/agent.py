"""Record an agent's life and write it as a page to inspect by hand.

The page replays the life: where the agent is, its needs, each deliberation with its plans and the
goals' votes, the map it has learned, and the activity of every concept with the states that held
the workspace. Nothing here changes what the agent does: recording only observes.

Run from the project root, for example:

    .venv\\Scripts\\python -m proto.rate.viewers.agent --world branching --seed 500
    .venv\\Scripts\\python -m proto.rate.viewers.agent --world branching --danger --aversion 0.3
    .venv\\Scripts\\python -m proto.rate.viewers.agent --world branching --cut 5-6 --set plan_stops_at_verdict=False
    .venv\\Scripts\\python -m proto.rate.viewers.agent --world hub --mode wanders --fatal 20000

and open the page it writes (in results/traces/). Exploring is cached, so a second run with the
same world, seed, exploration and parameters starts at once.
"""

import argparse
import dataclasses
import hashlib
import json
import pickle
import time
from importlib import resources
from pathlib import Path

import numpy as np

from ..agent import (DECIDE_AT, PLACE_STEPS, RESOURCES, TRAVEL_STEPS, Agent, large_world_config,
                    world_config)
from ..config import Config
from ..system import StepRecord
from ...worlds.places import PlaceWorld, branching_world, hub_world


def _hub_layout() -> dict[int, tuple[float, float]]:
    layout = {0: (0.0, 0.0)}
    for arm, angle in enumerate((0.0, 2.1, 4.2)):
        for step in range(1, 4):
            layout[arm * 3 + step] = (step * np.cos(angle), -step * np.sin(angle))
    return layout


BRANCHING_LAYOUT = {
    10: (0, 0), 9: (1, 0), 8: (2, 0), 0: (3, 0), 1: (4, 0), 2: (5, 0), 3: (6, 0), 4: (7, 0), 5: (8, 0),
    6: (9, 0), 7: (10, 0), 13: (2, 1), 12: (3, 1), 11: (4, 1), 14: (6, 1), 15: (7, 1), 16: (8, 1),
    17: (9, 1), 18: (10, 1),
}

WORLDS = {
    "hub": (lambda danger: hub_world(), world_config, _hub_layout(), 1000),
    "branching": (branching_world, large_world_config, BRANCHING_LAYOUT, 3000),
}


def circle_layout(world: PlaceWorld) -> dict[int, tuple[float, float]]:
    n = len(world.places)
    return {p: (np.cos(2 * np.pi * i / n), np.sin(2 * np.pi * i / n)) for i, p in enumerate(world.places)}


class RecordingAgent(Agent):
    """An agent that writes down what it does once `log` is a list. It acts exactly like Agent."""

    log: list | None = None
    _via = "wander"

    def needs_now(self) -> dict[str, float]:
        return {r: round(float(v), 4) for r, v in self.needs.items()}

    def move_to(self, place: int) -> bool:
        here = self.place
        moved = super().move_to(place)
        if self.log is not None:
            self.log.append({
                "kind": "move", "t": self.system.t, "from": here, "to": place, "ok": moved, "via": self._via,
                "needs": self.needs_now(), "alive": self.alive,
                "resource": self.world.resources.get(place) if moved else None,
            })
        return moved

    def follow(self, plan: tuple[int, ...], target: str | None = None) -> int:
        self._via = "plan"
        try:
            return super().follow(plan, target)
        finally:
            self._via = "wander"

    def decide(self):
        start, at, needs = self.system.t, self.place, self.needs_now()
        decision = super().decide()
        if self.log is not None:
            goals = self.system.goals
            self.log.append({
                "kind": "decide", "t0": start, "t": self.system.t, "at": at, "needs": needs,
                "priorities": [round(float(p), 3) for p in goals.priorities],
                "outcome": decision.deliberation.outcome, "target": decision.target, "plan": list(decision.plan),
                "attempts": [{
                    "states": [self.state_label(units) for units in attempt.states],
                    "support": round(attempt.support, 3), "last": round(attempt.last_support, 3),
                    "peaks": [round(p, 3) for p in attempt.peaks],
                    "votes": [round(v, 3) for v in attempt.state_votes],
                } for attempt in decision.deliberation.attempts],
                "map": self.map_snapshot(),
            })
        return decision

    def forget_path(self, first: int, second: int) -> None:
        super().forget_path(first, second)
        if self.log is not None:
            self.log.append({"kind": "forget_path", "t": self.system.t, "path": [first, second]})

    def forget_resource(self, place: int, resource: str) -> None:
        had = self.resource_link(place, resource)
        super().forget_resource(place, resource)
        if self.log is not None and had > 0.05:
            self.log.append({"kind": "forget_resource", "t": self.system.t, "place": place, "resource": resource})

    def block(self, matrix: np.ndarray, first: int, second: int) -> float:
        n = self.config.replication
        return float(matrix[first * n:(first + 1) * n, second * n:(second + 1) * n].mean())

    def resource_link(self, place: int, resource: str) -> float:
        index = len(self.world.places) + list(self.resource_patterns).index(resource)
        return self.block(self.system.mesh.links, self.world.places.index(place), index)

    def map_snapshot(self) -> dict:
        """What the agent has learned: successor links between places, and which place holds what."""
        mesh, places = self.system.mesh, self.world.places
        successors = [
            [a, b, round(w, 4)]
            for i, a in enumerate(places) for j, b in enumerate(places)
            if i != j and (w := self.block(mesh.successors, i, j)) > 1e-3
        ]
        bound = [
            [p, r, round(w, 3)]
            for p in places for r in self.resource_patterns if (w := self.resource_link(p, r)) > 0.05
        ]
        return {"successors": successors, "resources": bound}


class Sampler:
    """Observes every step: concept activity, coherence, voices and needs, and the states held."""

    def __init__(self, agent: RecordingAgent, every: int, start: int):
        self.agent, self.every, self.start = agent, every, start
        self.count = len(agent.names)
        self.samples: list[list] = []
        self.states: list[list] = []
        self._open: list | None = None

    def __call__(self, record: StepRecord) -> None:
        agent, workspace = self.agent, self.agent.system.workspace
        t = record.t - self.start
        if workspace.ignited:
            if self._open is None or self._open[0] != workspace.onset - self.start:
                self._open = [workspace.onset - self.start, t, agent.state_label(workspace.units), len(workspace.units)]
                self.states.append(self._open)
            self._open[1] = t
            if len(workspace.units) != self._open[3]:
                self._open[2], self._open[3] = agent.state_label(workspace.units), len(workspace.units)
        else:
            self._open = None
        if record.t % self.every:
            return
        n = agent.config.replication
        activity = record.activation[: self.count * n].reshape(self.count, n).mean(axis=1)
        elapsed = record.t - agent._last_tick
        needs = [min(1.0, agent.needs[r] + agent.need_rate * elapsed) for r in RESOURCES]
        self.samples.append([
            t, int(record.ignited), round(record.coherence, 2),
            [int(round(100 * a)) for a in activity],
            [round(float(v), 2) for v in record.voices],
            [round(v, 3) for v in needs],
        ])


def parse_value(field: dataclasses.Field, text: str):
    kind = field.type if isinstance(field.type, type) else type(field.default)
    if kind is bool:
        if text.lower() not in ("true", "false", "1", "0"):
            raise SystemExit(f"--set {field.name}: expected True or False, got {text}")
        return text.lower() in ("true", "1")
    return kind(text)


def apply_settings(config: Config, settings: list[str]) -> Config:
    fields = {f.name: f for f in dataclasses.fields(Config)}
    changes = {}
    for setting in settings:
        name, _, text = setting.partition("=")
        if name not in fields:
            raise SystemExit(f"--set: no parameter named {name}")
        changes[name] = parse_value(fields[name], text)
    return dataclasses.replace(config, **changes)


def explored_agent(args, config: Config, cache_dir: Path) -> RecordingAgent:
    make_world = WORLDS[args.world][0]
    key = repr((args.world, args.danger, args.seed, args.explore, config))
    path = cache_dir / f"{args.world}-s{args.seed}-{hashlib.sha1(key.encode()).hexdigest()[:10]}.pkl"
    if path.exists() and not args.no_cache:
        with path.open("rb") as file:
            return pickle.load(file)
    began = time.perf_counter()
    print(f"Exploring {args.explore} moves (cached after this run)...", flush=True)
    agent = RecordingAgent(config, make_world(args.danger), args.seed)
    agent.explore(args.explore)
    print(f"  done in {time.perf_counter() - began:.0f} s", flush=True)
    cache_dir.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as file:
        pickle.dump(agent, file)
    return agent


def change_world(agent: Agent, cuts: list[str], moves: list[str]) -> None:
    for cut in cuts:
        a, b = (int(x) for x in cut.split("-"))
        if frozenset((a, b)) not in agent.world.paths:
            raise SystemExit(f"--cut {cut}: there is no such path")
        agent.world.paths.discard(frozenset((a, b)))
    for move in moves:
        resource, _, place = move.partition(":")
        for old in [p for p, r in agent.world.resources.items() if r == resource]:
            del agent.world.resources[old]
        agent.world.resources[int(place)] = resource


def world_data(world: PlaceWorld) -> dict:
    return {"paths": sorted(sorted(p) for p in world.paths), "resources": world.resources}


def record_life(args) -> dict:
    _, make_config, layout, _ = WORLDS[args.world]
    config = apply_settings(make_config(), args.set)
    explored = explored_agent(args, config, Path(args.out).parent / ".cache")
    before = world_data(explored.world)
    agent = explored.reconfigured(config, has_goals=args.mode == "deliberates")
    agent.danger_aversion = args.aversion
    agent.dangers_entered = agent.failed_plans = 0  # count the life only, not the exploring
    map_start = agent.map_snapshot()
    change_world(agent, args.cut, args.move)

    start, start_place = agent.system.t, agent.place
    agent.log = []
    sampler = Sampler(agent, args.every, start)
    agent.system.observers.append(sampler)
    print(f"Living up to {args.life} steps...", flush=True)
    began = time.perf_counter()
    lived = agent.live(args.life, 1 / args.fatal, deliberates=args.mode != "wanders")
    print(f"  lived {lived} steps in {time.perf_counter() - began:.0f} s", flush=True)
    agent.system.observers.remove(sampler)

    for event in agent.log:
        for key in ("t", "t0"):
            if key in event:
                event[key] -= start
    return {
        "meta": {
            "world": args.world, "seed": args.seed, "explore": args.explore, "life": args.life,
            "fatal": args.fatal, "mode": args.mode, "aversion": args.aversion, "every": args.every,
            "settings": args.set, "cuts": args.cut, "moves": args.move, "lived": lived, "alive": agent.alive,
            "needs": agent.needs_now(), "failed_plans": agent.failed_plans, "dangers": agent.dangers_entered,
            "goal_accept": config.goal_accept, "plan_veto": config.plan_veto,
            "plan_evaluation": config.plan_evaluation, "plan_blame": config.plan_blame,
            "decide_at": DECIDE_AT, "travel": TRAVEL_STEPS, "place_steps": PLACE_STEPS,
        },
        "names": agent.names,
        "goals": list(agent.resource_patterns) if args.mode == "deliberates" else [],
        "resources": list(RESOURCES),
        "start_place": start_place,
        "layout": {str(p): list(xy) for p, xy in (layout or circle_layout(agent.world)).items()},
        "world_explored": before,
        "world_life": world_data(agent.world),
        "map_start": map_start,
        "events": agent.log,
        "samples": sampler.samples,
        "states": [s[:3] for s in sampler.states],
    }


def write_page(data: dict, out: Path) -> None:
    template = resources.files("proto.rate.viewers").joinpath("agent.html").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*DATA*/null", payload), encoding="utf-8")


def default_out(args) -> str:
    parts = [args.world + ("-danger" if args.danger else ""), f"s{args.seed}", args.mode, f"fatal{args.fatal}"]
    parts += [f"cut{c}" for c in args.cut] + [f"move{m.replace(':', '')}" for m in args.move]
    parts += [s.replace("=", "") for s in args.set]
    return str(Path("results") / "traces" / ("_".join(parts) + ".html"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--world", choices=sorted(WORLDS), default="branching")
    parser.add_argument("--danger", action="store_true", help="branching world only: place 5 harms the agent")
    parser.add_argument("--seed", type=int, default=500)
    parser.add_argument("--explore", type=int, help="moves of exploring (default 1000 for hub, 3000 for branching)")
    parser.add_argument("--life", type=int, default=200_000, help="steps to live at most")
    parser.add_argument("--fatal", type=int, default=40_000, help="steps for a need to become fatal")
    parser.add_argument("--mode", choices=("deliberates", "first", "wanders"), default="deliberates",
                        help="first: no goals, follows the first plan. wanders: never deliberates")
    parser.add_argument("--aversion", type=float, default=1.0, help="how strongly danger votes against a plan")
    parser.add_argument("--cut", action="append", default=[], help="cut a path after exploring, as 5-6")
    parser.add_argument("--move", action="append", default=[], help="move a resource after exploring, as water:13")
    parser.add_argument("--set", action="append", default=[], help="change a Config parameter, as plan_attempts=3")
    parser.add_argument("--every", type=int, default=10, help="steps between activity samples")
    parser.add_argument("--out", help="page to write (default under results/traces/)")
    parser.add_argument("--no-cache", action="store_true", help="explore again even if cached")
    args = parser.parse_args(argv)
    if args.danger and args.world != "branching":
        parser.error("--danger needs --world branching")
    args.explore = args.explore if args.explore is not None else WORLDS[args.world][3]
    args.out = args.out or default_out(args)
    write_page(record_life(args), Path(args.out))
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
