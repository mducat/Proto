# Experiment G10: a box moved by someone else (`experiments/gate/g10_box_moved/`)

G08's world and network (a full grid of three rows of four, the box's way to its target bending). After the first
push, while the agent stands behind the box, someone else moves the box one place, drawn among the places from which
it can still be pushed onto its target (not onto the target, not onto the agent). The agent looks: the box's new
place is seen (its token found by content, as an object shown to the agent is), and the network keeps that token as
the box's place (`clear_box`, `keep_box`). Then it goes on as in G08: each push read from the box's own place in a
wave from the target. Nothing in the network is new: what G08's way of planning gives for free is tested.

Control: "not seen" (the agent does not look: the box's place kept is the one its own push made).

## Results (as its gates, the first 12 report seeds, `results/g10_box_moved_gates.txt`; mean ± standard error over seeds)

| condition | solved | seen | displaced | pushes | moves |
|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.58 ± 0.15 | 2.25 ± 0.13 | 6.17 ± 0.41 |
| not seen | 0.42 ± 0.15 | | 0.58 ± 0.15 | 1.42 ± 0.15 | 5.50 ± 0.26 |

whole - not seen: +0.58 ± 0.15 on 12 seeds, p = 0.0024. The box was moved on 7 seeds of 12 (on the other 5 it was one
push from its target after the first push, with no other place to move it to); on those 7, solved 7 times of 7 when
the agent looks, 0 of 7 when it does not (it pushes an empty place, or the box from the wrong side). The 5 not moved
are solved in both. Developed on tuning seeds 0 to 5: the look first showed the place (`show`), which finds the token
again for the map but does not choose it; seen by content (`origin`), as an object asked about, it is chosen and kept.

What it predicts:

- A change in the world costs one look (one token found by content) and no replanning: the next push is read from the
  box's own place as every push is. The pushes are those from the new place (2.25 ± 0.13 in all).
- A belief not updated fails in the way the world changed: the agent acts on where the box was.

## Limits

- The look is the protocol's: when the agent looks, and that it looks at the box, are given (a perception that runs
  by itself is not modelled in gates).
- Gate rows only, not a spiking result.
