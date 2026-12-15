"""Record the life of a spiking agent and write it as a page to inspect by hand.

The page replays the life and what happened inside it: spikes of a sample of each assembly and of its
end cells, firing rates, goal voices, the membrane potential, adaptation and open share of one neuron
per assembly, each deliberation with its plans, votes and blame, and the links and associations
learned. Recording only observes: the agent is a subclass that logs, and the monitors added read
the network without drawing random numbers or acting on it.

Run from the project root, for example:

    .venv\\Scripts\\python -m proto.lif.view.viewer --world hub --seed 1100
    .venv\\Scripts\\python -m proto.lif.view.viewer --world branching --seed 1400 --cut 5-6
    .venv\\Scripts\\python -m proto.lif.view.viewer --world branching --danger --aversion 1.0 --fatal 30000

and open the page it writes (in results/traces/). Exploring is cached, so a second run with the same
world, seed, exploration and parameters starts at once. Functional markers only (§9.3, §9.4).
"""

import argparse
import dataclasses
import hashlib
import json
import pickle
import time
from importlib import resources
from pathlib import Path

import brian2 as b2
import numpy as np

from ...rate.viewers.agent import BRANCHING_LAYOUT, _hub_layout, change_world, parse_value, world_data
from ...worlds.places import branching_world, hub_world
from .. import binding_config
from ..agent import ACCEPT, FULL_VOICE, PROTECTED, SHOW, SUPPRESSED, LIFAgent
from ..config import LIFConfig

# world: maker, layout, moves of exploring, and the agent's options in the experiment that used it
WORLDS = {
    "hub": (lambda danger: hub_world(), _hub_layout(), 600, {"stops_at_verdict": True}),
    "branching": (branching_world, BRANCHING_LAYOUT, 1500,
                  {"stops_at_verdict": True, "cue": 100.0, "after_verdict": 600.0, "reads_map": True}),
}
RASTER_EXC, RASTER_END, RASTER_GOAL = 10, 4, 5  # neurons drawn per assembly, per end group, per goal
RATE_BIN = 20.0  # ms, for rates saved to the page
VOLTAGE_DT, SLOW_DT = 5.0, 20.0  # ms between samples of a neuron's potential, and of its slow variables


class RecordingLIFAgent(LIFAgent):
    """A spiking agent that writes down what it does once `log` is a list. It acts exactly like LIFAgent."""

    log: list | None = None
    zero = 0.0  # when the life began
    _via = "wander"
    _plans: list | None = None

    def rel(self, t: float) -> float:
        return round(t - self.zero, 1)

    def needs_now(self) -> dict[str, float]:
        return {r: round(float(v), 4) for r, v in self.needs.items()}

    def move(self, place: int) -> None:
        here = self.place
        super().move(place)
        if self.log is not None:
            self.log.append({"kind": "move", "t": self.rel(self.core.t), "from": here, "to": place, "via": self._via,
                             "needs": self.needs_now(), "alive": self.alive,
                             "resource": self.world.resources.get(place)})

    def follow(self, decision, learns: bool = True) -> int:
        self._via = "plan"
        try:
            return super().follow(decision, learns)
        finally:
            self._via = "wander"

    def unroll(self, weights=None):
        began = self.core.t
        sequence, bins, trace = super().unroll(weights)
        if self._plans is not None:
            self._plans.append({
                "t0": self.rel(began), "t": self.rel(self.core.t),
                "states": [[k, self.rel(t)] for k, t in sequence],
                "peaks": [round(float(p), 3) for p in (trace.max(axis=1) if trace.size else np.zeros(len(self.resources)))],
                "blamed": [],
            })
        return sequence, bins, trace

    def blamed_by(self, route, blame):
        chosen = super().blamed_by(route, blame)
        if self._plans:
            self._plans[-1]["blamed"] = sorted(chosen)
            self._plans[-1]["walked"] = list(route)
        return chosen

    def decide(self, priorities, **options):
        start, at, needs = self.core.t, self.place, self.needs_now()
        if self.log is not None:
            self._plans = []
        decision = super().decide(priorities, **options)
        if self.log is not None:
            names = self.resources
            weights = np.array([priorities.get(r, 0.0) for r in names])
            for plan in self._plans:
                plan["support"] = round(float(np.array(plan["peaks"]) @ weights), 3)
            self.log.append({
                "kind": "decide", "t0": self.rel(start), "t": self.rel(self.core.t), "at": at, "needs": needs,
                "priorities": [round(float(w), 3) for w in weights], "accepted": decision.accepted,
                "target": decision.target, "route": list(decision.route), "plans": self._plans,
                "map": self.map_snapshot(),
            })
            self._plans = None
        return decision

    def forget_path(self, first: int, second: int) -> None:
        super().forget_path(first, second)
        if self.log is not None:
            self.log.append({"kind": "forget_path", "t": self.rel(self.core.t), "path": [first, second]})

    def forget_resource(self, place: int, resource: str) -> None:
        super().forget_resource(place, resource)
        if self.log is not None:
            self.log.append({"kind": "forget_resource", "t": self.rel(self.core.t), "place": place, "resource": resource})

    def map_snapshot(self) -> dict:
        """What the agent has learned, as non-zero entries: links between places, and each place's
        association with each resource."""
        links, associations = self.core.link_matrix(), self.core.association_matrix()
        n = self.n_places
        return {
            "links": [[a, b, round(float(links[a, b]), 3)] for a in range(n) for b in range(n)
                      if a != b and links[a, b] > 1e-3],
            "bound": [[p, k, round(float(associations[p, n + k]), 2)] for p in range(n)
                      for k in range(len(self.resources)) if associations[p, n + k] > 1e-2],
        }


