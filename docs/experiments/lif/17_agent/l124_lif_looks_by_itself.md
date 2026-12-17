# Experiment L124: one agent looks by itself (`experiments/lif/17_agent/l124_looks_by_itself/`)

**State (2026-12-17): done, reported on the first 12 report seeds (GPU). Not checked on Brian2.**

In L123 the agent asks, supposes, tries and keeps what stood with nobody asking, but the facts of its world are
shown to it on the protocol's schedule. Here no fact is shown unless the network looks: step 2 of the one agent,
the world found by its own acts. L123's network is now a library (`lib/needs_suppose`); this experiment adds 6,400
neurons to it (231,380 in all).

## The world (`circuit.protocol`)

L123's: three things that each meet a need, the store each is kept in, the kinds STORE and KEY, two keys. At the
start the three things and the two keys are in view one after the other, with nothing said of them, and the
question is told once ("where is it kept, what opens that": it reaches nothing yet) and kept under each thing.
From then on the protocol only answers:

- **a look**: when the network looks at a token (`gazed`), the world shows that thing again and what stands with
  it (a thing: the store it is kept in; a store or a key: its kind; the kind STORE: that a key opens it), or says
  `bare` (the kind KEY). Stores and kinds are first seen that way.
- **an act**: when a need's question ends on a key, that key is tried on the need's store (`met`, or `shut`); when
  it ends on anything else and the network supposes nothing, the world says `naught`.

## What is added to the network (`circuit.net`)

1. **Curiosity is a fourth need, with no goal** (the protocol gives it 20 mV, under the body's needs). In
   control, it looks at a token not yet looked at; the showing that answers writes the link as any showing does;
   once the view is empty again the token is marked and the need lets go, as a need met. With every token marked
   it takes no control.
2. **A need that cannot be met yields.** Its question ended on nothing to try (`naught`), or every thing of the
   kind was supposed and refuted (L119's `at_a_loss`): the need is held off, whatever its level, until a look has
   been made. Curiosity takes the control it leaves, and the need asks again after each look.
3. **The look goes where the question stopped.** The token the loop was on when the world said `naught` (or the
   thing asked of, if the loop never left it) is noted, and looked at first if it has not been; otherwise the
   first token not looked at.

## Controls

- **undirected**: where a question stopped is not noted: the looks go in the order of the tokens.
- **incurious**: curiosity is never put on.
- On the `extra` line, **nothing marked**: a thing looked at is not marked (not run for the report).

## Measures

*first*: the need pressing from the start, with nothing known, is met in the end; *looks_first*: looks made
before; *reach*: looks made before its question first ends on the kind KEY; *s_first*: seconds. Then curiosity
alone until it takes no more control: *looks* in all (10 tokens), *once* (none looked at twice), *found* (the ten
things seen), *look_s* (seconds from a look to the next). Then L123's episodes: each other need (suppositions the
doubt kept from episode 1 says: 1, 2), each need again (0), the three at once (*order*); *told* and *learned*:
questions told afterwards.

## Results (12 report seeds, 100 to 111, GPU; `results/l124_looks_by_itself_gpu.txt`)

Means over the seeds, ± one standard error.

| condition | first | looks before | reach | seconds before | looks in all | once | found | served (2 to 6) | made | order | told | learned |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 8.42 ± 0.23 | 3.25 ± 0.13 | 69.56 ± 1.67 | 10.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.97 ± 0.03 | 0.97 ± 0.03 | 0.92 ± 0.08 | 1.00 ± 0.00 | 0.94 ± 0.06 |
| undirected | 0.92 ± 0.08 | 10.00 ± 0.00 | 10.00 ± 0.00 | 76.22 ± 0.42 | 10.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.98 ± 0.02 | 0.98 ± 0.02 | 0.92 ± 0.08 | 1.00 ± 0.00 | 0.92 ± 0.06 |
| incurious | 0.00 ± 0.00 | 0 | | | 0 | | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |

- **The world is found by the network's looks**: on 12 seeds of 12 the ten things are seen, each looked at once
  (10.00 ± 0.00 looks), and the facts found that way are answered when told as questions (36 of 36).
- **A need pressing with nothing known is met in the end** on 12 seeds of 12, after 8.42 ± 0.23 looks and
  69.6 ± 1.7 s: it asks, fails, yields, a look is made, it asks again.
- **The look goes where the question stopped**: its question reaches the kind KEY after 3.25 ± 0.13 looks (the
  thing, its store, the kind STORE), against 10 in the order of the tokens; the need is met after 8.4 looks
  against 10.0 (the contrast is over two standard errors), 6.7 s sooner.
- **Then as L123**: the other needs are met on 58 episodes of 60, with the suppositions the doubt says on
  0.97 ± 0.03; three needs at once in order on 11 seeds of 12; the key that opened each store named on
  0.94 ± 0.06. The losses are one seed's (107, three questions, not traced).
- **Without curiosity nothing is known and no need is met.**

On tuning seeds (0 to 5, `whole`): 90 questions of 90 before the fix below, 87 of 90 after it (seed 1), 8.17 ± 0.17
looks before the first need is met.

**A first report lost the order of three needs on 3 seeds of 12** (served 57 of 60). Traced on seed 103: the walk
asks `is a` for a moment on the kind too (L123's first race), the kind was noted as a second place where the link
lacks, and the belief "this key opens it" was written on the kind STORE as well as on the store: every store then
inherited a key. `lib/needs_suppose` now notes the first climb only (`placed`); the report above was run again
after it (the looks, unchanged by it, are the same to the digit). L123's own copy still has the fault.

## What it predicts

- **Looks needed are set by where the knowledge lacks, not by how much there is to see**: 3 looks bring the
  question to the kind however many things are in view; undirected, the number grows with the world (here 10).
- **A need that cannot be met costs its own retries**: each look is followed by the question asked again (some
  3.5 s for 2.8 s of look): 8 s a look under a need, against 2.83 ± 0.03 s with curiosity alone.
- **The supposition that was refuted before the second key was seen is paid once**: the first key, the only one
  known when the question first ends on KEY, is supposed and refuted; the need yields again, and is met only
  after the second key is looked at. The doubt noted then orders the keys for the other needs (1, then 2).

## What was traced

- **Curiosity thwarted itself.** The world's `naught` lasts 200 ms; the need it was said to let go within 100 ms,
  curiosity took control, and the rest of the pulse marked curiosity as the need that could not be met. Only the
  body's needs can be held off now.
- **A need held off by a veto on its hold alone came back** (its level still drives it): the level's effect is
  vetoed too, and the hold-off is cleared for as long as a look lasts, not by the 200 ms of its end.
- **The look's end read from the write of the link** (`storing`) failed on two tuning seeds of six, where the
  write lasted 150 ms at 48 Hz: the latch it set did not hold. It is now read from the inputs (a thing in view
  with how it stands to the one before).
- **The loop that fails at its first step is on no token** (`current` is the token reached): the thing asked of
  (`subject`) is then the one to look at.

## Limits

- A look is answered by the protocol: the eye is not the network's (L82), and what stands with a thing is one
  fact, given whole.
- The things in view at the start, and the question, are given; what meets a need is wired (`GOAL`).
- With nothing noted, curiosity takes the tokens in the order learned: no gain from what was just seen (L112's
  curiosity by progress is not here).
- A need held off waits for any look, not for a look that bears on it: it asks again after each (3.5 s each time
  here), which is most of the time of the first episode.
- L123's limits stand (one lack a question, a belief that fails not handled, the doubt on the key).
