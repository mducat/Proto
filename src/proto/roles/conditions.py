"""The settings of experiments 18 to 22, shared by the experiments, their tests and the role viewer."""

from dataclasses import replace

from ..config import Config
from .world import MOVES

# The conditions of experiment 18: changes to `role_config()`, and the design.
CONDITIONS = {
    "order": ({"scan_origin": 1.0}, "order"),
    "order, no origin": ({}, "order"),
    "areas": ({"role_areas": 2}, "areas"),
    "one area": ({}, "areas"),
}


def role_config() -> Config:
    """Experiment 18's settings, shared by its tests and the viewer.

    One sense seeing all 64 dimensions with noise 0.3, six objects with no shared parts, two input
    channels and residual plasticity. Under residual plasticity a successor link stops growing once its
    target is half predicted; at the default rate that is too weak to recall it, hence `successor_lr`.
    And a state that ignites the content of the one before (a re-ignition during one fixation) would
    otherwise succeed itself and pull attention back to it, hence `successor_repeats`.
    """
    return replace(
        Config(), senses=1, sense_dim=64, sense_noise=0.3, pattern_lr=0.02 / 300, objects=6, part_pool=18,
        input_channels="two", plasticity="residual", successor_lr=0.15, successor_repeats=False,
    )


def condition(name: str) -> tuple[Config, str]:
    changes, design = CONDITIONS[name]
    return replace(role_config(), **changes), design


# The conditions of experiment 19 (§9.7, hierarchy): changes to `hierarchy_config()`. All use areas.
HIERARCHY = {
    "flat": {},
    "concepts": {"concept_area": True},
    "nodes": {"conjunction_nodes": True},
    "concepts and nodes": {"concept_area": True, "conjunction_nodes": True},
    "both, area inhibition": {"concept_area": True, "conjunction_nodes": True, "node_gain": 1.0,
                              "area_inhibition": True, "inhibition_across": 0.5},
}


# The conditions of experiment 20 (§9.7, releasing a fact): changes to `hierarchy_config()`, all with concepts
# and nodes. "settled" makes recall settle into states: coherence measured on the content (copies and nodes)
# and a sharper competition among concepts.
SETTLED = {"content_coherence": True, "concept_inhibition": 4.0}
RELEASE = {
    "e19": {},
    "content coherence": {"content_coherence": True},
    "concept competition": {"concept_inhibition": 4.0},
    "settled": SETTLED,
    "settled, tiring nodes": {**SETTLED, "node_adaptation": 3.0},
    "settled, recall area": {**SETTLED, "recall_area": True, "recall_inhibition": 4.0},
    "settled, recall area, undirected": {**SETTLED, "recall_area": True, "recall_inhibition": 4.0,
                                         "recall_directed": False},
}


# The conditions of experiment 21 (§9.7, a place scene through attention): changes to `release_condition("settled")`.
SCAN = {
    "at once": {},
    "scanned from the left": {"role_scan": True, "scan_origin": 1.0},
    "scanned from anywhere": {"role_scan": True},
    "scanned from anywhere, recall area": {"role_scan": True, "recall_area": True, "recall_inhibition": 4.0},
    "scanned from anywhere, recall area, undirected": {"role_scan": True, "recall_area": True,
                                                       "recall_inhibition": 4.0, "recall_directed": False},
}


# The conditions of experiment 22 (planning on a grid): changes to `planning_config()`; `trust` is the
# inhibitory weight of the goal while thinking (1: the goal is not held).
PLANNING = {
    "concepts and nodes": {},
    "goal not held": {"trust": 1.0},
    "no nodes": {"conjunction_nodes": False},
    "no concepts": {"concept_area": False},
}
GRID = (2, 3)
GOAL_TRUST = 0.5


# The conditions of experiment 23 (a position register): changes to `planning_config()`, and the goal's trust.
POSITION_HOLD = 1.0
POSITION = {
    "no register": {},
    "position held": {"position_hold": POSITION_HOLD, "position_update": False},
    "position updated": {"position_hold": POSITION_HOLD},
    "position updated, goal not held": {"position_hold": POSITION_HOLD, "trust": 1.0},
}


def position_condition(name: str) -> tuple[Config, float]:
    changes = dict(POSITION[name])
    trust = changes.pop("trust", GOAL_TRUST)
    return replace(planning_config(), **changes), trust


def planning_config() -> Config:
    """Experiment 22's settings: experiment 20's settled recall, with concepts and nodes, on a grid of six
    places and four moves (a third area for the moves), a node over the three states of a transition, and
    room in the mesh for them."""
    rows, cols = GRID
    return replace(release_condition("settled"), role_areas=3, objects=rows * cols + len(MOVES),
                   part_pool=3 * (rows * cols + len(MOVES)), capacity=192, conjunction_states=4)


def planning_condition(name: str) -> tuple[Config, float]:
    changes = dict(PLANNING[name])
    trust = changes.pop("trust", GOAL_TRUST)
    return replace(planning_config(), **changes), trust


def scan_condition(name: str) -> Config:
    return replace(release_condition("settled"), **SCAN[name])


def release_condition(name: str) -> Config:
    return replace(hierarchy_config(), concept_area=True, conjunction_nodes=True, **RELEASE[name])


def hierarchy_config(crossed: bool = False) -> Config:
    """Experiment 19's settings: experiment 18's with areas, room in the workspace for five groups (two
    copies, two concepts and a node), and a node that doubles its drive in thought. The crossed world has
    eight objects, two of them relations, and a third area for the relation."""
    config = replace(role_config(), role_areas=2, workspace_capacity=15, node_gain=2.0)
    if crossed:
        config = replace(config, role_areas=3, objects=8, part_pool=24)
    return config


def hierarchy_condition(name: str, crossed: bool = False) -> Config:
    return replace(hierarchy_config(crossed), **HIERARCHY[name])