class Monitors:
    """What the page shows of the inside of the network, added once exploring is over."""

    def __init__(self, core):
        watched = [int(np.flatnonzero(core._concept == k)[0]) for k in range(core.config.concepts)]
        self.watched = watched
        self.inh = b2.SpikeMonitor(core.inh, name="viewer_inh")
        self.voltage = b2.StateMonitor(core.exc, "v", record=watched, dt=VOLTAGE_DT * b2.ms, name="viewer_v")
        slow = ["a"] + (["sat"] if "sat" in core.exc.variables else [])
        self.slow_names = slow
        self.slow = b2.StateMonitor(core.exc, slow, record=watched, dt=SLOW_DT * b2.ms, name="viewer_slow")
        core.network.add(self.inh, self.voltage, self.slow)


def delta(times: np.ndarray) -> list[int]:
    """Spike times in whole ms as differences, which keeps the page small."""
    whole = np.round(np.sort(times)).astype(int)
    return np.diff(whole, prepend=0).tolist()


def spike_rows(index: np.ndarray, times: np.ndarray, members: np.ndarray, start: float) -> list[list[int]]:
    keep = times >= start
    index, times = index[keep], times[keep] - start
    return [delta(times[index == neuron]) for neuron in members]


def binned(times: np.ndarray, groups: np.ndarray, n_groups: int, size: int, start: float, end: float) -> list[list[int]]:
    """Rate of each group in Hz, in bins of RATE_BIN ms."""
    edges = np.arange(start, end + RATE_BIN / 2, RATE_BIN)
    rows = []
    for g in range(n_groups):
        counts = np.histogram(times[groups == g], edges)[0] / (size * RATE_BIN / 1000.0)
        rows.append(np.round(counts).astype(int).tolist())
    return rows


