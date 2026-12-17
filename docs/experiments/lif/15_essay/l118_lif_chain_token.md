# Experiment L118: a chain of relations kept under a token (`experiments/lif/15_essay/l118_chain_token/`)

**State (2026-12-16): reported on twelve report seeds (GPU). A question followed once is kept under a sign's token
and called again by showing the sign: 120 questions called of 120 right, on the thing it was kept from (12 of 12),
on a thing it was never asked of (12 of 12), with three chains kept under three signs and called in any order (60 of
60), a chain called and one word told after it (12 of 12), and that longer question kept in turn under one sign (12
of 12). A sign under which nothing was kept calls nothing (0 of 12). With nothing bound no sign calls anything (0 of
120); with the chains not kept by token, a chain that is the start of another gives the other's answer (0 of 12, 24
of 60). Checked on Brian2 (report seeds 100 to 107, `whole` and `no chain`): no measure differs from the
GPU's by two standard errors; one question lost on Brian2 of 112 (below).**

A question is a chain of relations, told word by word, held in slots and followed (L70 to L80). Once followed it is
gone: L72 keeps its answer on the thing it was asked of (one thing, one step next time), L73 keeps one chain as the
definition of one name, in latches of the slots. Here the chain itself is kept as a thing among things. An object
stands for it (a sign), with a token as a key or a door has one, and the chain is bound to that token: "whose key
opens it" becomes one symbol, which can be shown instead of telling the chain, applied to anything, extended by a
word, and kept again as part of a longer one. A functional marker (essay §9.3): a pattern of the slots bound to a
token.

## What is added (`circuit.net`, L110's line and two parts on `lib/held_question_synaptic`; 14 tokens)

- **An echo of the question.** A slot's relation is emptied as its step is taken; a latch beside it (`echo`) keeps
  what the slot was told until the question is cleared. A question that was followed can still be kept.
