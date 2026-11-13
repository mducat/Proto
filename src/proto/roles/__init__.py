"""Role binding (essay §9.7, roadmap step 8): "A acts on B" as a source and a target.

A fact says that one object acts on another: the source and the target. The world gives it to the
system in one of two formats, and each format carries the roles in its own way:

- place: both objects at once, the source in the left region and the target in the right one;
- time: the source alone, a blank (`role_blank`, a saccade), then the target alone.

The concepts (the objects) are learned alone first, so every fact is a combination the system has
never seen. Two designs for where the roles live, and a control:

- order: the roles are the order of states. A scene of two regions is scanned by attention, which starts
  on the left (`scan_origin`, a convention given by hand, like a direction of reading), so the source is
  held first and the target next, as in the time format. The fact is the successor link between the two
  states. With `scan_origin` at 0 attention starts wherever its other sources take it: the lesion.
- areas: the roles are areas of input (`role_areas` = 2). The input module encodes what is in the left
  region or seen first through one fixed rotation, what is in the right region or seen second through
  another (a routing given by hand), so an object has a group of units per area. Seen at once, the fact
  is the symmetric link between the source's units in one area and the target's in the other; seen in
  turn, a successor link between them.
- one area: the same without the rotations (`role_areas` = 1). Seen at once, both objects are linked
  with nothing that says which is which: the control. Seen in turn, it is the order design.

Successor links drive activity only while a question is asked (`mesh.recalling`), so that perceiving a
fact doesn't replay others. A question is a cue, an object alone shown for a moment (through the area of
the role it holds in the question, for the areas design), then the stream is left to run; the answer is
what comes up (`answer`). Experiment 18 asks forward (the source as cue, the target should come),
backward (the target in its area, the source should come in the source's area), reversed (the target as
a source: the source should not come), and chain (the facts form one cycle; after the target, the target
of the target's own fact should come, which needs an object to be the same in both roles).

The package holds the world of facts (`world`), the learner and its questions (`learner`), and the
settings of experiments 18 to 22 (`conditions`).
"""

from .conditions import (CONDITIONS, GOAL_TRUST, GRID, HIERARCHY, PLANNING, POSITION, RELEASE, SCAN, SETTLED,
                         condition, hierarchy_condition, hierarchy_config, planning_condition, planning_config,
                         position_condition, release_condition, role_config, scan_condition)
from .learner import RoleLearner, answer
from .world import CONCEPT, FORMATS, MOVES, RELATION, SOURCE, TARGET, WORLDS, Fact, RoleWorld