def collect(agent: RecordingLIFAgent, monitors: Monitors, start: float) -> dict:
    core, c = agent.core, agent.core.config
    end = core.t
    exc_i, exc_t = np.asarray(core.spikes.i), np.asarray(core.spikes.t / b2.ms)
    end_i, end_t = np.asarray(core.end_spikes.i), np.asarray(core.end_spikes.t / b2.ms)
    goal_i, goal_t = np.asarray(core.goal_spikes.i), np.asarray(core.goal_spikes.t / b2.ms)
    inh_t = np.asarray(monitors.inh.t / b2.ms)
    n = c.concepts
    live_exc, live_end, live_goal = exc_t >= start, end_t >= start, goal_t >= start
    raster = {
        "exc": [spike_rows(exc_i, exc_t, np.flatnonzero(core._concept == k)[:RASTER_EXC], start) for k in range(n)],
        "end": [spike_rows(end_i, end_t, np.flatnonzero(core._end_concept == k)[:RASTER_END], start) for k in range(n)],
        "goal": [spike_rows(goal_i, goal_t, np.flatnonzero(core._goal == k)[:RASTER_GOAL], start)
                 for k in range(len(c.goals))],
    }
    rates = {
        "exc": binned(exc_t[live_exc], core._concept[exc_i[live_exc]], n, c.per_concept, start, end),
        "end": binned(end_t[live_end], core._end_concept[end_i[live_end]], n, c.per_end, start, end),
        "goal": binned(goal_t[live_goal], core._goal[goal_i[live_goal]], len(c.goals), c.per_goal, start, end),
        "inh": binned(inh_t, np.zeros(len(inh_t), dtype=int), 1, c.inhibitory, start, end)[0],
    }
    v_start = np.asarray(monitors.voltage.t / b2.ms)[0] - start
    slow_start = np.asarray(monitors.slow.t / b2.ms)[0] - start
    neurons = {
        "v_start": round(float(v_start), 1), "slow_start": round(float(slow_start), 1),
        "v": [np.round(row * 1000, 1).tolist() for row in np.asarray(monitors.voltage.v)],
        "a": [np.round(row * 1000, 2).tolist() for row in np.asarray(monitors.slow.a)],
        "sat": [np.round(row, 3).tolist() for row in np.asarray(monitors.slow.sat)] if "sat" in monitors.slow_names else [],
    }
    return {"raster": raster, "rates": rates, "neurons": neurons}


def apply_settings(config: LIFConfig, settings: list[str]) -> LIFConfig:
    fields = {f.name: f for f in dataclasses.fields(LIFConfig)}
    changes = {}
    for setting in settings:
        name, _, text = setting.partition("=")
        if name not in fields:
            raise SystemExit(f"--set: no parameter named {name}")
        changes[name] = parse_value(fields[name], text)
    return dataclasses.replace(config, **changes)


def explored_agent(args, config: LIFConfig, cache_dir: Path) -> RecordingLIFAgent:
    make_world, _, _, options = WORLDS[args.world]
    agent = RecordingLIFAgent(config, make_world(args.danger), args.seed, **options)
    key = repr((args.world, args.danger, args.seed, args.explore, config, options))
    stem = f"lif-{args.world}-s{args.seed}-{hashlib.sha1(key.encode()).hexdigest()[:10]}"
    network, side = cache_dir / f"{stem}.b2", cache_dir / f"{stem}.pkl"
    if network.exists() and side.exists() and not args.no_cache:
        agent.core.network.restore("explored", filename=str(network), restore_random_state=True)
        with side.open("rb") as file:
            agent.place, state, agent.core.drive = pickle.load(file)
        agent.rng.bit_generator.state = state
        return agent
    began = time.perf_counter()
    print(f"Exploring {args.explore} moves (cached after this run)...", flush=True)
    agent.explore(args.explore)
    print(f"  done in {time.perf_counter() - began:.0f} s", flush=True)
    cache_dir.mkdir(parents=True, exist_ok=True)
    agent.core.network.store("explored", filename=str(network))
    with side.open("wb") as file:
        pickle.dump((agent.place, agent.rng.bit_generator.state, agent.core.drive), file)
    return agent


