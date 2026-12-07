# Experiment L70: a question held by the network (`experiments/lif/08_tokens/l70_held_question/`)

In L68 and L69 the protocol named the relation of each step of a question. Here the question is given once and the
network follows it: which relation to ask next, when to climb to a type, and when it has finished are its own. This
is the control that `docs/positioning.md` names as our largest gap. Built on L69's circuit and world; 244k neurons.

## The world

L69's (two keys, two doors, the types KEY, DOOR and THING, things kept in a room; `is a` from each individual to its
type), and two tokens more: key A belongs to a person, who is at a house. Ten tokens, 20 showings.

## The circuit, added to L69's

- **Three slots.** Each holds one relation of the question (`want`, 8 units a slot). The question is told once: each
  relation with its place (`say[r]`, `place[s]`), before the loop starts.
- **The head.** The first slot still filled is the head (a veto from the slots before it). Its relation is the only
  one the walk's search may ask, beside `is a` (L69's climb), which is allowed for as long as a slot is left.
- **Emptying.** When a step by the head's relation is taken (the token reached copied in as the current one), the
  head's slot is emptied for good; the next slot becomes the head. A climb empties nothing.
- **The end.** With no slot left nothing is allowed, the search has no move, and the loop ends by itself on the
  answer's token. The protocol waits for that end and reads the current token.

About 60 lines of circuit. Three defects found on the tuning seeds, each a gate that leaked or a latch that lit
again: the step of `is a` (400 Hz) passed every slot's emptying gate (no emptying gate for `is a` now); the step
just taken, its relation no longer allowed, lit again at the next ask and two relations were asked at once
(`step[r] until barred[r]`); a relation told leaked into the next slot through the write's own hold (a stronger
hold), which emptied two slots on one step.

## Questions

From an individual's object: `one` (key A opens: door 1); `one up` (key B opens: a DOOR, one climb); `two` (key A
belongs to, at: the house); `two up` (key B opens, at: the room, a climb in each step; door 1 opened by, at: the
room, two climbs in the second step); `three` (door 1 opened by, belongs to, at: the house).

Conditions: `held`; `no pop` (a slot is never emptied: the lesion of what L70 adds). Extra, not run for the report:
`one key`; `dictated` (the protocol gives one relation at a time and starts the loop again for each: not made to
work, so there is no measure here of what holding the question costs against being told each step).

## Results (40 report seeds, GPU, `results/l70_held_question_gpu.txt`; mean ± standard error over seeds)

| condition | one | one up | two | two up | three |
|---|---|---|---|---|---|
| held | 0.93 ± 0.04 | 0.75 ± 0.07 | 0.78 ± 0.07 | 0.75 ± 0.05 | 0.80 ± 0.06 |
| no pop | 0.03 ± 0.02 | 0.03 ± 0.02 | 0.12 ± 0.05 | 0.11 ± 0.04 | 0.05 ± 0.03 |

- A question of two or three relations is followed to its answer four times in five with nothing named from outside
  after it is told; with slots that are never emptied, almost never.
- Success does not fall with the number of relations (0.78 for two, 0.80 for three): the losses are not a constant
  risk per step. One climb costs more here (0.75) than in L69 (0.91), on the same world: what L70 adds disturbs the
  climb, not traced.

**The report seeds were run twice.** The first run (two relations 0.55 ± 0.08, three 0.57 ± 0.08) was far under the
four tuning seeds used until then; the cause (the leak into the next slot) was then found and fixed on twelve tuning
seeds, without looking at the report seeds' runs, and the report was run again. The table is the second run.

### A prediction: the time to answer grows with the number of relations

Time from the start of the loop to its end, questions with no climb:

| relations | 1 | 2 | 3 |
|---|---|---|---|
| ms | 829 ± 4 | 1693 ± 78 | 2328 ± 86 |

About 750 ms a relation, close to linear (wrong answers included: a loop that ended). With L69's 1.1 s a climb, the
circuit predicts the time of any question on this world from its relations and its climbs; nothing was tuned for
speed.

Not checked on Brian2. No value searched.

## Limits

- The place of each relation is given with it when the question is told; the network does not order what it hears.
- The same relation twice in a row is not possible (the step that empties a slot would empty the next), nor a
  relation followed by its inverse (the walk excludes the move back).
- Three slots, relations only: the question's starting object is still given as the agent's object, and the answer
  is read as the token the loop ended on.
- One question in five is lost, not traced.
