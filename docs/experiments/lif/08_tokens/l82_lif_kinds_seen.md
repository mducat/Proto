# Experiment L82: kinds seen (`experiments/lif/08_tokens/l82_kinds_seen/`)

In L81 a thing's traits reach the network as localist inputs of the world: `trait[f]`, 20 neurons at 100 Hz while
the thing is looked at. Here they are read from an image by a spiking eye, so that a session runs from pixels to an
answer: a kind is taught from one image, a thing is seen, its kind deduced (L81), a fact of the kind read for it
(L69). Design and options: `docs/design/perception.md`. What this adds to the claims of L53 to L81 is small (they are
about what is done with the traits); what it adds is an end to end demonstration, and an interface that is no longer
clean: traits arrive late, graded and sometimes wrong.

## The images and the eye

A thing is an image of 16 by 16 pixels (`proto.perception.glyphs`): a grid of 3 by 3 cells of 5 pixels, and in three
or four cells drawn at random one part each among eight (a ring, a plus, a cross, two bars, two posts, a block, a
corner, a step). Trait f is "part f is in it", so any set of traits can be drawn, as L81 draws them. An image is
degraded by a contrast (the intensity of the parts), noise (background pixels lit at random) and drop (pixels of a
part left out).

The eye (`proto.perception.eye`) is pixels, a hidden layer and the traits: an input of 4 neurons per pixel firing at
100 Hz times its intensity, 300 hidden neurons, and lib/kinds's `trait` populations; `looking`, an input on while an
image is shown, carries the biases. 1,504 neurons alone. Its matrices are trained once, offline, as a network of
rates whose units are the simulator's neurons: a neuron's rate is the rate of a motif neuron at a steady drive
(`motifs.INPUT_RATES`, extended below 12 mV), and a fast excitatory synapse of w mV from a source at r Hz gives a
drive of w r tau_ampa, an inhibitory one takes w r tau_inh (the way Hunsberger and Eliasmith 2015 train spiking
networks on the neuron's rate curve). The loss is a hinge on each side (a trait the thing has at 100 Hz or more, one
it lacks under 2 Hz); 20,000 images, three sets of three traits never shown together in training (`HELD_OUT`), Adam,
80 epochs, a minute on the CPU. The matrices are then run as spikes with no change: a new statement of the language,
`x += weights(xs, M)`, wires a matrix of the `.consts` (`matrix("eye.npz", "in")`), positive weights onto the fast
excitation, negative ones onto the inhibition. The eye keeps no Dale's law (`docs/modelling-choices.md`).

As rates, on images drawn as in training: a trait the thing has is seen 0.97 of the time (0.95 on the sets never
shown together), a trait it lacks 0.03 (0.045), a thing seen whole (every trait right) 0.81 (0.72). Without jitter:
with parts moved by a pixel in their cell a multilayer network of the same size (rectified units, as a ceiling) saw
only 0.65 of the things whole, so parts keep their place in a cell (each part has nine places).

## L82.1: the eye alone

Twenty images per seed, each shown 400 ms (L81's look), each trait read over the last 250 ms of it (seen above 50
Hz). "blind": the pixels reach nothing.

On Brian2, the 40 report seeds (`results/l82_1_eye_brian2.txt`), means with their standard error over the seeds:

| condition | a trait it has, seen | a trait it lacks, not seen | onset (ms) |
|---|---|---|---|
| seen | 0.96 ± 0.00 | 0.97 ± 0.00 | 14.1 ± 0.2 |
| blind | 0.00 ± 0.00 | 1.00 ± 0.00 | |

As spikes the eye does what it did as rates (0.97 and 0.97 on the combinations trained): the conversion loses about
a point of hits. A trait holds 14 ms after the image comes on (50 Hz over 100 ms, the onset of that window), well
inside the 150 ms lib/kinds waits before it decides.

On the GPU, the same seeds (`results/l82_1_eye_gpu.txt`): 0.96 ± 0.00, 0.97 ± 0.00, 14.0 ± 0.2 ms, the same to the
second decimal. The onset is not clean: over the first 50 ms of an image every trait it lacks fires (rejected 0.00 ±
0.00 there), up to 300 Hz, for 50 to 250 ms, before the hidden layer's inhibition settles. A circuit that reads the
traits at the onset reads every trait as seen; L82.2 shows the image 300 ms before the look for that reason.

## L82.2: L81's questions, the traits seen

