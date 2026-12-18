# Experiment G01: the two-door puzzle as its gates (`experiments/gate/g01_two_doors/`)

L77's circuit and protocol copied as they are ([L77](../lif/11_puzzles/l77_lif_two_doors.md): a goal barred by doors,
the key behind a second door, the rule `new` = `opened by`, `at` applied to what bars the way, the plan's wave and
the walk on `lib/map`), run only as its gates. It is the base the pushing puzzles start from: a world of places and
moves where an act is refused and the network finds out why, which a box that cannot be pushed back extends.

Only the names changed: the experiment `G01`, its seeds `G01_SEEDS`, `G01_N`, its knobs `?G01_SENT_W`,
`?G01_SENT_VETO`, `?G01_REACH_FLOOR`.

## Results (as its gates, the first 12 report seeds, `results/g01_two_doors_gates.txt`; mean ± standard error over seeds)

| condition | solved | goal | fetch | attempts |
|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 6.00 ± 0.00 |
| nothing seen to bar | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | |
| no goal kept | 0.00 ± 0.00 | 0.00 ± 0.00 | | |

Every puzzle solved in L77's six attempts, the lesions failing as on the GPU (L77: 0.75 ± 0.10 solved on 20 report
seeds, 6.07 ± 0.07 attempts). The run stopped at 12 seeds once its contrast was established. The 36 runs (3
conditions, 12 seeds) take 36 s on the CPU.

Time (ms, the network's): goal 850, name computed 2250, retrieved 850, a wave 17719 ± 1170, a walk 1949 ± 122, a
puzzle 125913 ± 7751 (L77 on the GPU: 1048, 2250, 1047, 17493, 1998, 127577). With a step of 10 ms (2026-12-18,
`docs/tools.md`) the gates keep the GPU's times; at 5 ms a question took half of them.

## Limits

- No seed is lost as its gates where L77 loses 5 of 20 on the GPU: the losses of L77 are of rates and noise.
- Run first with a step of 5 ms (36 s, the same rows, the times halved); the table is the run at 10 ms.
- A copy of L77, not a `use` of it (an experiment never `use`s another): if L77's circuit changes, G01 does not.
