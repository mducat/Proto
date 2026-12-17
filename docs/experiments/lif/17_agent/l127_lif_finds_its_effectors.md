# Experiment L127: one agent finds what its effectors do by trying them (`experiments/lif/17_agent/l127_finds_its_effectors/`)

**State (2026-12-17): done, reported on the first 12 report seeds (GPU). Not checked on Brian2.**

Step 5a of the one agent. In L123 to L126 the world tried, for the agent, the thing its question ended on: the
agent never acted. Here it has effectors, which nobody names and of which nothing is known, and the world does
nothing unless one is fired. L126's network is `lib/agent_revises`; 259,534 neurons.

## The world (`circuit.protocol`)

L125's world and first episodes (a need with nothing known; curiosity alone; three more needs). The network has
four effectors. One of them makes the world try the thing the question ended on (the store opens, stays shut, or
there is nothing to try); the three others do nothing. Which one acts is drawn for each seed and never told.
After episode 4 another effector becomes the one that acts, and nothing says so; two more needs press.

The world says nothing any more when a question ends on nothing to try: it answers acts only.

## What is added to the network (`circuit.net`)

1. **Something is to be done.** A need's question has ended on a thing, and no listing started in the time one
   takes (a question that ends on a kind is supposed on, as before).
2. **An effector is fired and the world's answer awaited** for some 300 ms. If an answer comes (met, shut, nothing
   to try), the acts of this question end. If none comes, the effector is left for this question, and after a
   pause the next is fired.
3. **Which effector.** One the world answered to is kept (`apt`) and fired first from then on. With none kept,
   the first not yet fired for this question.
4. **A kept effector that brings no answer is let go** (L126's rule, for an act), and the search starts again.
5. **Nothing can be done: the need yields by itself.** Every effector fired and nothing came, or the question
   stopped on a step it could not take: the network gives itself the `naught` the world gave it in L124 to L126,
   and curiosity looks where the question stopped.

## Controls

- **nothing kept**: no effector is kept, so that the search is made at every act.
- **kept for good** (`extra`): a kept effector that answers no more stays kept.

## Results (12 report seeds, 100 to 111, GPU; `results/l127_finds_its_effectors_gpu.txt`)

Means over the seeds, ± one standard error.

| condition | images sorted | first need met | served (2 to 4) | effectors fired before the first answer | fired for each act after | met after the permutation | fired at the first act after it | fired for each act after | seconds, need met with nothing supposed |
|---|---|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.75 ± 0.28 | 1.00 ± 0.00 | 1.00 ± 0.00 | 3.17 ± 0.24 | 1.00 ± 0.00 | 3.54 ± 0.02 |
| nothing kept | 1.00 ± 0.00 | 0.92 ± 0.08 | 0.94 ± 0.06 | 2.75 ± 0.28 | 2.58 ± 0.26 | 0.88 ± 0.09 | 2.75 ± 0.35 | 2.64 ± 0.36 | 4.84 ± 0.27 |
| kept for good | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.75 ± 0.28 | 1.00 ± 0.00 | 1.00 ± 0.00 | 3.17 ± 0.24 | 1.58 ± 0.15 | 3.54 ± 0.02 |

- **The agent acts by itself, and every need is met**: 96 questions of 96 (the first need on 12 seeds of 12,
  episodes 2 to 4 on 36 of 36, the two after the permutation on 24 of 24), where in L126 the world tried the
  key for it.
- **The effector that acts is found by trying, then fired alone**: 2.75 ± 0.28 effectors fired before the world
  first answers, 1.00 ± 0.00 for every act after that.
- **When another effector becomes the one that acts, it is found again**: 3.17 ± 0.24 fired at the first act
  (the one kept, which no longer answers, and then the others in order), 1.00 ± 0.00 after.
- **Without keeping**, the search is made at every act (2.58 ± 0.26 and 2.64 ± 0.36), a need met with nothing
  supposed takes 4.84 ± 0.27 s against 3.54 ± 0.02 s, and 6 questions of 96 are lost on two seeds (not traced).
- **Kept for good**: the stale effector is fired before the new one whenever it comes first in the order, 1.58 ±
  0.15 for each act after the permutation against 1.00; every need is met all the same, since an effector that
  brought nothing is left for the question either way. What letting go adds is that one act, no more.

## What the circuit predicts

- **The number of effectors tried before the first answer is the place of the one that acts in a fixed order**:
  uniform on 1 to 4, mean 2.5 expected, 2.75 ± 0.28 measured (seed by seed: 1, 2 four times, 3 four times, 4
  three times). With more effectors the first act costs in proportion; later acts cost 1.
- **After a change the cost is one act more than a first search when the new effector comes after the old in
  the order** (the kept one is fired first): 3.17 ± 0.24 against 2.75 ± 0.28.
- **Each effector that does nothing costs some 0.8 s** (the wait for an answer and the pause): with nothing kept
  a need met with nothing supposed takes 4.84 ± 0.27 s against 3.54 ± 0.02 s, for 1.6 effectors more. The time
  of a first act grows by that much for each place.
- What is learnt is one bit for an effector: the world answered to it. It is not yet tied to what was wanted, so
  that two effectors with different effects (take, use, go to) could not be told apart: that is step 5b.

## Faults traced while tuning (seeds 0 to 5)

- After the world's answer the network went on firing, and let go of the effector it had just kept (its wait
  for an answer ended all the same): an answer now ends the acts of the question.
- A second act in the same question (a supposition refuted, the next tried) did not start: what an answer set
  was cleared by a signal too brief; it is cleared by a latch set when the question is relaunched.
- The ends of slow synapses fire too weakly to drive a gate or an input: each is kept by a latch.
- In the protocol, a wait on other populations between two fires missed the next fire: the world waits on the
  same populations again. An onset of the same effector that wavers is counted once.

Six passes on the tuning seeds; the last gave 48 questions of 48 for whole. The report was run once.

## Limits

- The time an answer is awaited (some 300 ms) is close to the time the protocol takes to see an act and answer
  (100 to 200 ms). A slower world would need a longer wait; the slow synapse's weight sets it steeply (0.7:
  300 ms; 0.45: 9 s).
- One effector acts and its effect is the same whatever is wanted; the order of trying is fixed.
- The page: `results/traces/lif/17_agent/l127_s0.html`.
