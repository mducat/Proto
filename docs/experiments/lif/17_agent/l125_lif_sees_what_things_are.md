# Experiment L125: one agent sees what things are (`experiments/lif/17_agent/l125_sees_what_things_are/`)

**State (2026-12-17): done, reported on the first 12 report seeds (GPU). Not checked on Brian2.**

In L123 and L124 what a thing is, is told: the kind is shown beside it with an input for `is a`. Here it is seen:
step 3 of the one agent. L124's network (`lib/agent_looks`) takes L82's eye with L84's clean-up, and lib/kinds's
kinds known by their traits; 248,924 neurons.

## The world (`circuit.protocol`)

L124's (nothing is shown unless the network looks), with two changes. At the start, beside the three things and
the two keys in view, the two kinds STORE and KEY are taught: each shown once as an image, with the word `kind`.
And a look at a store or a key is answered by its image (16 by 16 pixels: its kind's three parts, drawn again at
each look), not by its kind and an input for `is a`. A look at a thing still shows the store it is kept in, at
the kind STORE that a key opens it, at the kind KEY nothing.

## What is added to the network (`circuit.net`)

1. **The eye** (L82.1's two layers, trained apart; its output cleaned as in L84.1: a trait is the look relayed
   for each part glimpsed over a floor).
2. **Kinds known by their traits** (lib/kinds's lines, on this network's names): a kind taught keeps its traits
   in synapses from the look; a thing looked at that lacks none of a kind's traits stores `is a` to it, by the
   write every link uses.
3. **The thing seen answers its kind's call**: while its kind is read, its port for L119's listing is written
   from the kind's identity, so that a question ending on the kind lists it, as a thing whose kind was told.
4. **An image that resembles nothing is looked at once more.** A look at an image that ends with no kind
   recognised does not mark the token: it stays to look at, and another image of it comes. A second look marks it
   whatever it gave.

Nothing else changes: the needs, the question kept as a chain, the relations not named, the suppositions, the
doubt, the beliefs, curiosity and the need that yields are L123's and L124's.

## Controls

- **blind**: the image reaches nothing (the pixels cut from the eye).
- On the `extra` line, **noisy**: degraded images (contrast 0.8, noise, pixels dropped: L84.1's).
- What it is stated against: L124, the same episodes with the kinds told.

## Measures

L124's, and *sorted*: at each image looked at, the kind read is the thing's; *again*: looks made a second time.

## Results (12 report seeds, 100 to 111, GPU; `results/l125_sees_what_things_are_gpu.txt`)

Means over the seeds, ± one standard error. L124's line is its own report (the kinds told), for comparison.

| condition | sorted | first | looks before | seconds before | things looked at | looks again | served (2 to 6) | made | order | told | learned |
|---|---|---|---|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 8.00 ± 0.00 | 66.82 ± 0.40 | 10.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.92 ± 0.08 | 1.00 ± 0.00 | 0.97 ± 0.03 |
| blind | 0.00 ± 0.00 | 0.00 ± 0.00 | 15.00 ± 0.00 | | 10.00 ± 0.00 | 5.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 |
| noisy (`--all`) | 0.81 ± 0.06 | 0.75 ± 0.13 | 9.25 ± 0.51 | 69.03 ± 1.15 | 10.00 ± 0.00 | 1.00 ± 0.33 | 0.68 ± 0.09 | 0.68 ± 0.09 | 0.42 ± 0.15 | 0.97 ± 0.03 | 0.67 ± 0.09 |
| L124 (kinds told) | | 1.00 ± 0.00 | 8.42 ± 0.23 | 69.56 ± 1.67 | 10.00 ± 0.00 | | 0.97 ± 0.03 | 0.97 ± 0.03 | 0.92 ± 0.08 | 1.00 ± 0.00 | 0.94 ± 0.06 |

- **What things are is seen, and the agent does as well as when it is told**: every image looked at is sorted
  into its kind (60 of 60 looks), the need pressing with nothing known is met on 12 seeds of 12 after 8 looks, the
  other needs on 60 episodes of 60 with the suppositions the doubt says, three needs at once in order on 11 of
  12, the key that opened each store named on 0.97 ± 0.03. One question of 180 lost (seed 100, not traced).
- **Blind, the world is still found and nothing can be done with it**: the ten things are looked at, the five
  images twice each (15 looks), where each thing is kept is answered (36 of 36), and no need is met: a question
  that reaches a store climbs to no kind.
- **Degraded images** (never trained for here): 0.81 ± 0.06 of looks sorted, one look made again a seed, the
  first need met on 9 seeds of 12 and the later episodes on 0.68 ± 0.09. A thing not sorted after its second look
  is not looked at again, and a need whose key is not known as a key cannot be met.

On tuning seeds (0 to 5, `whole`): 88 questions of 90, sorted 0.97 ± 0.03, first need met 6 of 6 after 8.33 ± 0.33
looks (one image looked at again on one seed).

## What it predicts

- **Seeing costs little time over being told**: a look at an image takes 2.97 ± 0.04 s to the next against
  2.83 ± 0.03 s (L124), and the first need is met in 66.8 ± 0.4 s against 69.6 ± 1.7 s.
- **A look that recognises nothing is paid by one more look, never by more**: 5 looks again when blind (one an
  image), 1.00 ± 0.33 a seed on degraded images, none on clean ones.
- **What is lost with a kind not seen is the acts that go through the kind, not the facts**: blind or with a key
  not sorted, where a thing is kept is still answered (0.97 to 1.00), and the need that needs that key is not met.
- **The errors of the eye become errors of the agent whole**: on degraded images the share of episodes served
  (0.68) is close to the chance that both the store and the fitting key were sorted (0.81 squared, 0.66).

## What was traced

- **A thing sorted late did not answer its kind's call.** The kind is read during 150 ms in lib/kinds and L84.1;
  when a part came late the kind was recognised as that window closed, the link `is a` was written and the port
  for the listing was not. The look waits 300 ms before the kind is read, for 250 ms.
- **A latch left on thwarted the next need** (`at_a_loss`, cleared by the next question's wipe, 150 ms too late):
  the need that follows was held off before it asked. The event is used (`none_left`), and a need held off is
  let go at the episode's end (`lib/agent_looks`; L124's own copy has both faults).
- **A fourth part on a glyph loses one of the kind's** on some glyphs, at every look (the eye was trained on
  kinds of three parts): things here show their kind's parts only.
- **The call must come by the bus the port was written from**: the listing's call (the token the loop is on)
  is put on the bus of the kind resembled.

## Limits

- The eye is L82's, trained apart from the network, on glyphs; a thing's image is its kind's parts (no part of
  its own, see above). Things that meet a need are never looked at as images.
- The kinds are taught, each from one image, by the protocol, before anything else.
- What stands with a thing (its store; for STORE, that a key opens it) is still shown by the world as a fact.
- The doubt read from the workspace's competition (L113, L114) is not here: the look made again is decided by
  the kinds (none resembled), not by a competition.
- L124's and L123's limits stand.
