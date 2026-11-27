# Experiment L49: L45's registers held in their synapses and read by pulses (`l49_lif_pulsed_registers.py`)

L47 found the registers' self-excitation the fragile setting of L45's circuit: the goal and origin registers hold
from −5 % to +10 % of their setting. L48 built a register that holds its item silent in facilitating synapses and
shows it at each pulse, alone, over ×0.75 to ×1.25 of its self-excitation. Here L45's two registers, the origin
and the goal, are such registers, in the circuit, on L45's task: the roadmap's "pulsed register in L45's circuit".

## The registers (`Net.pulsed_register`, `l42.net_of(pulsed=...)`)

L48's register with one item per object (seven; 40 neurons each, one inhibitory population; self-excitation 80 mV, facilitating with
U = 0.03 and a decay of 1.5 s), with three changes for the circuit:

- **Written through a gate**, as L45's: the cue (`origin`, `goal`) opens a gate by disinhibition that relays the
  object shown (24 mV, about a tick's 42 Hz). The cue is held for **1.4 s**, not L45's 200 ms: L48 found that a
  pulsed register takes about its facilitation's decay to give up its old item.
- **Refreshed** by pulses of 50 ms every 400 ms (6.5 mV, `refresh_orig`, `refresh_goal`) from the first question
  on, but not while the register is written (its old item, without pulses, loses its facilitation); the goal not
  while the origin is written either; neither in the 250 ms before a tick reads it (`pulses_of`).
- **Read by the ticks that use them**: `t_restore` excites the origin's items (7.5 mV, 200 ms: the agent put back
  at each try), `t_ask2` the goal's (300 ms: the hit gates of the second step). The facilitated item fires through
  the read; the others stay near 4 Hz. Its resources recover in 60 ms, not L48's 200.
- **Cleared** by `clear_prog`, which inhibits their items: they miss the pulses and their facilitation decays.

The rest of the circuit is L45's ("amplified"), unchanged.

Found on the tuning seeds (0 to 19), on the GPU, linked paths found (L45 on the same seeds: 0.97 ± 0.02):
- **The old goal ignites with the new one.** With the goal pulsed while the origin was written, its old item kept
  enough facilitation to ignite beside the new one, and once both ignite both are refreshed. Stopping the goal's
  pulses over both writes (2.8 s) lets the old item fade (0.68 → 0.82 with the next rule).
- **A pulse just before a read spends the read.** A pulse in the 250 ms before `t_restore` or `t_ask2` uses up the
  resources the tick needs; no pulses there.
- **Recovery decides the restore.** With L48's 200 ms the register answers a read of 200 ms with one burst of
  50 ms: the agent restored by the origin reached 105 Hz, then fell to about 5 Hz, and the second step started
  from nothing. With 60 ms it fires through the read (128 Hz, the agent at 260 Hz held): 0.83 → 0.92 ± 0.02.
  100 ms gave 0.90, 40 ms 0.88 and 30 ms 0.84 (the register then fires between pulses, and the wave takes more
  tries: 2.26 against 1.36).
- **Once the recovery is fast, the two rules above weigh little**: without the goal's pause during the origin's
  write 0.91 ± 0.02, without the quiet before reads 0.91 ± 0.03, against 0.93 ± 0.02 with both (within the
  standard errors); both are kept.
- Dead ends: a stronger read (6.5, 9, 11 mV), a slower decay (1 s), longer writes (2 s), a stronger restore (worse:
  0.58 and 0.13, the gate lets the pulses into the agents).

## Conditions

| Condition | What changes |
|---|---|
| pulsed | the origin and goal as above |
| no facilitation | the lesion: the same synapses at the use at rest, depressing only; a write leaves nothing |
| held by firing | L45's registers (self-excitation 0.7) given L49's trials: writes of 1.4 s, no pulses |
| L45 | L45's registers on L45's own trials (writes of 200 ms): L45 itself |
| margins | the pulsed registers' self-excitation (×0.75 to ×1.25), pulses and reads (×0.9, ×1.1), one at a time |

## Trials and measures

L45's (`l45_lif_amplified_steps.md`): L30's twelve facts stored on recruited units while exploring, then questions
"A ... C?" asked by the origin and goal registers and answered by a search over the programs of two steps.
Measures as L45's (linked, wrong, unlinked, tries, first, map, crossed, extra), and **none**: the linked questions
per seed that end on nothing.

