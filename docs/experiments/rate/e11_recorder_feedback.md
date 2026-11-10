# Experiment 11: the recorder's feedback (`e11_recorder_feedback.py`)

Roadmap step 1, for claim C9 (§5.3): the recorder's feedback changes which states form next. The
recorder keeps a decaying trace of recent states and feeds it back to every unit (`feedback_gain`
0.05, `trace_decay` 0.999). Experiments 01, 03 and 04 always ran with it in place. Here their measures
are run again with the feedback removed (gain 0, the lesion) and raised four times (0.2), on the same
seeds. Only the feedback changes: the recorder still logs states, so successor links are learned as
before.

- **A. Ignition** (e01): the weakest 30-step pulse that ignites a state, over strengths 0.30 to 0.50.
- **B. Succession** (e01): two sustained inputs for 3000 steps; states and their duration.
- **C. A stream with no input** (e03): six unrelated concepts, arousal 0.8, noise 0.05, 4000 steps;
  states, concepts reached, a state repeating the one before it, and how often a state returns to a
  concept held in one of the three states before it.
- **D. Chains** (e04): a cue on A gives exactly A B C D E after 5 and 20 trials; with no input after
  20 trials, the share of transitions that are steps of the chain (arousal 0.8).

20 seeds per condition; means with standard errors.

| Probe | Measure | Intact (0.05) | Lesioned (0) | Four times (0.2) |
|---|---|---:|---:|---:|
| A | Ignition threshold | 0.40 ± 0.00 | 0.40 ± 0.00 | 0.40 ± 0.00 |
| B | States | 14.00 ± 0.00 | 15.00 ± 0.00 | 12.05 ± 0.05 |
| B | Duration (steps) | 178.4 ± 0.1 | 162.4 ± 0.1 | 211.1 ± 0.1 |
| C | States | 17.00 ± 0.00 | 17.05 ± 0.05 | 15.35 ± 0.11 |
| C | Concepts reached, of 6 | 3.45 ± 0.14 | 6.00 ± 0.00 | 2.00 ± 0.00 |
| C | Repeats the state before | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| C | Returns to one of the last 3 | 0.72 ± 0.05 | 0.00 ± 0.00 | 0.93 ± 0.00 |
| D | Exact chain after 5 trials | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| D | Exact chain after 20 trials | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| D | Transitions along the chain | 0.29 ± 0.02 | 0.38 ± 0.01 | 0.44 ± 0.02 |

Standard errors near 0 mean the seeds hardly change these runs: the concepts are orthogonal and the
noise is low, so seeds differ only by the jitter of the replicas and the noise of the units.

- **C9 holds, and the effect is large where nothing else drives the states.** With no input, the
  stream without feedback never returns to a recent concept (0.00) and goes through all six concepts
  in turn. With it, 0.72 of states return to a concept held in the last three, and the stream keeps to
  3.45 concepts; four times the gain closes it on two concepts (0.93). So the feedback is what makes
  the stream depend on what came before it: without it the stream is a fixed cycle set by adaptation.
- **Under input the feedback only stretches states.** It lengthens a state held under sustained input
  by about 10% per step of gain (162, 178, 211 steps), and leaves the ignition threshold and the
  learned chains unchanged.
- **The feedback pulls against chains when nothing cues them.** Spontaneous transitions follow the
  chain more often without it (0.38) than with it (0.29). The four-times condition is higher again
  (0.44), so the effect is not monotonic, which was not traced.
- The lesion is not a stream "with no recorder": states are still logged and successor links still
  learned. It removes only the feedback.

So C9's falsifier ("no measurable difference with the feedback removed") is not met. The feedback's
effect is the one the essay names, a stream that depends on its past, but at the current gain it also
narrows the stream to a few concepts, and whether that is a bias toward recent content or a trap
depends on a gain that was never tuned for it.

Functional markers only (§9.3, §9.4). Running time: 30 s.
