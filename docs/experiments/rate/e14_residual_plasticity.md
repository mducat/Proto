# Experiment 14: plasticity driven by the residual (`e14_residual_plasticity.py`)

Roadmap step 4, for claim C16 (§2), without attention yet. Links have changed only while a state is
held (`plasticity="gate"`), a placeholder that opens for every active unit (known problem 1), and the
agent switches perceiving and thinking by hand (known problem 11). With `plasticity="residual"` (needs
the two input channels of experiment 13):

- every change of a symmetric link (Hebbian growth, depression, decay) is multiplied by a trace of the
  input's surprise, its residual beyond the floor of experiment 13. The trace jumps to each surprise and
  fades over `surprise_tau` (100 steps). Rates are multiplied by `plasticity_gain` (10);
- a successor link is strengthened in proportion to the lesser surprise of its two states, the
  surprise of a state being the most surprise between the ignition before it and its own. A state formed
  with no input has none.

There is no gate: learning can happen at any time, by as much as the input was unexpected.

**Two settings were needed, found on 3 seeds.** With the surprise of the moment alone, no first binding
formed: the residual is total only at an input's onset, before the units are active, and gone once they
are, while Hebbian growth needs them active. Hence the trace, like a neuromodulator released by
surprise that outlasts it. With the trace, links grew to 0.04 to 0.07 in a learning episode: a pair seen
together from rest is one surprise, a few hundred steps of learning, where the gate learned for 2000.
Gains of 5, 10, 20 and 40 gave simultaneous links of 0.34, 0.87, 1.00 and 1.00; 10 was kept. The gain
doesn't apply to successor links, which are learned once per transition, not over time.

**Probes**, on four familiar concepts (imprinted, then nothing learned yet):

- **A. A first binding.** A and B together from rest for 2000 steps at strength 1.5 (simultaneous), or 10
  trials of A alone for 30 steps, A and B for 70, rest for 300 (staggered), as in experiment 02. The mean
  A-B link, and the activity of B's units after a 60-step cue of A (recall).
- **B. Concepts taking turns.** Two familiar concepts presented together at 0.7 for 3000 steps, with
  learning: they take turns, as in experiment 01. The A-B link at the end and the states formed.
- **C. A thought, then a perception.** A successor link W -> X is set by hand. A 30-step cue of W lets X
  follow with no input (a thought), and as soon as X's state ends, P is perceived for 100 steps. The
  successor link X -> P should stay 0, since P doesn't follow X in the world. As a check that perception
  is still learned, Q is perceived and then P, and the link Q -> P is read.

Conditions: the gate (as before, one channel); the gate with the recorder cleared after the thought, as
the agent does (C only); residual plasticity; and **always**, two channels with links changing at any
time at full rate (the residual's lesion). 20 seeds; means with standard errors.

| Probe | Measure | Gate | Gate, cleared | Residual | Always |
|---|---|---:|---:|---:|---:|
| A, simultaneous | A-B link | 1.000 ± 0.000 | | 0.874 ± 0.000 | 0.371 ± 0.001 |
| A, simultaneous | Recall of B | 0.992 ± 0.000 | | 0.973 ± 0.001 | 0.000 ± 0.000 |
| A, staggered | A-B link | 0.615 ± 0.000 | | 0.998 ± 0.000 | 0.100 ± 0.000 |
| A, staggered | Recall of B | 0.009 ± 0.000 | | 0.993 ± 0.000 | 0.000 ± 0.000 |
| B | A-B link | 1.000 ± 0.000 | | 0.000 ± 0.000 | 0.820 ± 0.002 |
| B | States | 8.0 ± 0.0 | | 14.0 ± 0.0 | 10.0 ± 0.0 |
| C | X followed W | 1.00 | 1.00 | 1.00 | 1.00 |
| C | Thought -> P | 0.050 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.050 ± 0.000 |
| C | Q -> P | 0.050 ± 0.000 | 0.050 ± 0.000 | 0.049 ± 0.000 | 0.050 ± 0.000 |

Standard errors near 0 mean the seeds hardly change these runs: the concepts are orthogonal and noise is
low, so seeds differ only by the jitter of the replicas and the noise of the units. The table says these
are the same outcome in every seed, not that the effects are precisely known in general.

- **All three consequences hold in these probes.**
  - A first binding forms from a surprise (0.87 simultaneous, 1.00 staggered). Staggered training does
    better than under the gate, whose link (0.62) never lets A recall B (0.01).
  - Two concepts taking turns no longer bind (0.00 against 1.00), and go on alternating (14 states,
    against 8 under the gate, where the bound pair ends pinned: known problem 3).
  - A thought leaves no successor link to what is perceived next, without clearing the recorder, while a
    perceived succession is still learned (0.049).
- **The residual is what does it, not learning at any time.** Always-on learning binds the alternating
  pair (0.82), learns the thought as leading to P (0.05), and gives weaker first bindings with no recall.
  Its links grow more slowly because depression and decay act all the time.
- **What C16 also asks is untested.** Attention isn't built, so "attention alone doing as well" can't
  be run. And the claim that the recorder need not be cleared is shown in a probe, not in an agent: the
  agents of experiments 08 to 10 still use the gate and one channel, and moving them would need the
  world's settings tuned again.
- **The costs the essay names come with it.** The system learns nothing from its own thoughts, and
  nothing from an input it already predicts, however often it is seen.

Functional markers only (§9.3, §9.4). Running time: 12 s.
