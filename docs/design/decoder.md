# The decoder: reading what a network holds without its names

A learned network has no names: nothing says which cells are a token, or which synapses a fact. This tool reads them. It
is built on networks whose answer is known, as `emergent_circuits.md` asks ("As a test bench for the decoder"): a wired
circuit with its names removed, then learned ones. Code: `src/proto/lif/decode/`.

**What it is given.** The cells in an order drawn at random, every synapse with its weight, which synapses a rule can
write, and which cells are driven together from outside (numbered channels, their numbers drawn too). No population, no
area, no name, no moment of writing. The answer is kept apart (`record.Key`) and used only to score.

**What it gives back.** Tokens (groups of cells) and links: from a token, by an input channel, to a token.

## Two readers, by where the memory is

| | `written.read_synapses` | `probed.read_state` |
|---|---|---|
| Memory in | synapses a rule wrote (L80's rule: S03) | the cells a wired network keeps on (latches: L62) |
| Reads | the synapses alone, no spike | the wiring, and each cell's rate over 200 ms |
| A token is | cells all bound to each other, in areas bound both ways | one copy of a repeated module |
| A link is | cells written on by a token and a channel, and onto a token | what a copy and a channel light together, that neither lights alone |

**Written synapses.** Cells that can be bound to the same classes of cells are one area. In an area, a write joins every
cell on to every other, so what is stored is a clique; the cliques that explain the most synapses are kept. Cliques of two
areas written onto each other both ways are one token. In the other areas, each triple (token, channel, token) is
given the cells that have all three written; the largest is taken, what it explains is set aside, and so on.

**State.** Cells that share their sources and targets are one population. The network is reduced to one rate a population,
from its synapses and the neuron's own rate curve, and probed: hold a population on, turn a channel on, see what lights.
The same probe with the state wiped tells what was *stored* from what is *wired*. A token is then a copy from which a
stored step leads to another copy from which a step can be taken again.

## Bench

- **Wired**: L62, 41,160 neurons in 1,931 populations, stopped after its first path is shown: five things (two of them
  the same object), four links. Control: the same network read with its state wiped.
- **Learned**: S03.1 at 6 to 48 things and as many facts, each written both ways, and twelve things in pairs that share
  three features of four; S03.3 `dealt`, whose cells were assigned from outside. S03's probe is taken out. Control: as many synapses written
  between each two populations, which ones drawn by lot.
- **Scores.** *Tokens*: things for which one token read shares half its cells or more. *Links*: of the facts **as the
  network wrote them** (between the things whose cells were on at the write), the share read; *false links*, of those read, the
  share that is none of these. *As meant*: facts written between the things the protocol meant. *Foretold*: the network's own answers to
  S03's questions, compared with where the links read lead, for its right answers and for its wrong ones.

Thresholds were set on tuning seeds 0 to 2.

## Expected on the report seeds, written before the run

Seeds 140 to 151 (`MORE_REPORT_SEEDS`: S03 has read the first set), once, 12 seeds a condition.

1. Wired: all tokens and links and no false one on 11 seeds of 12 at least; with the state wiped, nothing.
2. Learned, 6 and 18 things: tokens and links 0.98 or more. 24: 0.93 or more. 36 and 48: links between 0.55 and 0.85.
3. `dealt load 48`: links 0.97 or more, so the losses at 48 come from which cells were recruited, not from the load.
4. By lot: no token and no link.
5. Things that look alike: links 0.95 or more, facts as meant fewer (0.75 to 0.95), and most of the network's wrong answers
   foretold: those facts were written on the twin. At 36 and 48, most wrong answers are not foretold.

## Results, learned network (S03), report seeds 140 to 151

    python -m proto.lif.decode recruited --seeds 140:152 --report --save results/decoder_recruited_gpu.json

19 min on the GPU simulator, not checked on Brian2. Mean ± standard error over 12 seeds (`results/decoder_recruited_gpu.txt`):

| Condition | Tokens | False tokens (number) | Links | False links | Facts as meant | Right answers foretold | Wrong answers foretold |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 things | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 333 of 333 | 0 of 3 |
| 18 things | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.01 ± 0.01 | 0.99 ± 0.01 | 364 of 365 | 0 of 19 |
| 24 things | 0.99 ± 0.01 | 0.08 ± 0.08 | 0.96 ± 0.02 | 0.07 ± 0.02 | 0.93 ± 0.02 | 315 of 333 | 7 of 51 |
| 36 things | 0.92 ± 0.01 | 0.33 ± 0.19 | 0.79 ± 0.04 | 0.34 ± 0.04 | 0.81 ± 0.03 | 216 of 266 | 31 of 118 |
| 48 things | 0.81 ± 0.02 | 1.00 ± 0.28 | 0.63 ± 0.03 | 0.51 ± 0.02 | 0.72 ± 0.02 | 147 of 194 | 28 of 190 |
| 12 things, pairs alike | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.93 ± 0.02 | 347 of 350 | 19 of 34 |
| 48 things, cells dealt | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 369 of 369 | 0 of 15 |

With as many synapses written by lot: no token and no link, in every condition and seed.

Predictions 2 to 5 hold. What they say:

- **Up to 18 things the reader gives back the whole store**, and following what it read foretells nearly every right answer.
- **The loss at 36 and 48 is the recruitment's.** The same load on cells dealt from outside is read whole. Recruited, sets
  of cells overlap, and the reader mixes them.
- **Two kinds of error can be told apart.** With things that look alike, 19 wrong answers of 34 are where the links lead:
  the fact was written on the twin, and the network recalls faithfully what it stored wrongly. At 18 things and dealt
  48, none of the wrong answers is in the links: the fact is there and the recall fails.
- At 24 to 48 the reader's own errors mix with the network's: there a wrong answer that is not foretold proves nothing.

## Results, wired network (L62), same seeds

    python -m proto.lif.decode wired --seeds 140:152 --report --save results/decoder_wired_gpu.json

13 min. Mean ± standard error over 12 seeds (`results/decoder_wired_gpu.txt`), against what the protocol showed:

| | Populations | Tokens | False tokens (number) | Links | False links |
|---|---:|---:|---:|---:|---:|
| Read in its state | 1.00 ± 0.00 | 0.97 ± 0.02 | 0.00 ± 0.00 | 0.94 ± 0.04 | 0.00 ± 0.00 |
| State wiped | the same | 0 | 0 | 0 | 0 |

**Prediction 1 fails as written**: all is read on 10 seeds of 12, not 11. Three links of 48 are missing: one on seed 141, two
on seed 147. Looked into after the report, they are links the network does not hold in a usable form:

- Its own answers, one path of six questions a seed: on seed 141 it answers one, two and three steps and stays silent at
  the fourth, whose link is the one missing. On seed 147 it stays silent at every question that has an answer; the first link is missing,
  and all start there. (That seed's other missing link, the third, no question tests by itself.)
- In the reduced network, the pattern read back for the next token has a unit too many (141), or one weak or stray (147).
- On the ten seeds read whole, 39 of the 40 questions with an answer are answered right.

So the reader told, before any question, which one the network would miss. One wrong answer it did not foretell (seed 144, two steps;
three and four steps right): a recall error, with all links there.

**A correction of the score.** The first run counted seed 149 as wholly wrong (tokens 0.88 ± 0.08, links 0.85 ± 0.09):
the reader had named each token by the population `current_in_k`, which belongs to module k and which the score did not
list. It was added and the 12 seeds run again; the reader did not change.

## Limits

- `read_synapses` needs what S03's store has: assemblies bound within themselves, a token over two areas tied both ways, links with
  cells of their own. Another store (S09's, L80's) must be tried before it is trusted.
- `read_state` was tried on one circuit, L62, on the first path of each seed. It looks for copies of a module (3 to 64) and for steps
  from copy to copy; a wired circuit without such copies gives nothing.
- Links are read by input channel: the experimenter's knowledge of which cells are driven together is used, and for
  `read_state` the neuron model and each cell's drive too.
- What a link *means* is not read: only that this input leads from this token to that one.
- Past 18 things for 800 cells an area, a link read may be false (0.34 at 36, 0.51 at 48).
- Not checked on Brian2.
