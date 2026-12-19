# Experiment G12: two boxes, two targets (`experiments/gate/g12_two_boxes/`)

G08's grid of three rows of four and G08's network, with two boxes and their targets, taken one after the other.
The first box's way is pushable and clear of the second box and target. The first target lies inside the second
box's rectangle, so that some of the second box's shortest ways go through it, and every shortest way round it can be
pushed (with no place to push from on it). The world pushes whichever box the agent walks into; a box pushed into the
other is refused.

The agent pushes the first box onto its target as in G08. The network then marks that place (`park`: `parked`, from
the box's place kept), a mark the next goal does not clear, and takes up the second box. Every wave after that is
shut at the parked box (`parked_shut`: lit with no pointer): the waves from the second target, whose pointers then
lead the second box round the first, and those that lead the agent, which then walks round it.

Control: "not parked" (the first box's place not kept: the later waves go through it).

## Results (as its gates, the first 12 report seeds, `results/g12_two_boxes_gates.txt`; mean ± standard error over seeds)

| condition | solved | first solved | second solved | first stays | pushes | moves |
|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 3.75 ± 0.13 | 10.17 ± 0.63 |
| not parked | 0.25 ± 0.13 | 1.00 ± 0.00 | 0.25 ± 0.13 | 0.83 ± 0.11 | 2.58 ± 0.29 | 8.33 ± 0.69 |

whole - not parked: +0.75 ± 0.13 on 12 seeds, p = 0.00013. Both boxes placed every time, the first never disturbed.
Without the mark, the second box is led into the first (refused, the second stays short of its target) on most
seeds, or the agent walks through the first and pushes it off its target (2 of 12); the 3 solved are layouts where
the even split went round the first box by the loop's order. Developed on tuning seeds 0 to 5 (6 of 6 with the
mark, 2 of 6 without); the first layouts kept the first target off the second box's ways, and the mark changed
nothing: the layouts were redrawn so that it lies on them.

What it predicts:

- A goal reached becomes part of the world: the next plan treats the placed box as a wall, at the cost of one
  extra stage in each wave (300 ms), whatever the number of pushes.
- The order of the goals is the protocol's, and it is drawn so that the first does not make the second impossible:
  a layout where it would (a placed box shutting the only way) is not met, and the network would find out only when
  a wave did not reach the box (G06's check, not wired here).

## Limits

- The order of the boxes is given; choosing it (supposing the first placed and checking the second still has a way)
  is the next step.
- Gate rows only, not a spiking result.
