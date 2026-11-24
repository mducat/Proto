# Experiment L47: the margins of the settings set by hand in L45's circuit (`l47_lif_margins.py`)

From L39 on, each fix set one or two weights by hand, on the GPU, on the seeds it reported, and kept the first value
that worked. A result that falls apart a little off that value weighs less than one that holds over a range. Here
each of those weights is scaled, one at a time, in L45's circuit ("amplified") on L42's task, on report seeds never
used for tuning (`REPORT_SEEDS`, 100 to 119).

## The settings

| Setting | Where it lives | As set | What it does |
|---|---|---:|---|
| registers | `l44.REGISTERS["w_self"]` | 0.7 | the origin and goal registers' self-excitation (L44; L38's was 0.65) |
| loop | `l45.W_AMP` | 30 mV | each step's unit relayed back onto itself while its question is on (L45) |
| guide | `l42.WIRE["guide"]` | 30 mV | the guided try's unit relayed back onto itself through its pointer (L42) |
| read | `l30.WIRE["read"]` | 6 mV | a read gate onto the answer's item (L28) |
| clock gates | `l32.TICK["w_relay"]` | 10 mV | the gates through `run` of the clock's pulses (L32) |
| ticks | `l42.WIRE["tick"]` | 20 mV | the clock's pulses onto the commands they give (L42) |
| restore | `l42.WIRE["restore"]` | 32 mV | a restore gate onto the agent's item (L39) |
| cut relation | `l43.HELD["cut_rel"]` | 80 mV | the first step's relation emptied before B is copied (L43) |

Each is changed while the circuit is built and put back after (`scaled`); the rest is L45's.

## Conditions

"as set", and each setting scaled by 0.8 and 1.2 (`L47_LEVELS`); then the two that broke, scaled by 0.9, 0.95
and 1.1, with "as set" run again alongside (it gives the same table to the bit).

## Measures

L45's (linked, wrong, unlinked, tries, first, map, crossed, extra), and *none*: the linked questions per seed that
end on nothing. Paths found (linked) are paired seed by seed against "as set".

## Results

20 report seeds on the GPU, with standard errors over seeds (`L47_GPU=40`, then `L47_GPU=35`).

