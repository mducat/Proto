# Gate experiments, G01 on

Circuits developed and run only as their gates (`proto.lif.sim.gates`: one node per operator, a bound synapse a
one-bit cell, event by event in compiled code, on the CPU). The folders are in `experiments/gate/` (named
`gNN_<slug>/`, no families; `experiments/gate/README.md` says how they are written and run), one doc each here.

Asked for by Mathias on 2026-12-18, for what needs many quick tries: the pushing puzzles of the sokoban kind (one box,
two or three pushes; roadmap 5c) and two agents that talk (roadmap 6). A gate row shows the network's logic doing
the task, not a spiking result: a gate experiment that works is moved to `experiments/lif/<family>/` and run on the
GPU for its report.

What runs as its gates (2026-12-18, one or two tuning or report seeds each, `docs/tools.md`): L77 (the two-door
puzzle) and L66.3 (exploration by curiosity) give their rows; L101 (a rule told) and L103 (two agents, knowledge
split) too; L104 and L105 (signs agreed, heard) part of theirs; L124 to L129 (the one-agent family) lose every need,
not traced. So the pushing puzzles start from L77 (G01) and the talking agents from L101 and L103, not from L129.
Since 2026-12-18 (a step of 10 ms, a selector with no loop let go: `docs/tools.md`) L122 and L123 run too, and G01
has the GPU's times; L124 to L129 still lose their needs at the end of a look (a strong slow timer, too fast here).

| Experiment | Main result |
|---|---|
| [G01 The two-door puzzle as its gates](g01_two_doors.md) | L77 copied, the base of the pushing puzzles: as its gates, 12 report seeds solved of 12 in 6 attempts each (L77 on the GPU: 15 of 20), the two lesions 0 of 12, in the GPU's times (a puzzle 126 s against 128); 36 s for the 36 runs on the CPU |
| [G02 A box pushed onto its target](g02_push_one_box.md) | Where to stand found by the network: the target's move to the box, asked again from the box's place, ends behind it; a wave shut at the box leads the walk round. As its gates, 12 report seeds solved of 12 (5.50 ± 0.15 moves, the way round to the move), the box's place found in one question step (850 ms); with no aim 0 of 12, the box pushed off; with no detour 4 of 12 (where the two ways round tie). |
| [G03 A push supposed before it is made](g03_push_supposed.md) | A move into the box's place held while the walk runs; asked again from the box's place it ends where the box would go, and the network says whether that is the target. As its gates, 12 report seeds of two puzzles (one from each side): 24 solved of 24, the answer right 24 times (12 fits, 12 misfits), one question step (850 ms) a supposition; moves 2.42 ± 0.15 from behind, 8.58 ± 0.15 from the target's side (the way round); with no supposition 12 of 24, every push from the target's side sticks in the corner. |
| [G04 Two pushes in a row](g04_two_pushes.md) | The box's place carried by the network: the push made, kept, asked from the box's place ends on its new place, which replaces the old. As its gates, 12 report seeds solved of 12 in two pushes, the new place right 24 times of 24, the checks (already behind? on the target?) right every time; 850 ms to move a place; with the push not kept 0 of 12 (the network believes the box is under its feet). |
| [G05 Pushes counted before they are made](g05_pushes_counted.md) | A place of its own for where the box would be, moved by supposed pushes until the network says it is the target: on a ladder of 2 x 6, as its gates, 12 report seeds counted right of 12 (one to four pushes), the pushes then made equal the count; 850 ms a supposed push, in a straight line (850, 1700, 2550, 3400 ms: a chronometric law, as for mental scanning); with the ghost not moved on 2 of 12. |
| [G06 A dead box seen before it is tried](g06_dead_box.md) | Of two boxes one is against the wall (no place to push it from): the target's move asked from it reaches no place, and the network says so before any walk. As its gates, 12 report seeds solved of 12, every dead box left (7 taken up first), every live box pushed; the no takes 1200 ms, the yes 850 (a negative answer slower); with no foresight 5 of 12. |
| [G07 Where the target is, told by another](g07_target_told.md) | Two agents, G04's network each, joined by a channel of names: B knows the box, A the target's place; B names the target, A finds it by content and names its place, B keeps its own token of that place and pushes. As its gates, 12 report seeds solved of 12, every exchange right; 2550 ms from B's name to the place kept; with the channel cut 0 of 12. |
| [G08 A box that turns](g08_box_turns.md) | On a full grid of 3 x 4, the box's way bending: before each push a wave from the target, and the box's own place's move is the push to make. As its gates, 12 report seeds solved of 12 in the fewest pushes (2.33 ± 0.14), every push nearer; with the first direction kept 0 of 12 (the box goes straight on past the bend). |
| [G09 A push refused, and the way changed](g09_narrow_place.md) | A place too narrow for the box that the map does not tell, set where the first push leads: the refused push, asked again from the box's place, ends on it, the network marks it, and the waves that lead the box are shut there. As its gates, 12 report seeds solved of 12 after one refusal each, the place marked right; without the mark 0 of 12 (the same push refused seven times). |
| [G10 A box moved by someone else](g10_box_moved.md) | After the first push someone else moves the box; the agent looks, its new place is found by content and kept, and the next push is read from there as every push in G08 (nothing new in the network). As its gates, 12 report seeds solved of 12 (the box moved on 7); without the look 0 of the 7 moved. |
| [G11 A failure told](g11_failure_told.md) | Two agents, G09's network each, joined by a channel of names: A is refused once at a place too narrow for the box and marks it; it names the place, B marks its own token of it and pushes on the same layout. As its gates, on 12 report seeds B is never refused (0 of 12, against 12 of 12 without the word), its moves those of A's way after the failure (6.83 ± 0.52 against 8.00 ± 0.52). |