- **The chain bound to a token.** The slots' pattern (three slots of eight relations) appears on a layer every
  token's port reaches (`chain`). Told `keep` with a sign in view, the sign's token fires its port and the synapses
  from it to the units lit are written (`<~`, as a token's links are). Any token has such a port: a sign is an object
  like another.
- **Called.** Told `recall` with the sign in view, the port fires alone, the layer shows the pattern and each slot
  takes its relation as if it had been told. The sign is let go, a thing is shown, and the question starts.

Nine lines of logic. What is kept is the chain, not its answer: nothing of the thing it was followed on is in it.

## The trials (`circuit.protocol`)

L80's world and facts and three signs (objects with nothing of their own), one session a seed:

- *unkept*: a sign called before anything is kept under it, then door 1 shown.
- *told*: "who owns what opens door 1" told word by word (two relations); kept under sign X.
- *same*, *reused*: X called, then door 1; X called, then door 2, of which the question was never asked.
- *second*: "what opens door 2" (one relation) told and kept under Y; Y called, then door 1. Y's chain is the start
  of X's: kept together they would give X's answer.
- *composed*: X called, then one word told (`at`), door 1: three relations from one sign and one word. Kept under Z.
- *chunk*: Z called, door 1.
- *apart*: X and Y called again, on both doors, once two then three chains are kept (five questions).

Controls: `no chain` (a token's port of chains never fires) and `one chain` (every token keeps and calls, whichever
is in view: the chains are one).

## Report (twelve report seeds 100 to 111, GPU; `results/l118_chain_token_gpu.txt`)

Means over seeds ± standard error; every seed gives the same counts, so the errors are 0 but for the times. Circuits
`whole` a06bfa140c4c, `no chain` e58ebaaa3a34, `one chain` 144deec0264c.

| | `whole` | `no chain` | `one chain` |
|---|---|---|---|
| told word by word | 1.00 (36 of 36) | 0.97 ± 0.03 (35) | 1.00 |
| a sign with nothing kept gives the first chain's answer | 0.00 (0 of 12) | 0.00 | 0.00 |
| called, the thing it was kept from | 1.00 (12 of 12) | 0.00 | 1.00 |
| called, another thing | 1.00 (12 of 12) | 0.00 | 1.00 |
| a second chain, the start of the first | 1.00 (12 of 12) | 0.00 | 0.00 (0 of 12) |
| each its own, two then three chains kept | 1.00 (60 of 60) | 0.00 | 0.40 (24 of 60) |
| a chain called and a word told | 1.00 (12 of 12) | 0.00 | 1.00 |
| that question kept and called by one sign | 1.00 (12 of 12) | 0.00 | 1.00 |
| ms, two relations: told / called | 1667 ± 7 / 1650 ± 8 | | |
| ms, three relations: told / called | 2400 ± 18 / 2400 ± 18 | | |

Eight tuning seeds before the report: 111 questions of 112 in `whole` (one loop that did not end), the controls as
here.

In `one chain` the first chain is called rightly while it is alone; once a second is kept every sign calls both
together, and the shorter one is lost in the longer (Y gives the owner, then the house, where it should give the
key). In `no chain` a sign called leaves the slots empty and the loop ends at once (60 ms).

## Checked on Brian2 (report seeds 100 to 107, 2026-12-17)

`run L118 --full --only "whole,no chain"` without `--gpu`, `L118_N=8`, four processes at once (`PROTO_WORKERS=4`;
8 h 24 min, about 2 h a job of 73 s simulated; `results/l118_chain_token_brian2.txt`, rows in `.json`), compared seed
by seed with the GPU report's rows (`experiments/lif/08_tokens/crosscheck_rows.py`,
`results/l118_chain_token_crosscheck.txt`). No measure and no gain over `no chain` differs by two standard errors.
In `whole` Brian2 answers 111 questions of 112 (the GPU 112): on seed 105 the chain called and extended by a word
(`composed`) did not end its loop before the window closed, as one loop on the tuning seeds did on the GPU; not
traced further (a timeline on Brian2 costs hours). The times agree to the step: two relations told 1650 ± 9 ms and
called 1641 ± 8 on Brian2, 1663 ± 8 and 1644 ± 10 on the GPU on the same seeds; three relations 2375 and 2381 against
2375 and 2388. In `no chain` every question that needs a chain kept fails on both (0 of 80), and a sign called
ends the loop at once (53 ± 3 ms against 66 ± 7). `one chain` was not run on Brian2 (it shares `whole`'s circuit
but for the token's port).

## Predictions

- **A chain called costs what a chain told costs to follow.** From start to end the loop takes the same time (1650
  ± 8 ms against 1667 ± 7 for two relations, 2400 for three): the sign saves the telling (one sign for two or three
  words), not the steps. L72's stored answer saves the steps (one step) for the one thing it was stored on; the two
  are different economies, and a chain called leaves no answer stored unless it is named.
- **A chain applies to what it was never followed on** at once and without loss (12 of 12): what is kept holds no
  trace of the thing.
- **Chunks nest without getting deeper.** A chain called and extended is kept as one flat chain of three relations:
  calling it does not call the first sign. So a chunk does not change when the chain it was built from is kept anew
  under its sign, and the depth of nesting costs nothing at recall; the length is bounded by the slots (three).
- **Kept by token or not at all apart.** Without the token's own port, two chains are their union: errors are then
  the longer chain's answer given for the shorter, never the reverse.

## What was traced

- **A name of the circuit replaced a library's population.** The part first named its gates `kept[q]`, a name
  `lib/tour_walk` uses for the tokens found again; written by index in a loop, it silently replaced eight of them,
  and a link to a token found again was no longer written (every question through the keeper lost, as logic and in
  spikes alike). The language should refuse it (`docs/tech_debt.md`).

## Limits

- The words `keep` and `recall`, and the sign to show, are the protocol's: the network does not decide that a chain
  is worth keeping, nor reach for a sign by itself. L111's rule (write what was not predicted) or L113's doubt could
  decide it.
- The sign is shown before the thing, in two moments: one object is held at a time.
- A chain is at most three relations (the slots), with no branch, no condition and no thing in it ("whose key opens
  *this* door" cannot be kept).
- Nothing is asked about a chain: which sign holds a given chain, whether two signs hold the same, how sure it is.
  The sign's token can hold links as any token (a doubt, L114), which is not used here.
- A chain is kept whole over what the sign held before, added to it: keeping twice under one sign gives the union.
  No sign is cleared.
- Not said to another agent (L115's naming would carry the sign, not the chain).
- L110's line is copied in (`docs/tech_debt.md`).