## Results

40 report seeds (100 to 139), on the GPU, with standard errors over seeds.

| Condition | Linked | Wrong | Unlinked | Tries | First | Map | Crossed | Extra | None |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pulsed | 0.88 ± 0.02 | 0.05 ± 0.01 | 0.85 ± 0.04 | 1.42 ± 0.04 | 0.70 ± 0.03 | 1.00 ± 0.00 | 0.08 ± 0.01 | 0.04 ± 0.02 | 1.20 ± 0.24 |
| no facilitation | 0.05 ± 0.01 | 0.13 ± 0.02 | 0.80 ± 0.04 | 2.87 ± 0.15 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.08 ± 0.01 | 0.02 ± 0.01 | 12.25 ± 0.45 |
| held by firing | 0.93 ± 0.01 | 0.02 ± 0.01 | 0.96 ± 0.02 | 3.02 ± 0.06 | 0.12 ± 0.02 | 1.00 ± 0.00 | 0.08 ± 0.01 | 2.52 ± 0.09 | 0.75 ± 0.15 |
| L45 | 0.95 ± 0.01 | 0.02 ± 0.01 | 0.93 ± 0.03 | 1.39 ± 0.06 | 0.78 ± 0.03 | 1.00 ± 0.00 | 0.08 ± 0.01 | 0.01 ± 0.01 | 0.40 ± 0.12 |

The margins, scaled one at a time on the first 20 report seeds (100 to 119, as L47), beside "pulsed" and L45 on
the same seeds (L45 gives L47's "as set" there to the bit):

| Condition | Linked | Wrong | Unlinked | Tries | First | Extra | None |
|---|---:|---:|---:|---:|---:|---:|---:|
| pulsed | 0.94 ± 0.01 | 0.03 ± 0.01 | 0.83 ± 0.05 | 1.45 ± 0.06 | 0.74 ± 0.03 | 0.02 ± 0.01 | 0.55 ± 0.14 |
| L45 | 0.96 ± 0.01 | 0.04 ± 0.01 | 0.91 ± 0.04 | 1.36 ± 0.08 | 0.81 ± 0.03 | 0.01 ± 0.00 | 0.05 ± 0.05 |
| self-excitation ×0.75 | 0.93 ± 0.02 | 0.02 ± 0.01 | 0.91 ± 0.03 | 1.42 ± 0.09 | 0.76 ± 0.04 | 0.01 ± 0.01 | 0.70 ± 0.23 |
| self-excitation ×1.25 | 0.76 ± 0.03 | 0.11 ± 0.02 | 0.53 ± 0.06 | 1.51 ± 0.08 | 0.59 ± 0.03 | 0.11 ± 0.02 | 1.95 ± 0.26 |
| pulses ×0.9 | 0.90 ± 0.02 | 0.06 ± 0.01 | 0.85 ± 0.05 | 1.43 ± 0.07 | 0.73 ± 0.03 | 0.01 ± 0.01 | 0.55 ± 0.20 |
| pulses ×1.1 | 0.92 ± 0.02 | 0.03 ± 0.01 | 0.80 ± 0.05 | 1.48 ± 0.07 | 0.72 ± 0.03 | 0.02 ± 0.01 | 0.70 ± 0.23 |
| reads ×0.9 | 0.89 ± 0.02 | 0.04 ± 0.01 | 0.81 ± 0.06 | 1.47 ± 0.09 | 0.70 ± 0.04 | 0.02 ± 0.01 | 1.00 ± 0.25 |
| reads ×1.1 | 0.92 ± 0.02 | 0.04 ± 0.01 | 0.74 ± 0.07 | 1.44 ± 0.07 | 0.73 ± 0.03 | 0.02 ± 0.01 | 0.70 ± 0.36 |

For comparison, L45's registers held by firing on the same seeds (L47): 0.82 at ×0.9, 0.04 at ×0.8, 0.92 at ×1.2.
"pulsed" finds 0.94 on seeds 100 to 119 and so about 0.82 on seeds 120 to 139, where L45 finds about 0.94: the
gap to L45 lies mostly in the second half of the seeds. (Map is 1.00 and crossed 0.08 in every margin.)

### Checked on Brian2 over 8 report seeds

The statistical check of `docs/tools.md`: "pulsed" and L45 on report seeds 100 to 107 on Brian2 (Cython, 16 runs at
once, 3 h 20 min on 24 cores) and on the GPU (8 min), at commit 71361a1, with the gain paired by seed. Paths found:

| | L45 | pulsed | Gain |
|---|---:|---:|---:|
| Brian2 | 0.96 ± 0.03 | 0.88 ± 0.03 | −0.083 ± 0.031 |
| GPU, the same 8 seeds | 0.95 ± 0.03 | 0.94 ± 0.02 | −0.016 ± 0.010 |

L45 finds as many paths on both (Brian2 less the GPU, +0.013 ± 0.037, paired by seed), but the pulsed registers find
fewer on Brian2 (−0.054 ± 0.027), so the cost of the pulsed registers is larger there: Brian2's gain less the GPU's,
−0.067 ± 0.036, just under two standard errors. The other measures of "pulsed" agree within their errors (Brian2
against the GPU: wrong 0.06 ± 0.03 against 0.03 ± 0.02, tries 1.31 ± 0.09 against 1.47 ± 0.09, first 0.73 ± 0.06
against 0.70 ± 0.05, linked questions ending on nothing 0.88 ± 0.40 against 0.50 ± 0.19 per seed). These 8 seeds
are easy ones for "pulsed" on the GPU (0.94, against 0.88 on all 40): Brian2's cost on them is about the GPU's on 40
seeds (0.88 against 0.95). So the sign holds on both simulators and the size is not settled, as for L44's gain over
L43.

The Brian2 runs kept spikes only over the windows the measures read, as the GPU does (`docs/tools.md`).

## What it shows

- **The circuit runs on registers held in their synapses.** With the origin and goal silent between pulses, the
  search finds 0.88 of the paths, in as many tries as L45 (1.42 against 1.39), and guides its first try as often
  (0.70 against 0.78). Without facilitation the same synapses hold nothing and the search fails (0.05): the
  questions are held by the facilitation, not by a weak persistent firing.
- **It costs some paths.** 0.88 against L45's 0.95 (on 8 seeds of Brian2 the cost is larger than on the GPU's same
  seeds: −0.083 ± 0.031 against −0.016 ± 0.010), and three times as many linked questions ending on nothing
  (1.20 against 0.40 per seed): a register that misses a read leaves the search without its origin or goal. The
  gap is wider than on the tuning seeds (0.93 against 0.97).
