# A perception stage: from pixels to the trait bus (design, not built)

Status: paper design, 2026-12-09. No code, no runs. Written while L81 (`lib/kinds`, `l81_deduced_kind`) was in
progress; nothing in `lib/` is changed by it.

## Why, and what it should claim

Since L53 the network receives the world as localist inputs set by the protocol: `object[k]`, `barrier`,
`takeable`, and in L81 `trait[0..7]` (20 neurons each, about 100 Hz while a thing is looked at, `LOOK_AT` = 400 ms;
a kind has three traits, a thing shows three or four). A perception stage would replace the traits with the output
of a spiking network that looks at an image, so that a session runs from pixels to an answer: a thing is seen, its
kind deduced (L81), a fact inherited (L69), a door opened (L76 to L79).

What it adds to the reasoning core is small, and the doc should say so: the claims of L53 to L81 are about what is
done with the traits, not about where they come from. What it adds to the case is an end-to-end demonstration, and
three things a reader can check that a hand-set input cannot give:

1. **The interface is honest**: traits arrive graded, late and sometimes wrong, and the core still works (or fails
   in a way that can be stated).
2. **Errors propagate by a law**: a kind needs all three of its traits over a floor (`lib/kinds`), so if each trait
   is seen with probability p independently, a kind is deduced with about p³; a trait missed gives "not known",
   a trait made up counts against (`AGAINST`) and can push a kind under its floor or, near the floor, let a thing
   with two of a kind's traits through. These are predictions of the circuit, measured against image noise.
3. **Time adds up**: the time to a kind is the eye's latency (rising as contrast falls, an evidence-accumulation
   shape) plus the core's; the core's own times (L75) stay as they were.

## Constraints from the simulator and the language

- An input is a population driven by a steady current, set by the protocol on a 50 ms grid; its rate follows the
  drive through `lib/inputs`' table (12 mV 4 Hz to 100 mV 231 Hz). A protocol can already write
  `pulse pixel[i] for LOOK_AT at r Hz`, so **a frame shown as rates needs no new construct**: one input population
  per pixel, its rate the pixel's intensity.
- A projection is random (`p`, `w` per edge). There is **no dense weight matrix** from a file. A trained eye needs
  one (`x += y with weights "eye.npz:w1"` or similar), stored and pinned by hash as libraries are, compiled to
  Brian2 `Synapses` with explicit `i`, `j`, `w`, and to the GPU's synapse lists. Circuits without it must keep their
  fingerprint.
- There is **no spike-time input**. Event-camera data (DVS, N-MNIST) needs one: a `SpikeGeneratorGroup` on Brian2
  and an injection of spikes per step on the GPU, each event onto one input neuron. More work than frames.
- The Brian2 check is cheap for the eye alone (a few thousand neurons: a bench, minutes), and is owed as for any
  result shown (`docs/tools.md`).

## Options

### Data

| | what a thing looks like | traits | for | against |
|---|---|---|---|---|
| **A. Glyphs of parts (recommended first)** | a 16×16 or 20×20 image made of 3 to 4 of 8 parts (a ring, a bar, a cross, a dot pair, a corner, stripes, a frame, a diagonal), each placed with jitter, with noise and contrast as knobs | trait f = part f present | any subset of 8 traits can be drawn, as L81 draws them (a random permutation, kinds sharing traits); combinations never seen in training can be tested; noise is a knob, so the laws above can be measured | synthetic; a reader may call it a toy |
| B. Digits as marks (MNIST) | a thing seen by 3 to 4 fixations, each a 28×28 handwritten digit 0 to 7 | trait f = digit f seen | real data; the eye stays one digit wide; fixations echo e21's scan | the traits must be latched over the fixations (a `state` per trait); "a key shows a 1, a 4 and a 6" is arbitrary |
| C. N-MNIST by saccades (event camera) | as B, from the N-MNIST recordings (34×34, two polarities, made by moving a DVS sensor over MNIST in three saccades) | as B | a real neuromorphic sensor, spikes all the way; a known benchmark (SNNs reach about 99 %) to show the eye is competent | needs a spike-time input; a larger eye; data download |
| D. dSprites / Shapes3D | one object with factors (shape, scale, colour, orientation) | one value per factor | standard factorial datasets | values of a factor are exclusive, so traits cannot be drawn freely as L81 does |

