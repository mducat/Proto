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
