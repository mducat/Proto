# L107: signs in an order

`experiments/lif/14_communication/l107_signs_ordered/` (text form, on `lib/signs`; two agents of 245 populations each).

**State (2026-12-15): a short report on the first twelve report seeds (GPU, `results/l107_signs_ordered_gpu.txt`, rows
in `.json`); not checked against Brian2. Before it, eight tuning seeds on the GPU.**

L104 to L106 agree on single signs, made one at a time. Here two signs are made one after the other, and the order
says which object has which role. It is the first step toward the open question of the synthesis (a convention for
relations, not only for objects).

## The game

First L104's game, 100 rounds: one object, one sign, the listener points, both are told of a success.

Then 40 scenes of two objects of the five, one that acts and one acted on (a key and the door it opens). The speaker
makes two signs, one after the other; the listener points to an object for each and keeps it under a role; both are
told when each role holds the right object. The signs are the ones agreed for the objects alone: nothing in a sign says
a role. The same two objects the other way round are another scene, told with the same two signs.

## What the network does (added to `lib/signs`)

- *The order*: one choice in each agent, the role the first word is for. It comes from a synapse that a success wrote
  and, while none is written, from the agent's own noise. The second word is for the other role.
- *The speaker* holds the scene in two sets of latches, one a role. At each word it loads the object of the role whose
  turn it is as `lib/signs`'s object seen, so the word is made as a single sign is, by the same synapses.
- *The listener* points for each word as for a single sign, by the same synapses, and keeps the object under the role
  whose turn it is.
- *A success*: each agent has kept its sentence (the signs made, the objects pointed to). Both go through it again,
  word by word, while the success is told. So the synapses of each word are written apart, as in L104, and the role
  that led is written with them.

Nothing is given of the order: the two agents draw theirs apart, and agree when a sentence first succeeds.

## Conditions

- `ordered`: as written.
- `order not kept`: the order's synapses cut in both agents (`lead_kept.bind`), so each draws its order at every
  sentence. The words are untouched.

## Short report (report seeds 100 to 111, GPU)

Over the last twenty sentences, but for the last three columns:

| condition | single signs, last ten | understood | the two objects, either role | roles exchanged | first sentence understood | scenes never shown |
|---|---|---|---|---|---|---|
| ordered | 0.95 ± 0.03 | 0.98 ± 0.01 | 0.98 ± 0.01 | 0.00 ± 0.00 | 1.75 ± 0.33 | 0.92 ± 0.04 |
| order not kept | 0.95 ± 0.03 | 0.47 ± 0.04 | 0.92 ± 0.05 | 0.45 ± 0.04 | 1.75 ± 0.33 | 0.46 ± 0.05 |

(Mean ± standard error over the twelve seeds. Understood: each role holds the right object. Scenes never shown: after
the first sentence understood, the sentences whose scene, in that order, had not been shown before.)

- *The order is agreed at the first success and never lost*: on the twelve seeds no sentence of the last twenty has its
  roles exchanged (0 of 240), and ten seeds understand all twenty. The four sentences lost (three on seed 100, whose
  single signs were at 0.6, one on seed 108) are a word misunderstood, not the order.
- *Without the order kept, the words pass and the roles are at chance*: the two objects are the right ones in 0.92 of
  the sentences, in the right roles in half of those (0.51 ± 0.03).
- *It takes a sentence or two*: the first sentence understood is the first on seven seeds, the second on three, the
  fourth on two.
- *It carries to scenes never shown*: 0.92 ± 0.04, nine seeds of twelve at 1.00; the losses are on seeds 100, 104 and 108, where
  words were still being agreed (whether each was a word or the order was not separated for those sentences). A scene
  never shown includes the reverse of one shown: the same two signs the other way round.
- *The convention differs by seed*: the first word is for the object that acts on five seeds, for the one acted on on
  seven.

## First runs (tuning seeds 0 to 7, GPU; not a report)

| condition | single signs, last ten | understood | the two objects, either role | roles exchanged | first sentence understood | scenes never shown |
|---|---|---|---|---|---|---|
| ordered | 0.88 ± 0.04 | 0.88 ± 0.07 | 0.88 ± 0.07 | 0.00 ± 0.00 | 4.12 ± 1.22 | 0.80 ± 0.07 |
| order not kept | 0.88 ± 0.04 | 0.45 ± 0.06 | 0.86 ± 0.06 | 0.41 ± 0.05 | 4.12 ± 1.22 | 0.39 ± 0.05 |

It ran as first written (seed 0 alone first, then these). Three seeds of eight took the object that acts first.

## Predictions

- *The order costs one success*, the words many: a convention with two values is agreed as soon as a sentence
  succeeds, so in one or two sentences once the words are known (1.75 ± 0.33), against about sixty rounds for five
  words (L104).
- *An error of order is an exchange of roles*, with the right objects (0.45 of the sentences without the order kept,
  none with it); an error of word puts a wrong object under a role and leaves the other right.
- *A sentence is understood no better than its words*: understood follows the single signs, seed by seed.
- *The order is arbitrary*: both conventions arise (5 and 7 of 12).

## Limits

- *The protocol gives the time of each word* (`beat`) and the ticks (load, speak, choose, keep, rehearse), and draws
  the noise, as in L104. A place in the sentence is a time the protocol marks, not one the listener counts.
- *The words come first, alone*: the scenes begin once the single signs are agreed. Agreeing on words and order
  together from scenes of two objects was not tried.
- *Two roles, two words, every scene the same form*: the order has two values. No sentence of another length, no word
  for the relation, no role left out.
- *The roles are given to the speaker by the world* (which object acts), and the listener's understanding is judged
  on the two objects it holds, not on an action.
- *Fixed speaker and listener*; nothing is unlearnt.
