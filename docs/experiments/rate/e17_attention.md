# Experiment 17: attention over regions, and partitioning (`e17_attention.py`)

Roadmap step 7, for claim C14 (§3) and the second half of C12 (§2).

- **C14**: attention is the inhibitory weights over the regions of the input, moved by the residual,
  habit and the vote. Against it: a task where attention needs a signal other than those weights, or a
  source whose removal changes nothing.
- **C12, second half**: under a restricted view a persistent residual becomes a part, and a part is
  reused across wholes. Against it: a part learned in one whole allocated again in another.

## Attention (`proto.perception.attention`)

A scene is one region per part of the object in view. Attention holds one inhibitory weight per region.
The view sent to the mesh is the sum of the regions, each weighted by exp(-3 (w - min w)). Equal weights
give the whole object. A region far less inhibited than the others gives a view restricted to it,
flagged as restricted when it carries 0.8 of the view.

Attention moves by fixations of 300 steps.

- **Before each choice:**
  - the **residual** lifts the inhibition on each region by how badly the mesh predicts it;
  - **habit** lifts it on the region whose content matches what the learned successor links predict
    comes next (the successor drive of the units' adaptation, as the mesh computes it).
- **The choice:** the least inhibited region, with a little noise, is looked at, and its inhibition is
  lifted below the others.
- **After the fixation:**
  - the weights relax toward each other (×0.5);
  - the region looked at tires (+1.5, inhibition of return);
  - the **vote** moves that region by the gap between the goals' support for what was held and
    `goal_accept`, relative to it, times 10. A rejected region is inhibited, and an accepted one can hold
    attention against its fatigue.

**A choice made in building it.** The active units predict only the region looked at. Taken against
them, every other region would be unpredicted and the residual couldn't single one out. So each region
is matched against the unit that fits it best, as if regions were compared with the mesh before
attention. The essay doesn't say how an unattended region's residual is formed.

**Two settings were changed after a first run on 3 to 4 seeds.**
- The residual and habit first acted after a fixation, on the scene as it was then, so a change was
  seen one fixation late (first fixation on it: 0.00).
- The vote first moved the weight by 2 × (0.8 − support): an accepted region was lifted by 0.3 against
  a fatigue of 1.5, which hardly mattered (0.45 on the goal against 0.40 without the vote).

The habit task was also redesigned. In a free scan after training, fatigue alone repeats the trained
order of three regions (1.00 without habit).

## Tasks

One sense seeing all 64 dimensions, noise 0.3, 4 objects of 3 parts; a region is a noisy observation of
one part. 20 seeds; means with standard errors. Each task is run intact and with each source removed.

- **A. Residual.** The mesh knows object 0, whole and by parts. After 5 fixations one region's content
  is replaced by something never seen: share of the next 6 fixations on it, and whether the first is
  (chance 0.33).
- **B. Habit.** A scan in the order 0, 1, 2 is forced for 10 rounds, with learning, so that successor
  links form. Then, 12 times, attention starts with no history, is made to look at one region, and is let
  go: share of next fixations on the region that followed it in training (chance 0.5).
- **C. Vote.** A goal for one part: share of 20 free fixations on its region (chance 0.33).

| Removed | A: on the change | A: first fixation | B: in learned order | C: on the goal |
|---|---:|---:|---:|---:|
| nothing | 0.77 ± 0.02 | 0.90 ± 0.07 | 0.76 ± 0.04 | 0.92 ± 0.02 |
| residual | 0.33 ± 0.00 | 0.30 ± 0.11 | 0.75 ± 0.04 | 0.93 ± 0.02 |
| habit | 0.77 ± 0.02 | 0.90 ± 0.07 | 0.50 ± 0.03 | 0.92 ± 0.02 |
| vote | 0.77 ± 0.02 | 0.90 ± 0.07 | 0.76 ± 0.04 | 0.34 ± 0.01 |

- **Each source is needed for its task, and only for it.** Without the residual a new region draws
  attention at chance; without habit the learned order is followed at chance; without the vote the goal's
  region is looked at at chance. Removing any other source changes nothing in each task. So C14's
  falsifier, a source whose removal changes nothing, is not met: each matters somewhere.
- **One variable did all three.** Every effect went through the inhibitory weight of a region; no task
  needed another signal. That is the claim, in tasks built for it.
- **The vote holds attention.** On the goal 0.92 of the time: once accepted, the region's lift outweighs
  its fatigue, and attention stays.

## D. Partitioning

Objects share parts: a pool of 6 parts for 4 objects of 3. With `allocation="specialise"`, a restricted
view is handled by `Mesh._partition`.

- A group within the novelty threshold (0.7) is the part itself, and drifts.
- A group within `view_threshold` (0.5) only is a whole the view belongs to: a part is at about 0.58
  from a whole of three parts. The whole doesn't drift, since the view isn't the whole. The view, counted
  once per fixation, joins the candidate view it resembles, and a candidate seen in 5 fixations becomes a
  part, at the mean of its views, recorded as part of that whole (`Mesh.part_of`).
- Further from every group, a new one is allocated.

A part already known is matched first, so a part shared by two objects should be learned once. The lesion
of reuse (`reuse_parts=False`) matches a view only against the parts of its own whole.

60 presentations, each a whole view for 300 steps then 3 free fixations (residual and fatigue; no goals),
then 60 new views of single parts.

- **parts**: share of the parts in use with a group at 0.9 or more;
- **per part**: groups at 0.9 or more per part found (1 is a part learned once);
- **shared**: the same, for parts of two objects or more;
- **error**: 1 less the similarity of a part view to the group that matches it best.

| Condition | Parts | Per part | Shared | Error |
|---|---:|---:|---:|---:|
| intact | 0.99 ± 0.01 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.05 ± 0.00 |
| whole views only | 0.00 ± 0.00 | | | 0.41 ± 0.01 |
| no persistence | 0.99 ± 0.01 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.06 ± 0.00 |
| no reuse | 0.99 ± 0.01 | 1.32 ± 0.04 | 1.44 ± 0.06 | 0.05 ± 0.00 |
| placeholder allocation | 1.00 ± 0.00 | 1.02 ± 0.01 | 1.03 ± 0.02 | 0.06 ± 0.00 |

- **Restricted views make parts, and a part is learned once.** With attention, every part used gets a
  unit, and a shared part one unit, not one per object. So the second falsifier of C12 is not met.
- **Reuse comes from matching before allocating.** Matched only against its own whole's parts, a shared
  part is learned again (1.44 units).
- **But the residual adds nothing measurable here.** Without persistence, or with the placeholder (which
  allocates a part view at once, since it is below the novelty threshold of every whole), parts form as
  well, are reused as well, and predict about as well (0.06 against 0.05). What makes parts is attention
  restricting the view, not the counting of a residual. The partition only adds the record of which whole
  a part came from, which nothing uses yet. Persistence might matter with noisier views or parts closer to
  their wholes; that is not tested.
- Without attention, whole views only, no part is ever represented (error 0.41).

## Limits

The tasks were built for each source, on 3 parts, and the settings found on 3 to 4 seeds. Attention
moves by discrete fixations, so the essay's "intensity" of attention is only the sharpness of the gains.
Habit reads the successor drive directly, which is what the mesh does; the mesh doesn't drive attention
by its own dynamics. The vote's gain of 10 makes an accepted region hold attention; whether it ever lets
go when the goal is met is not tested. A part has no link to its whole, and no frame joins the parts
(§2, step 3 of "from wholes to frames").

Functional markers only (§9.3, §9.4). Running time: 3.4 min.
