# Experiment L128: one agent goes, takes, comes back and uses (`experiments/lif/17_agent/l128_acts_in_order/`)

**State (2026-12-18): done, reported on the first 12 report seeds (GPU). Not checked on Brian2.**

Step 5b of the one agent, its first half. In L127 one effector did all: the key was tried where the agent
stood, and what was learnt of an effector was one bit (the world answered). Here things have places, the agent
has one and a hand, and a need is met by four acts in order. L126's network is `lib/agent_revises`; 266,204
neurons.

## The world (`circuit.protocol`)

L125's things and first episodes (a need with nothing known; curiosity alone; five more needs). Each thing, store
and key has a place; the agent is at one of them and holds one thing at most. It has four effectors nobody names:

- one takes the agent to the thing the network points at (`dest`), and the body says it has arrived;
- one takes the thing that is where the agent is, if it can be taken (a key), and the body says it is held;
- one uses what is held on the store where the agent is: the need is met, or the store stays shut;
- one does nothing.

Which is which is drawn for each seed and never told. A need is met when its key is used on its store. Going is
one act: there is no path yet (the map is the next step).

## What is added to the network (`circuit.net`)

1. **What is wanted, in order.** A need's question has ended on a thing: the network wants to be where that
   thing is, then to hold it, then to be where the question passed just before its end (the store: the token the
   loop went through that is neither the one it started from nor the one it ended on), then the store opened.
   Each step is a latch set by the effect of the one before (`arrived`, `gained`, the world's answer).
2. **Where to.** The token pointed at (`dest`), read by the world when the effector that goes is fired.
3. **An act.** An effector is fired, its effect awaited some 300 ms, then a pause; what the act was for is kept
   from its start to the pause's end (the effect wanted changes when it comes).
4. **Which effector.** The one kept for the effect wanted; else the first not fired for it in this question. An
   effector that brought the effect its act was for is kept for that effect (`apt`, one latch per effect); one
   that did not is left, for that effect, until the next question.
5. L127's parts: something is to be done when a question ends on a thing; with nothing left to fire, or a
   question that stops, the need yields by itself.

## Controls

- **nothing kept**: no effector is kept for an effect: the search is made at every step.
- **no way back**: the store is not pointed at: the agent holds the key and never comes back to the store.

## Results (12 report seeds, 100 to 111, GPU; `results/l128_acts_in_order_gpu.txt`)

Means over the seeds, ± one standard error.

| condition | images sorted | first need met | served (2 to 6) | effectors fired up to the first use | as the order predicts | fired for each later use | seconds, need met with nothing supposed |
|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 0.92 ± 0.08 | 0.98 ± 0.02 | 8.33 ± 0.40 | 0.83 ± 0.11 | 4.47 ± 0.08 | 6.95 ± 0.13 |
| nothing kept | 1.00 ± 0.00 | 0.83 ± 0.11 | 1.00 ± 0.00 | 8.33 ± 0.40 | 0.83 ± 0.11 | 7.60 ± 0.35 | 10.94 ± 0.36 |
| no way back | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | | | | |

- **The agent goes to the key, takes it, comes back to the store and uses it, by itself**: 94 questions of 96
  (the first need on 11 seeds of 12, episodes 2 to 6 on 59 of 60).
- **Each effector is known by the effect it brought**: 8.33 ± 0.40 effectors fired up to the first use (the
  search for the one that goes, then the one that takes, then the one that uses), 4.47 ± 0.08 for each use after
  that, where four acts are needed. The 0.47 above four is not traced.
- **Without keeping**, 7.60 ± 0.35 effectors for each use, and a need met with nothing supposed takes 10.94 ±
  0.36 s against 6.95 ± 0.13 s.
- **Without the way back**, no need is ever met (0 of 72): the key is held where it was taken.
- The two questions lost by whole: a look that did not end (seed 103, seen in the three conditions) and one not
  traced (seed 101, episode 3).

## What the circuit predicts

- **The acts before the first use are the sum of the places of the three effectors in the agent's fixed order**:
  the place of the one that goes, plus the place of the one that takes (every effector is tried afresh for a new
  effect, the one that goes too), plus one (going is known by then), plus the place of the one that uses. The
  number measured is that sum on 10 seeds of 12 (0.83 ± 0.11; 6 of 6 on the tuning seeds); mean 8.33 ± 0.40 for
  8.5 expected over the orders.
- **An effector kept for one effect is still tried for another**: what is kept is the pair of an effect wanted
  and an effector, not a ranking of effectors.
- **A need costs four acts whatever it is**, some 1.1 s each: 6.95 ± 0.13 s against 3.54 ± 0.02 s in L127, where
  one act did all (three acts more). A supposition refuted costs the four acts again.
- What an act is for is fixed at its start: an effect that comes late (after the 300 ms waited) is not credited.

## Faults traced while tuning (seeds 0 to 5)

- A latch cleared by a brief signal comes back (seen on the effector fired, on what it brought, and on the
  pause itself): the pause now lasts until all is quiet and some 250 ms more.
- The effect wanted changes as soon as it comes, so the credit went to the effect after: what the act is for is
  latched at its start.
- The first effector was fired before the one kept had been found fit: the first act waits some 250 ms.
- The meeting of an effect's pulse and the act's aim is brief and weak (35 Hz): it is kept by a latch.
- A name of the module that a library also has (`untried`, `go`) was read as the library's: `any(motor.untried)`
  gave the library's population. L127 has this fault in its `some_left` (its need never yields by `helpless`;
  there the world always answers, so that nothing was lost); see `docs/tech_debt.md`.
- An index named `w` made the compiler repeat every line with a `w=` value.
- **Upstream (L125's look)**: with 250 ms to read the kind, the link `is a` of one key in six was not written
  (its units at 53 Hz against 120), the key was never listed under its kind and never supposed: 4 questions of
  48. The look reads the kind for 400 ms here (`DECIDE`), which gave 48 of 48. "A look did not end" on seed 103
  of the report may come from it: not traced.

Two passes on the six tuning seeds (44 of 48, then 48 of 48 for whole). The report was run once.

## Limits

- Going is one act of the world, with no path: the walk on a map (L66 to L78) is not in this agent yet.
- The world reads where the agent points (`dest`); what is taken and what is used are the world's alone (what is
  where the agent is, what it holds).
- A key goes back to its place once used.
- The order of the steps (be there, hold, be back, open) is wired, not found: only which effector brings which
  effect is found.
- The page: `results/traces/lif/17_agent/l128_s0.html` (the scene, the agent's place, what it holds, each act).