| Condition | Linked | Wrong | Unlinked | Tries | First | Extra | None |
|---|---:|---:|---:|---:|---:|---:|---:|
| as set | 0.96 ± 0.01 | 0.04 ± 0.01 | 0.91 ± 0.04 | 1.36 ± 0.08 | 0.81 ± 0.03 | 0.01 ± 0.00 | 0.05 ± 0.05 |
| registers ×0.8 | 0.04 ± 0.02 | 0.01 ± 0.01 | 0.91 ± 0.04 | 1.33 ± 0.33 | 0.03 ± 0.02 | 0.01 ± 0.00 | 13.80 ± 0.56 |
| registers ×0.9 | 0.82 ± 0.02 | 0.05 ± 0.01 | 0.92 ± 0.04 | 1.35 ± 0.10 | 0.70 ± 0.04 | 0.00 ± 0.00 | 1.95 ± 0.31 |
| registers ×0.95 | 0.96 ± 0.01 | 0.03 ± 0.01 | 0.92 ± 0.04 | 1.33 ± 0.08 | 0.83 ± 0.03 | 0.01 ± 0.00 | 0.15 ± 0.08 |
| registers ×1.1 | 0.96 ± 0.01 | 0.03 ± 0.01 | 0.86 ± 0.05 | 1.45 ± 0.07 | 0.78 ± 0.03 | 0.12 ± 0.04 | 0.15 ± 0.08 |
| registers ×1.2 | 0.92 ± 0.02 | 0.06 ± 0.02 | 0.87 ± 0.05 | 2.06 ± 0.12 | 0.51 ± 0.04 | 0.95 ± 0.14 | 0.35 ± 0.15 |
| loop ×0.8 | 0.95 ± 0.02 | 0.03 ± 0.01 | 0.91 ± 0.04 | 1.30 ± 0.09 | 0.84 ± 0.03 | 0.01 ± 0.01 | 0.20 ± 0.12 |
| loop ×1.2 | 0.97 ± 0.01 | 0.03 ± 0.01 | 0.84 ± 0.05 | 1.42 ± 0.09 | 0.81 ± 0.04 | 0.01 ± 0.01 | 0.10 ± 0.07 |
| guide ×0.8 | 0.95 ± 0.01 | 0.03 ± 0.01 | 0.86 ± 0.04 | 1.42 ± 0.09 | 0.78 ± 0.03 | 0.01 ± 0.01 | 0.25 ± 0.12 |
| guide ×1.2 | 0.97 ± 0.01 | 0.03 ± 0.01 | 0.85 ± 0.04 | 1.25 ± 0.07 | 0.87 ± 0.03 | 0.01 ± 0.01 | 0.05 ± 0.05 |
| read ×0.8 | 0.96 ± 0.01 | 0.03 ± 0.01 | 0.90 ± 0.03 | 1.35 ± 0.08 | 0.83 ± 0.03 | 0.00 ± 0.00 | 0.15 ± 0.08 |
| read ×1.2 | 0.93 ± 0.02 | 0.05 ± 0.02 | 0.76 ± 0.06 | 1.27 ± 0.05 | 0.82 ± 0.03 | 0.00 ± 0.00 | 0.30 ± 0.13 |
| clock gates ×0.8 | 0.66 ± 0.06 | 0.04 ± 0.01 | 0.97 ± 0.02 | 2.07 ± 0.16 | 0.41 ± 0.05 | 0.00 ± 0.00 | 4.40 ± 0.76 |
| clock gates ×0.9 | 0.95 ± 0.02 | 0.04 ± 0.01 | 0.95 ± 0.04 | 1.41 ± 0.09 | 0.79 ± 0.04 | 0.01 ± 0.00 | 0.20 ± 0.09 |
| clock gates ×0.95 | 0.97 ± 0.01 | 0.02 ± 0.01 | 0.89 ± 0.05 | 1.41 ± 0.08 | 0.81 ± 0.03 | 0.00 ± 0.00 | 0.15 ± 0.08 |
| clock gates ×1.1 | 0.97 ± 0.01 | 0.02 ± 0.01 | 0.91 ± 0.05 | 1.36 ± 0.09 | 0.82 ± 0.04 | 0.01 ± 0.00 | 0.25 ± 0.16 |
| clock gates ×1.2 | 0.96 ± 0.01 | 0.03 ± 0.01 | 0.81 ± 0.06 | 1.29 ± 0.08 | 0.84 ± 0.03 | 0.00 ± 0.00 | 0.30 ± 0.16 |
| ticks ×0.8 | 0.94 ± 0.02 | 0.04 ± 0.01 | 0.89 ± 0.04 | 1.32 ± 0.07 | 0.81 ± 0.03 | 0.00 ± 0.00 | 0.30 ± 0.13 |
| ticks ×1.2 | 0.97 ± 0.01 | 0.02 ± 0.01 | 0.91 ± 0.03 | 1.38 ± 0.10 | 0.82 ± 0.04 | 0.00 ± 0.00 | 0.05 ± 0.05 |
| restore ×0.8 | 0.96 ± 0.01 | 0.03 ± 0.01 | 0.88 ± 0.05 | 1.33 ± 0.09 | 0.83 ± 0.04 | 0.00 ± 0.00 | 0.15 ± 0.11 |
| restore ×1.2 | 0.96 ± 0.01 | 0.04 ± 0.01 | 0.91 ± 0.04 | 1.37 ± 0.09 | 0.82 ± 0.04 | 0.00 ± 0.00 | 0.10 ± 0.10 |
| cut relation ×0.8 | 0.96 ± 0.01 | 0.04 ± 0.01 | 0.91 ± 0.03 | 1.32 ± 0.06 | 0.83 ± 0.03 | 0.00 ± 0.00 | 0.05 ± 0.05 |
| cut relation ×1.2 | 0.96 ± 0.01 | 0.04 ± 0.01 | 0.89 ± 0.04 | 1.37 ± 0.08 | 0.81 ± 0.03 | 0.00 ± 0.00 | 0.00 ± 0.00 |

