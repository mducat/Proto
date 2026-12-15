# Experiment 21: a place scene seen through attention (`e21_scan.py`)

Roadmap step 8 (§9.7). In experiment 20, facts seen in turn chained and answered backward in one system.
A fact seen **at once** still held recall. The code showed both objects for the whole presentation
(680 steps), each in its area. Their copies were active together throughout (99 % of the steps, once the
facts are learned) and locked into one attractor.

An eye doesn't see a scene of two objects at once. It fixates one, makes a saccade, then fixates the
other; only a faint view of the rest remains. Here a place scene in the areas design goes through
attention (`role_scan`):
- **two fixations** of 300 steps, with a blank of 80 steps between them;
- **what is fixated enters the area of its region:** the left region the source's area, the right one
  the target's. A fixation leaves a faint view of the other region (attention's gains);
- **the identity pathway** sees the object fixated.

The role then comes from the **position**, and the order from the **fixations**. Once scanned, the two
copies are never active together during a presentation.

## Conditions

All have experiment 20's settled recall: coherence on the content, sharper competition among concepts
(`scan_condition` in `proto.rate.roles`).

| Condition | What changes |
|---|---|
| at once | experiment 20: both objects for the whole presentation (the reference) |
| scanned from the left | the scan starts on the left (`scan_origin`): the order of fixations matches the roles |
| scanned from anywhere | attention starts wherever its other sources take it: the order says nothing about the roles |
| scanned from anywhere, recall area | and experiment 20's recall area, whose links go from the source's area to the target's whatever the order |
| scanned from anywhere, recall area, undirected | the same links set both ways: the lesion of direction |

Facts given by time, in the mixed world, are shown as before.

## Results

Questions and measures as in experiment 20, with **scan**: the share of place scenes whose first
fixation fell on the source. 20 seeds, with standard errors over seeds.

**Place:**

| Condition | Forward | Backward | Reversed | Chain | Novel | Perceived | Scan |
|---|---:|---:|---:|---:|---:|---:|---:|
| at once | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.91 ± 0.01 | |
| scanned from the left | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | **1.00 ± 0.00** | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| scanned from anywhere | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.51 ± 0.01 |
| scanned from anywhere, recall area | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.51 ± 0.01 |
| scanned from anywhere, recall area, undirected | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.51 ± 0.01 |

**Mixed** (three facts by place, three by time):

| Condition | Forward | Backward | Reversed | Chain | Novel | Perceived | Scan |
|---|---:|---:|---:|---:|---:|---:|---:|
| at once | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.00 ± 0.00 | 0.17 ± 0.02 | 1.00 ± 0.00 | 0.95 ± 0.01 | |
| scanned from the left | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | **1.00 ± 0.00** | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| scanned from anywhere | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.49 ± 0.01 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.47 ± 0.03 |
| scanned from anywhere, recall area | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.49 ± 0.01 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.47 ± 0.03 |
| scanned from anywhere, recall area, undirected | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.49 ± 0.01 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.47 ± 0.03 |

## What it shows

- **Seen through two fixations, a place scene no longer locks recall.** Scanned from the left, facts seen
  in a scene chain (1.00, against 0.00 at once) and still answer backward (1.00), and the reverse never
  comes (0.00). In the mixed world, every fact now chains (1.00, against 0.17). Every fact is perceived
  (1.00, against 0.91). This is "both at once" in every format of the world, with the roles given by
  position and identity kept across them by the concepts.
- **But the chain still runs on the order of fixations.** Scanned from anywhere, the first fixation falls
  on the source in about half the scenes (0.51), and the chain falls back to 0.00 by place. The areas still
  give the roles (forward and backward 1.00, reversed 0.00), but the successor links between the copies
  are learned in both directions, as strong one way as the other (0.5 and 0.5 for every fact, on seed 0,
  against 0.5 and 0.00 scanned from the left). In the traces the cue's fact is held again. In the mixed world, only the facts given by time chain
  (0.49).
- **The recall area changes nothing, directed or not.** Its links follow the areas, from source to target,
  whatever the order, which was where it should have served. In the traces, the source's recall group is
  fed by the fact held in the copies. The target's recall group comes up but never wins long enough to
  bring the next object. In probes on 3 seeds with no successor links learned between copies, no
  condition chained, not even scanned from the left: as built, the recall area can't carry the chain
  alone.

## Limits

- The direction of the scan is given by hand (`scan_origin`), as in experiment 18's order design. What
  works is the combination of a scan in reading order with areas for the roles. A scan that learns its
  direction, or a recall area that can drive the content, is not shown.
- A scene gets two fixations, and attention could fixate the same region twice; perceived at 1.00 says
  both objects were held in every scene.
- The periphery is attention's own leak (the gain of the region not fixated), not a separate coarse
  pathway.
- Experiment 20's settings are kept, including its hand choices.
