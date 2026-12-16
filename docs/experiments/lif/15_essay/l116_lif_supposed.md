# Experiment L116: a link supposed, its consequences, its drop (`experiments/lif/15_essay/l116_supposed/`)

**State (2026-12-16): reported on twelve report seeds (GPU). A link written while supposing answers questions as a
fact does (the consequence of a supposition right on 23 of 24, a believed fact asked meanwhile on 24 of 24); told to
drop it, the network answers as before it (24 of 24), the conclusion it drew under it is gone (0 of 24 still read),
a second supposition that contradicts the first is followed (11 of 12), and what is believed is as it was: 84
questions of 84 after two suppositions. With one store the first supposition stays (0 of 24 answered as before, its
conclusion still read on 15 of 24, the second supposition right on 5 of 12, believed facts 0.70 ± 0.05); dropped
there, every believed link goes with it (0 of 84).**

Everything the network holds so far is believed: a fact shown is written in the stores every question reads, and
stays; L111 wipes a rule that failed, and what it wipes was a belief. A supposition is a link the network uses
without holding it true: "if this key opened that door, whose key would open it?". It asks three things of a store:
that the link be read as any link while it is supposed, that it can be given up with all that was concluded from it,
and that what is believed is not touched by either. A functional marker (essay §9.3): a way of writing, nothing said
of entertaining a thought.

## What is added (`circuit.net`, L110's line and one part on `lib/held_question_synaptic`; 185,780 neurons)

- **`supposing`**, a latch set by a word told (`suppose`) and cleared by another (`drop`).
- **Layers of their own.** The library holds a token's links in synapses from its port onto layers every token
  shares (`trace` and three more). Each layer gets a double (`guess`...), written from the same ports by the same
  signals. While supposing, the believed layers are silent unless a relation is asked (they can be read, not
  written), and the doubles are silent unless supposing. So a fact shown, and the conclusion a question stores, are
  written on the doubles while supposing and on the believed layers otherwise; nothing else of the network knows
  which.
- **Read together.** Both sets of layers feed the buses a question reads: a question goes through supposed and
  believed links alike, in any order.
- **`drop`** puts the doubles' synapses back to 0 (the clear of `<~`, as L111's wipe). The believed layers were never
  written: nothing is undone there.

Eleven lines of logic and the four doubles; no neuron is added to a token.

## The world and the trials (`circuit.protocol`)

L80's world and facts (eleven tokens: two keys, each opening a door and belonging to someone) and a third door,
which is a door and which no key is known to open. "What opens door 3?" is then answered by its kind: a key.

- **before** (7 questions): what is believed, by one to three relations.
- **supposed**, twice, with one key then the other (the order dealt by the seed): told `suppose`, the key is shown
  and door 3 as the door it opens. Still supposing: *consequence* ("who owns what opens door 3", stored under a
  name), *recalled* (the name asked of door 3: the stored conclusion, one step), *real during* (the owner of what
  opens the other door), *recalled late*. Then told `drop`, and: *dropped* ("what opens door 3": a key, as before),
  *kept* (the name asked of door 3: is the conclusion still read).
- **after** (7 questions): those of `before`.

The second supposition contradicts the first (another key for the same door): its consequence is right only if the
first is gone.

## Controls

- `one store`: `supposing` is never set. The supposed link is written as a fact; the drop finds nothing to clear.
- `all dropped`: the same, and the drop clears every layer. What giving up a supposition costs when there is one
  store.

## Report (twelve report seeds 100 to 111, GPU; `results/l116_supposed_gpu.txt`)

Means over seeds ± standard error (questions right of those asked). Circuits `whole` 198ebd8d6758, `one store` and
`all dropped` 4ae27be1de30.