L81.1's session as it is (`lib/kinds`, pinned as L81 ran it): three kinds shown once with their traits and the word
`kind` (KEY, DOOR, COIN, COIN sharing a trait with each), what is told of them, six things looked at, questions of
one or two relations about the things, answered through the kind the network deduced. Each kind and thing is now shown
as an image, 300 ms before it is looked at (the onset burst above has passed; tried on the four tuning seeds:
inherited facts 0.81 against 0.62 with the image coming with the look), and its traits are what the eye makes of it.
Conditions: "seen" (clean images); "noisy" (contrast 0.8, noise 0.04, drop 0.05: the middle of the ranges of
training); "traits given" (L81 as it was: the comparison); "blind" (the eye cut: no trait, no kind); `extra`: "very
noisy" (0.6, 0.08, 0.1: the ends of the ranges) and "no deduction" (L81's lesion, with the eye). Beside L81's
measures, each trait is read at the time lib/kinds decides (150 ms into the look: 50 Hz over 100 ms). 202,644
neurons. A lower gain on the eye's output (its traits fire up to 300 Hz where lib/kinds' inputs fire at 100) was tried
on the tuning seeds (0.6, 0.4) and left at 1: no gain beyond the noise of four seeds.

On the GPU, the report seeds (`results/l82_2_kinds_seen.txt`; stopped after 12 seeds, every contrast established),
means with their standard error over the seeds:

| condition | own fact | inherited (by the kind deduced) | two relations | other | partial (none) | ms inherited | traits seen | traits rejected |
|---|---|---|---|---|---|---|---|---|
| seen | 0.92 ± 0.08 | 0.83 ± 0.06 | 0.92 ± 0.08 | 1.00 ± 0.00 | 0.83 ± 0.11 | 1845 ± 41 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| noisy | 0.92 ± 0.08 | 0.42 ± 0.07 | 0.42 ± 0.15 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1394 ± 73 | 0.98 ± 0.01 | 0.97 ± 0.01 |
| traits given | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1976 ± 18 | | |
| blind | 0.92 ± 0.08 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 906 ± 55 | 0.00 | 1.00 |
| very noisy | 0.92 ± 0.08 | 0.27 ± 0.06 | 0.25 ± 0.13 | 1.00 ± 0.00 | 0.92 ± 0.08 | 1204 ± 65 | 0.89 ± 0.01 | 0.92 ± 0.01 |
| no deduction | 0.92 ± 0.08 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 906 ± 55 | 1.00 ± 0.00 | 1.00 ± 0.00 |

Inherited, seen against blind: +0.83 ± 0.06 on 12 seeds, p = 5e-8. From pixels to an answer the session works most
of the time on clean images: a fact of the kind, asked of a thing whose kind the network deduced from what its eye
saw, is right 0.83 of the time, against 1.00 with the traits given, in the same time (1845 ± 41 against 1976 ± 18 ms;
the failures are answered as none, sooner, which lowers the mean). Lesioned (the eye cut, or the deduction), 0.00.
Nearly every loss is an answer taken as none: no kind was deduced for the thing, or the kind was not deduced right.

Two losses are not accounted for yet:
- On clean images, the traits read at decide are right (1.00 and 1.00 at 50 Hz over 100 ms) and still 0.17 of the
  inherited facts are lost. The read is coarse: a trait of the eye fires at 100 to 300 Hz where lib/kinds' inputs fire
  at 100, and an absent one may fire under 50 Hz; `lacking = typical & !trait` sees rates, not the read. Not traced.
- With noise the loss is larger than the law below predicts from the reads: with p = 0.98 and r = 0.97 per trait,
  a thing sorted about p³ r⁵ ≈ 0.81 and its kind taught right about as often, 0.65 together, against 0.42 observed.
- "own" is 0.92 ± 0.08 in every condition with the eye: one seed of twelve loses its own fact, the same seed each
  time (a fact told of a kind before any thing is seen; not traced).

## What it predicts

A kind needs every one of its traits (lib/kinds: a kind lacking one is not resembled; a thing may have more). So with
traits seen independently with probability p, a thing is sorted with probability about p³, and a thing with two of
a kind's traits is taken for that kind when the third is made up (a false alarm, rate q): about q. A kind is taught
from one image: a trait missed then makes the kind need two traits only (things of other kinds that share them are
taken for it), and one made up makes it need four (none of its things is sorted). The times add: the eye's onset (tens
of ms) inside the 150 ms lib/kinds waits before it decides, so the questions take as long as with the traits given.

## Limits

- The eye is trained offline by gradient descent: a part not learned by the network, as the weights of every circuit
  here are set by hand. What is learned online is still only the kinds and the facts.
- Images are synthetic and the parts have fixed places in their cells; no event camera, no real data.
- No Dale's law in the eye; one hidden neuron sends single synapses of up to about 80 mV onto a trait's neurons.
- The eye's output is not at the rates lib/kinds was built on (100 Hz, clean): a stage that cleans it (a
  winner-take-all per trait, or a floor) is the obvious next step.
- The protocol draws the images (`glyphs` is in the scope of every protocol).
