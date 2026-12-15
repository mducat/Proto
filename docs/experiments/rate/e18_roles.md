# Experiment 18: role binding, a source and a target (`e18_roles.py`)

Roadmap step 8 (§9.7). The smallest test of composition: "A acts on B" and "B acts on A" must be two
things the system tells apart and can unbind. The criterion was strengthened before the run: it must
also hold for combinations never seen, since a table with one unit per combination tells them apart
without any roles. The two roles are called **source** (the object that acts) and **target** (the
object acted on).

## The task (`proto.rate.roles`)

- **Objects:** six, from the sensory layer (one sense seeing all 64 dimensions, noise 0.3, no shared
  parts). Each is first learned alone, from 5 noisy views in each of two places. Every fact is
  therefore a combination never seen before.
- **Facts:** six, each "the source acts on the target", forming one cycle. Every object is the source of
  one fact and the target of another, so it has to be told apart in its two roles. Each fact is
  presented 10 times, in shuffled order, with a rest of 400 steps between presentations.
- **Two formats**, each carrying the roles its own way:
  - **place**: both objects at once, the source in the left region and the target in the right one;
  - **time**: the source alone for 300 steps, a blank of 80 steps (`role_blank`, a saccade), then the
    target alone.
- **Three worlds:** place only, time only, and mixed (three facts in each format).
- **The novel object:** the source of one fact is never seen alone in the source's place before the facts.

All conditions use the two input channels and residual plasticity (experiments 13 and 14). Successor
links drive activity only while the system is asked a question (`mesh.recalling`, as in the agents).

## Two designs and a control

- **Order:** the roles are the order of states.
  - A place scene is scanned by attention over two regions, starting from the left: `scan_origin` lifts
    the inhibition on the first region when a scene starts. This is a convention given by hand, like a
    direction of reading. The source is then held first and the target next, as in the time format.
  - The fact is the successor link from the source's state to the target's.
  - **The lesion** (`scan_origin` 0): attention starts a scan wherever its other sources take it.
- **Areas:** the roles are areas of input (`role_areas` = 2).
  - The input module encodes the left region, or what is seen first, through one fixed rotation, and the
    right region, or what is seen second, through another. Each object has a group of units per area.
  - Routing by order of arrival is given by hand, like a pointer that moves after the first object.
  - Seen at once, the fact is the symmetric link between the source's units in one area and the
    target's in the other. Seen in turn, it is a successor link between them.
- **One area:** the same as areas, without the rotations: the control. Seen at once, the two objects are
  linked with nothing that says which is which. Seen in turn, it is the order design.

Two changes were needed for the order design. They apply to every condition.
- **A faster successor learning rate** (`successor_lr` 0.15, against 0.05). Under residual plasticity a
  successor link stops growing once its target is half predicted (C16), at about 0.09 per pair at the
  default rate. That is too weak to recall the target from a cue.
- **`successor_repeats` off:** a state that ignites again with the content of the one before is not its
  successor. Otherwise an object held over two states became its own successor, and habit then drew
  attention back to it instead of on to the target.

## Questions

Each question is a cue: the object alone for 100 steps, in the area of the role it holds in the question.
Then 1500 steps of free recall follow, with no learning. The answer is the first object that comes up
(in the area asked, for the areas design).

| Question | Cue | Correct when |
|---|---|---|
| forward | the source | the target comes first |
| backward | the target, in the target's area | the source comes first in the source's area; only the areas design can be asked, since without areas a cue says nothing about its role |
| reversed | the target, as a source | the source comes as its target: the system holds "B acts on A" for "A acts on B" (an error) |
| chain | the source | after the target, the target of the target's own fact comes next: the target acts in its other role |
| novel | the novel object, as the source | its target comes first |
| scan | | share of place scenes whose first fixation falls on the source |

## Results

20 seeds, with standard errors over seeds.

**Mixed world** (three facts by place, three by time):