- **L45's registers do not take L49's slower writes.** Held by firing and written for 1.4 s, the goal's wave
  overruns: the first try is guided on 0.12 of the questions, with 2.52 pointers too many, and the search finds its
  paths by trying every program (3.02 tries). The fair comparison is L45 on its own trials.
- **The register's floor is gone, but not its ceiling.** Its self-excitation lowered to ×0.75 costs nothing
  (0.93 against 0.94), where L45's registers lose 0.14 of the paths at ×0.9 and almost all at ×0.8. Raised to
  ×1.25 it loses 0.18 (L45's at ×1.2: 0.04): too strong, the old item keeps enough facilitation to ignite with the
  new one (wrong answers 0.11, unlinked 0.53), as L48's register held both items. The pulses and the reads hold
  over ±10 % (0.89 to 0.92). So the fragile side moves: from too weak to too strong.

## Limits

- **Run on the GPU, checked on 8 seeds of Brian2.** L45 finds as many paths on both, but the pulsed registers find
  fewer on Brian2 (0.88 against 0.94 on seeds 100 to 107), so the cost of pulsing the registers is larger there
  (−0.083 ± 0.031 against −0.016 ± 0.010; the difference −0.067 ± 0.036). Its sign holds on both; its size is not
  settled. The tables above are the GPU's.
- **The pulses and the writes' length come from outside**, like the clock: a register is written by a cue held for
  1.4 s, and refreshed on a fixed period that the schedule silences around writes and reads. That timing is a
  setting of the trials, not something the circuit does.
- **Writing takes 1.4 s** against L45's 200 ms: the question's loading is seven times slower.
- **The settings were found by a search on the tuning seeds** (the recovery, the pauses, the reads); the results
  and margins above are the report seeds'. The margins are on 20 seeds and two levels each; the self-excitation
  between ×1 and ×1.25 is not measured, so where it starts to fail is not known.
- **The seeds differ**: "pulsed" finds 0.94 on the first twenty report seeds and about 0.82 on the others; what
  makes a seed hard for it is not traced.
- Functional markers only (§9.3, §9.4).