def record_life(args) -> dict:
    _, layout, _, options = WORLDS[args.world]
    config = apply_settings(binding_config(), args.set)
    agent = explored_agent(args, config, Path(args.out).parent / ".cache")
    before = world_data(agent.world)
    map_start = agent.map_snapshot()
    change_world(agent, args.cut, args.move)
    agent.danger_aversion = args.aversion if "danger" in agent.resources else 0.0

    monitors = Monitors(agent.core)
    start, start_place = agent.core.t, agent.place
    agent.log, agent.zero = [], start
    agent.dangers_entered = agent.forgotten = 0
    print(f"Living up to {args.life / 1000:.0f} s of simulated time...", flush=True)
    began = time.perf_counter()
    lived, alive = agent.live(args.life, args.fatal, args.mode)
    print(f"  lived {lived / 1000:.1f} s in {time.perf_counter() - began:.0f} s", flush=True)

    c = agent.core.config
    return {
        "meta": {
            "world": args.world, "seed": args.seed, "explore": args.explore, "life": args.life, "fatal": args.fatal,
            "mode": args.mode, "aversion": agent.danger_aversion, "settings": args.set, "cuts": args.cut,
            "moves": args.move, "lived": lived, "total": agent.core.t - start, "alive": alive, "needs": agent.needs_now(),
            "dangers": agent.dangers_entered, "forgotten": agent.forgotten, "accept": ACCEPT, "full_voice": FULL_VOICE,
            "decide_at": agent.DECIDE_AT, "show": SHOW, "pause": agent.pause, "cue": agent.cue,
            "after_verdict": agent.after_verdict, "suppressed": SUPPRESSED, "protected": PROTECTED,
            "link_max": c.link_max, "association_max": c.association_max, "active_rate": c.active_rate,
            "rate_bin": RATE_BIN, "voltage_dt": VOLTAGE_DT, "slow_dt": SLOW_DT, "threshold": c.threshold,
            "rest": c.rest, "reset": c.reset, "options": {k: v for k, v in options.items()},
        },
        "names": [str(p) for p in range(agent.n_places)] + agent.resources,
        "n_places": agent.n_places,
        "resources": agent.resources,
        "needs": [r for r in agent.resources if r != "danger"],
        "start_place": start_place,
        "layout": {str(p): list(xy) for p, xy in layout.items()},
        "world_explored": before,
        "world_life": world_data(agent.world),
        "map_start": map_start,
        "events": agent.log,
        **collect(agent, monitors, start),
    }


def write_page(data: dict, out: Path) -> None:
    template = resources.files("proto.lif.view").joinpath("viewer.html").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*DATA*/null", payload), encoding="utf-8")


def default_out(args) -> str:
    parts = ["lif", args.world + ("-danger" if args.danger else ""), f"s{args.seed}", args.mode, f"fatal{args.fatal // 1000}s"]
    parts += [f"cut{c}" for c in args.cut] + [f"move{m.replace(':', '')}" for m in args.move]
    parts += [s.replace("=", "") for s in args.set]
    return str(Path("results") / "traces" / ("_".join(parts) + ".html"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--world", choices=sorted(WORLDS), default="hub")
    parser.add_argument("--danger", action="store_true", help="branching world only: place 5 harms the agent")
    parser.add_argument("--seed", type=int, default=1100)
    parser.add_argument("--explore", type=int, help="moves of exploring (default 600 for hub, 1500 for branching)")
    parser.add_argument("--life", type=int, default=120_000, help="ms of simulated life at most")
    parser.add_argument("--fatal", type=int, default=30_000, help="ms for a need to become fatal")
    parser.add_argument("--mode", choices=("deliberates", "first", "wanders"), default="deliberates",
                        help="first: goals ignored, the first plan stands. wanders: never decides")
    parser.add_argument("--aversion", type=float, default=1.0, help="how strongly danger votes against a plan")
    parser.add_argument("--cut", action="append", default=[], help="cut a path after exploring, as 5-6")
    parser.add_argument("--move", action="append", default=[], help="move a resource after exploring, as water:13")
    parser.add_argument("--set", action="append", default=[], help="change a LIFConfig parameter, as w_goal=0.4")
    parser.add_argument("--out", help="page to write (default under results/traces/)")
    parser.add_argument("--no-cache", action="store_true", help="explore again even if cached")
    args = parser.parse_args(argv)
    if args.danger and args.world != "branching":
        parser.error("--danger needs --world branching")
    args.explore = args.explore if args.explore is not None else WORLDS[args.world][2]
    args.out = args.out or default_out(args)
    write_page(record_life(args), Path(args.out))
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