A first, B or C second once the interface works. D does not fit the trait bus as written.

### Architecture

Retina, eye, trait detectors, clean-up, in one library (`lib/eye`), each part with its lesion:

```
pixel[0..P-1]   input populations (2 to 4 neurons each), rate = intensity; for C, ON and OFF channels
  │ dense, trained
hidden          200 to 500 LIF neurons, plus an inhibitory pool (signs split, see Dale below)
  │ dense, trained
seen[0..7]      20 neurons each: the evidence for a trait, graded
  │ gated by `examine` (L81's "looking at"), over a floor; optionally a latch per trait for fixations (B, C)
trait[0..7]     the bus lib/kinds reads, at about 100 Hz when a trait is seen, silent otherwise
```

A convolutional eye would be smaller in weights but the language has no shared weights; a dense eye on 16×16 to
34×34 is small enough (below). Lateral inhibition among `seen` is not wanted: traits co-occur.

### Training

| | how | for | against |
|---|---|---|---|
| **1. Rates, then spikes (recommended first)** | train a rate network whose activation is the measured f–I curve of the simulator's neurons (a smooth fit of `lib/inputs`' table, with the membrane noise; Hunsberger and Eliasmith 2015, as Nengo-DL does), in NumPy or CuPy (no PyTorch in the venv); scale the weights to mV; run spiking with no change | quick, no new tool; it is how Eliasmith's group builds spiking perception (Spaun's vision), so it speaks his language; rate codes have time to settle in 400 ms | the projection kind must be one whose input the f–I curve describes (fast excitatory synapses, no saturation or NMDA); a gap rate to spikes, to measure |
| 2. Surrogate gradients | train the spiking network itself through time (Neftci, Mostafa and Zenke 2019) | closer to the simulator; shorter latencies possible | needs PyTorch and a copy of the LIF equations that must match both simulators; more to maintain |
| 3. Online and local | features by STDP with lateral inhibition (Diehl and Cook 2015), the trait readout by a three-factor rule with a teacher signal as the third factor (as L80's rule) | fits the project's claim (knowledge written online, by local rules) and the essay's input modules (e12, e16: units formed by the residual) | many presentations (Diehl and Cook use 60,000 images); slow on the simulator; accuracy lower; L80's rule writes whole, a readout needs graded weights |

1 for the first experiment, 3 as the step that makes the eye part of the thesis rather than a front end; 2 only if 1
loses too much in the conversion.

**Dale's law.** A trained matrix has signed weights from one population. Either split each layer's input into an
excitatory projection and an inhibitory relay pool (the negative weights routed through it, a known construction),
or accept signed weights in the eye and list it in `docs/modelling-choices.md`. The split costs about a quarter
more neurons and a few ms; recommended, since the core keeps Dale.

## The interface with the trait bus

- `lib/kinds` declares `input trait : TRAITS`. A new version of `lib/kinds` (L81 stays pinned to the old one)
  declares `bus trait : TRAITS` fed by either a world input (`told_trait`, the oracle) or `lib/eye`'s output, so
  that one circuit runs both conditions. Alternatively the language lets an experiment bind a library's input to a
  population of its own; that is the smaller change to `lib/kinds` but a larger one to the language.
- The bus must look as it does now: about 100 Hz while looking, 2 Hz or less otherwise. The clean-up (a gate by
  `examine`, a floor) sets the threshold; the floor is a knob that trades a trait missed against a trait made up, so
  it is searched with `tune` on `SEARCH_SEEDS`.
- Timing: the protocol's `look_at` turns `examine` on for `LOOK_AT` and pulses `trait[f]`; with the eye it shows
  the image (`pulse pixel[i] ... at r Hz`) for `LOOK_AT` instead. The eye's latency (expected 30 to 80 ms) eats
  into the 400 ms the kind has to be matched and written; `LOOK_AT` may need 50 to 100 ms more, a change to a value,
  not to a circuit.
- The kinds are still *shown* with their traits as in L81 (a kind looked at with the word `kind`): with the eye,
  a kind is shown as an image too. A kind is then learned from one image and recognised in others: one-shot, by
  L81's synapses, on top of an eye trained offline.

## Cost

| | inputs | hidden (with inhibitory pool) | trait detectors and clean-up | neurons | synapses |
|---|---|---|---|---|---|
| A, 16×16 | 256 × 2 = 512 | 300 + 75 | 8 × 20 + 8 × 40 | about 1,400 | about 0.2 M |
| A, 20×20 | 400 × 2 = 800 | 400 + 100 | as above | about 1,800 | about 0.4 M |
| C, 34×34 × 2 polarities | 2,312 | 600 + 150 | as above, with latches | about 3,600 | about 1.5 M |

Against 241k (L79 on synapses) to 601k neurons (L79 on latches), under 1.5 % of the network. The GPU simulator is
memory-bound (`docs/tools.md`); 1.5 M synapses is small beside the core's. Training A on a GPU or a CPU: minutes.

## Risks

- **The sim-to-training gap.** The f–I curve is measured on 20 neurons at a steady drive; inputs here are noisy and
  vary. Mitigation: train with the measured noise, check the eye alone on a bench (per-trait accuracy on the GPU and
  on Brian2) before it is joined to the core.
- **A trait made up near the floor.** `lib/kinds` is tuned on clean traits (a floor between two traits and three);
  a third trait at half strength may sit on the floor. Expect to retune `KIND_FLOOR`, `KIND_AGAINST` on the eye's
  output, by `tune`, as any value that trades one error against another.
- **Language work.** Dense weights from a file (and, for C, spike-time inputs) are new constructs in
  `proto.lif.lang`, on both simulators, with the fingerprint test kept. A few days, not hours.
- **Built in, again.** An eye trained offline by gradient descent is another part not learned by the network. Say it
  as Nengo does: the eye is a front end; what the claims are about is online. Option 3 answers it later.
- **Toy data.** A will be read as a toy. C (a real event camera) answers it, after A works.
- **GPU time.** Training is small; the experiment is L81's session plus 1 to 2 % more neurons. The Brian2 check of
  the eye alone is cheap; of the whole session it is as costly as L81's.

## A first experiment

**L82, kinds seen** (`lif/12_rules/l82_kinds_seen/`, or the first of a family `09_senses` if more follow).
L81's `1_questions` session, the traits coming from images of glyphs (A) through `lib/eye` (rates, then spikes).

Before it, without the core (no GPU needed for the first two):

1. `proto.lif.perception.glyphs`: the generator (8 parts, jitter, noise, contrast; seeded), and a split of combinations
   so that some subsets of traits are never seen in training.
2. Train the rate eye (NumPy/CuPy) on the fitted f–I curve; per-trait accuracy on held-out combinations.
3. Language: dense weights from a pinned file; `lib/eye` and its bench (`bench/eye`): per-trait accuracy and
   latency, on the GPU and on Brian2 (8 seeds).

Then L82, conditions:

| condition | what it says |
|---|---|
| `seen` | traits from the eye |
| `told` | traits given as in L81 (the oracle): the comparison every claim is stated against |
| `blind` (lesion) | the eye's hidden layer cut: no trait, every kind "not known" |
| `extra`: `noisy` | noise raised to where a trait is seen about 0.8 of the time |
| `extra`: `unseen combinations` | kinds whose sets of traits the eye never saw in training |

Measures, with standard errors over seeds: per-trait hits and false alarms; the questions of L81 right; the time
to a kind; and, beside them, the law: kinds deduced against p³ from the measured per-trait p, and errors sorted by
cause (a trait missed: "not known"; a trait made up: a wrong kind or none). Report on `REPORT_SEEDS` after tuning
the clean-up floor on `SEARCH_SEEDS`.

Order of work after it: the same on a puzzle (L79's door, the key known by its look); then C (N-MNIST by saccades,
a spike-time input); then 3 (an eye whose features are learned online).

## References to check before citing

Hunsberger and Eliasmith 2015 (spiking deep networks with LIF neurons, soft-LIF training); Eliasmith et al. 2012
(Spaun, its visual hierarchy); Orchard et al. 2015 (N-MNIST, N-Caltech101); Diehl and Cook 2015 (unsupervised STDP
on MNIST); Neftci, Mostafa and Zenke 2019 (surrogate gradients); Rueckauer et al. 2017 (conversion of rate networks
to spikes); Matthey et al. 2017 (dSprites).