| Condition | Forward | Backward | Reversed | Chain | Novel | Scan |
|---|---:|---:|---:|---:|---:|---:|
| order | 1.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.99 ± 0.00 |
| order, no origin | 0.91 ± 0.02 | | 0.09 ± 0.02 | 0.87 ± 0.04 | 0.75 ± 0.10 | 0.55 ± 0.02 |
| areas | 1.00 ± 0.00 | 0.48 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | |
| one area | 0.53 ± 0.01 | | 0.38 ± 0.03 | 0.45 ± 0.02 | 0.45 ± 0.11 | |

**Place only:**

| Condition | Forward | Backward | Reversed | Chain | Novel | Scan |
|---|---:|---:|---:|---:|---:|---:|
| order | 1.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| order, no origin | 0.58 ± 0.05 | | 0.40 ± 0.06 | 0.43 ± 0.06 | 0.60 ± 0.11 | 0.52 ± 0.01 |
| areas | 0.99 ± 0.01 | 0.98 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | |
| one area | 0.46 ± 0.03 | | 0.46 ± 0.03 | 0.05 ± 0.02 | 0.35 ± 0.11 | |

**Time only:**

| Condition | Forward | Backward | Reversed | Chain | Novel |
|---|---:|---:|---:|---:|---:|
| order | 1.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| order, no origin | 1.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| areas | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 |
| one area | 1.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |

In the time world the control and the lesion are the order design itself: the input already gives the
order, and nothing distinguishes them.

## What it shows

- **Both designs tell a fact from its reverse, on combinations never seen.** With order or with areas,
  the target comes up from its source (1.00), and the source never comes up as the target's target
  (reversed 0.00). The concepts were learned alone, so this is composition from known parts, not a
  stored combination.
- **The control can't.** Seen at once and linked with nothing to tell them apart, the two objects of a
  fact come up from each other equally: forward 0.46 ± 0.03 and reversed 0.46 ± 0.03 in the place world.
- **The order design needs the direction of the scan.** Without the scan origin, attention starts on
  the source in only about half the scenes (0.52), and in the place world the roles are lost: forward
  0.58 and reversed 0.40. In the mixed world the loss is smaller, since the facts given in time anchor
  each object's successor.
- **The two designs fail in opposite ways.**
  - **Order chains and can't be asked backward.** A target always goes on to its own target (chain
    1.00): an object is the same units in both roles, so recall runs along the cycle. But a cue can't
    ask "what acts on B?". Successor links point one way, and without areas a cue carries no role.
  - **Areas answer both ways and don't chain.** A fact seen at once is a symmetric link across areas,
    so the source comes up from the target (backward 0.98 in the place world). Seen in turn it is a
    successor link and only forward works (backward 0.00 in the time world). But an object in the
    target's area is other units than the same object in the source's area, and nothing links them:
    the target never goes on to act (chain 0.00 everywhere).
- **The novel object costs neither design anything** (1.00). With areas, its units in the source's area
  are allocated the first time it appears there, on mismatch. So the areas design generalises to a new
  role for a single fact. It fails as soon as the same object has to be one thing in both roles, which
  is the chain.

So the systematicity the criterion asked for holds in part in each design and fully in neither. Order
reuses an object across roles but reads roles only forward. Areas read roles both ways but split an
object into one copy per role. A design that has both would need an object's copies in each area to be
linked to one shared group: roles as areas, identity as a concept shared across them.

## Limits

- **The roles come from conventions given by hand:** the scan from the left, and, for areas, a fixed
  rotation per area and the routing of the first object seen to the first area. What the system adds is
  learning facts from them in one shot per presentation, and recall.
- **The world is small:** six objects, six facts in one cycle, two roles, one relation. Questions are
  read from the order in which objects join states, not by a goal or a vote.
- **The chain is easy for the order design** because each object has one successor. With an object
  that is the source of two facts, the successor links would branch and habit would pick one.
- **Two parameters were changed for every condition** (`successor_lr`, `successor_repeats`). The
  default dynamics are unchanged: experiments 01 to 17 run as before, bit for bit.

Running time: about 3.6 min.