| | `whole` | `one store` | `all dropped` |
|---|---|---|---|
| before (believed facts) | 0.95 ± 0.02 (80 of 84) | 0.95 ± 0.02 | 0.95 ± 0.02 |
| consequence of the first supposition | 1.00 (12 of 12) | 1.00 | 1.00 |
| consequence of the second | 0.92 ± 0.08 (11 of 12) | 0.42 ± 0.15 (5) | 0.00 |
| conclusion recalled while supposing | 0.96 ± 0.04 (23 of 24) | 0.67 ± 0.07 | 0.50 |
| recalled again, a question later | 0.92 ± 0.06 (22 of 24) | 0.62 ± 0.07 | 0.50 |
| a believed fact, asked while supposing | 1.00 (24 of 24) | 1.00 | 0.50 |
| after the drop, "what opens door 3" as before | 1.00 (24 of 24) | 0.00 (0 of 24) | 0.00 |
| after the drop, the conclusion still read | 0.00 (0 of 24) | 0.62 ± 0.07 (15) | 0.50 (12) |
| after (believed facts) | 1.00 (84 of 84) | 0.70 ± 0.05 (59) | 0.00 (0) |
| ms, two relations through the supposed link | 1721 ± 10 | 1675 ± 10 | |
| ms, two relations through believed links | 1655 ± 8 | 1655 ± 8 | |

Eight tuning seeds before the report: 206 questions of 208 in `whole` (two climbs by `is a` with no answer), the same
failures in the controls.

The eight questions lost in `whole`: four of the 84 asked before any supposition end with no answer, the library's
own losses (L80, L110); on seed 110 the second supposition's link is not read (the question goes by the kind
instead, and its conclusion is not stored), located and not traced; one late recall has no answer. None of the 84
asked after is lost, and no answer after a drop is the supposed one.

In `one store` the first supposition's link is a fact like the others: door 3 is then opened by that key for good,
the second key is added to it and the two are read together (the consequence of the second supposition 5 of 12),
the conclusion drawn stays (15 of 24), and the keys' own stores hold a door more (believed facts 0.70 afterwards).
In `all dropped` the first drop leaves nothing: the second supposition is then made in an empty store.

## What was traced

- **A token still writes after its question.** The token a question started from writes its conclusion when the loop
  ends, and goes on writing until the question is cleared (`closing` holds as long as `dead`). A fact shown then,
  with no clear in between, was written on that token too. In the first runs this spoiled `one store` from its first
  supposition, and cost `whole` a few answers. The protocol now lets the question go before `suppose`; the line
  belongs in the library (`docs/tech_debt.md`).

## Predictions

- **Supposing costs a write, not a search.** A question through a supposed link takes as long as one through
  believed links (1721 ± 10 ms against 1655 ± 8: 65 ms more, the conclusion being stored at its end), and a believed fact is read
  as well while supposing as before.
- **Dropping is all or none and takes one pulse.** Everything written since `suppose` goes together, the conclusions
  with the link: a supposition cannot be given up in part, and what was concluded under it cannot outlive it. A
  network with one store has two ways to fail, and each is seen: the supposition becomes a belief (`one store`), or
  giving it up takes the beliefs with it (`all dropped`).
- **A supposed link takes room where it is read, not where it is kept.** It is written on its own layers but read on
  the same buses, so a token still shows three links at most in a store, supposed and believed together.
- **What is specific goes before what is inherited.** "What opens door 3" is a key by its kind before and after, and
  the supposed key while supposing: the supposition overrides the inherited answer with no line for it, as any fact
  of the thing itself does.

## Limits

- The words `suppose` and `drop` are told: the network does not suppose by itself, nor choose what to suppose (L117
  has it drop by itself).
- One supposition at a time, one level: no supposition within a supposition, and two held at once are one.
- A supposition cannot contradict a link of the same token and relation that is believed: both would be read
  together (two addresses at once). Here the believed answer it replaces is inherited (a climb by `is a`), which a
  link of the thing itself goes before.
- A supposition that proves right cannot be kept as a belief: nothing moves a link from the doubles to the believed
  layers.
- A fact seen for real while supposing would be written as supposed: the latch does not know who speaks.
- L110's line is copied in (`docs/tech_debt.md`). Seed 110's loss is not traced.