Map is 1.00 ± 0.00 and crossed 0.07 to 0.09 in every condition.

Paths found against "as set", paired by seed:

| Setting | ×0.8 | ×0.9 | ×0.95 | ×1.1 | ×1.2 |
|---|---:|---:|---:|---:|---:|
| registers | −0.923 ± 0.018 | −0.143 ± 0.023 | −0.004 ± 0.008 | +0.003 ± 0.012 | −0.044 ± 0.019 |
| clock gates | −0.298 ± 0.060 | −0.013 ± 0.011 | +0.009 ± 0.010 | +0.004 ± 0.011 | −0.005 ± 0.010 |
| loop | −0.007 ± 0.008 | | | | +0.006 ± 0.004 |
| guide | −0.012 ± 0.012 | | | | +0.009 ± 0.009 |
| read | +0.002 ± 0.009 | | | | −0.028 ± 0.011 |
| ticks | −0.020 ± 0.011 | | | | +0.012 ± 0.008 |
| restore | −0.000 ± 0.005 | | | | −0.004 ± 0.011 |
| cut relation | +0.000 ± 0.000 | | | | +0.003 ± 0.003 |

## What it shows

- **Six of the eight settings hold over ±20 %**: paths found move by 0.03 at most. The two loops (L42's and L45's),
  the ticks, the restore and the cut of the relation were not set at an edge. The read at ×1.2 loses a little
  (−0.028 ± 0.011), and the unlinked questions are answered less often (0.76 against 0.91): a stronger read lets
  a weak answer through.
- **The registers hold over −5 % to +10 %, a narrow window.**
  - At ×0.9 (0.63), 0.14 of the paths are lost; at ×0.8 (0.56) nearly all, and 13.8 linked questions a seed end
    on nothing: the goal and origin no longer hold through the search.
  - L38's value, 0.65, lies between ×0.9 and ×0.95, near where it starts to fail; L44's 0.7 is just above.
  - At ×1.2 (0.84), the paths found barely fall, but the wave sets extra pointers (0.95 a question against 0.01)
    and the first try finds less (0.51 against 0.81), in more tries (2.06): a goal held too strongly keeps
    driving the wave after it should have settled.
  - So the registers' self-excitation is the fragile setting of the circuit, as L44's and L45's Brian2 checks
    suggested (the differences between the simulators come from rates just over a threshold). It is what the
    roadmap's working memory held by the synapses should replace.
- **The clock gates hold from ×0.9 up**; at ×0.8 some pulses no longer pass, and 0.30 of the paths are lost, in
  more tries (2.07). 10 mV is about 20 % above its edge.

## Limits

- **One setting at a time.** Two settings each a little off may fail together where neither fails alone; the
  joint margins are not measured.
- **On the GPU only.** L45's gain holds on Brian2 (8 seeds), but the margins were not checked there; since
  Brian2 and the GPU differ most near thresholds, the edges may sit elsewhere on Brian2.
- **20 report seeds, on L42's task.** The margins on L46's larger tasks are not measured.
- **The settings listed are those set from L39 on.** Older ones (the gates' holds and releases, the wave's
  weights, the recruitment) are not scaled here.
- Functional markers only (§9.3, §9.4).

Time: 6.0 hours on the GPU for the 17 conditions (340 runs, 40 at a time), then 2.6 hours for the 7 of the finer
levels (140 runs, 35 at a time).
