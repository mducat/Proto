# Experiment L75: one network, one session (`experiments/lif/10_questions/l75_integrated/`)

The integrated demonstration of the consolidation (`docs/roadmap.md`): what L69 to L74 showed one at a time, in one
network and one session per seed, on `lib/held_question`. Facts are shown; questions of one to three relations are
told and followed; a property is inherited by climbs; a name is defined once, computed for two individuals and
retrieved at the second ask; a fact is read again once its token holds a link more. L73's world (eleven tokens),
421k neurons.

## The library, and the loss that was traced (`experiments/lib/held_question`)

L73's lines (the slots of a question, L70 and L71; the conclusion stored, L72; the definition, L73) and L74's store
in two, with the read of a store rewritten. L70 to L73 lost about one question in eight with no cause found. The
cause was the read of a store, in two gates:

- `reading = asking & chosen[k]` is a gate whose source (`asking`) is fast: every token was read a little.
- `stored += reading & link` has the read as its source and the store's unit as its opener: each unit of an empty
  store let 13 Hz through, and three tokens holding one unit lit it on the bus. Two units on the bus reach a token
  (lib/map's decoding has no floor), so a relation asked where there is nothing sometimes reached a token.

Both are now vetoes (`reading = asking & !unread`; `sent[u] = link[u] & !idle`, w 10 and veto 250, shut for a unit
at 440 Hz; `stored += sent`). On the twelve tuning seeds L73's questions went from 0.75, 0.67, 1.00, 0.83 to 0.92,
1.00, 1.00, 1.00, and the times' standard errors from 60 to 80 ms down to 4 to 13 ms. L70 to L74 are as they were
written, with the gates.

## The session

| kind | what is asked | answer |
|---|---|---|
| one, two | key A: belongs to; belongs to, at | the person; the house |
| three | door 1: opened by, belongs to, at | the house |
| up | door 1: at (no fact of its own: two climbs by `is a`, a thing is kept in the room) | the room |
| up two | door 1: at, belongs to | the keeper |
| before | the name asked of door 1 before its definition | nothing (the rate of the answer: 0) |
| first, again | new = opened by, belongs to, told once with no object; the name asked of door 1, again, of door 2, again | the person; the keeper |
| named | key A: belongs to, at, told with the name (the answer stored on key A: its first store then holds three links) | the house |
| one more | key A: belongs to, again | the person |

Conditions: `whole`; `no rule` (the definition is not kept); `no store` (nothing is written at the end of a
question).

## Results (40 report seeds, GPU, `results/l75_integrated_gpu.txt`; mean ± standard error over seeds)

| condition | one | two | three | up | up two | first 1 | again 1 | first 2 | again 2 | named | one more |
|---|---|---|---|---|---|---|---|---|---|---|---|
| whole | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.93 ± 0.04 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.95 ± 0.03 | 0.93 ± 0.04 | 0.95 ± 0.03 |
| no rule | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.93 ± 0.04 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.97 ± 0.02 | 0.90 ± 0.05 |
| no store | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.93 ± 0.04 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.85 ± 0.06 | 0.93 ± 0.04 | 0.95 ± 0.03 |

`before`: 0.00 in every condition. In `whole`, 420 of the 440 questions with an answer are right (0.95).

Time from the start of the loop to its end (ms):

| condition | one | two | three | up | up two | first 1 | again 1 | first 2 | again 2 | one more |
|---|---|---|---|---|---|---|---|---|---|---|
| whole | 900 ± 3 | 1660 ± 5 | 2451 ± 7 | 3079 ± 21 | 3872 ± 32 | 2239 ± 25 | 944 ± 55 | 2313 ± 62 | 1034 ± 107 | 903 ± 4 |
| no store | 900 ± 3 | 1660 ± 5 | 2451 ± 7 | 3079 ± 21 | 3872 ± 32 | 2239 ± 25 | 2245 ± 23 | 2318 ± 58 | 2315 ± 57 | 898 ± 3 |

Tuned on the twelve tuning seeds (131 of 132 right there); the report seeds were run once. On Brian2:
one seed, below; not a statistical check.

### One seed on Brian2 (2026-12-29: report seed 100, `whole`, 192 min, 3.1 GB)

The seed was fixed before the run (the first report seed). `experiments/lif/08_tokens/crosscheck_seed.py` ran it on
both simulators: the same synapses, another noise.

| | right, of the 11 questions with an answer | `before` |
|---|---|---|
| GPU | 10 (`one more` lost) | silent |
| Brian2 | 9 (`one more` and `up` lost) | silent |

- **11 outcomes of 12 are the same**, the question lost on both included. The times of the questions answered on both
  are within 50 ms of each other (the resolution of the read).
- **`up` is lost on Brian2 only: the loop did not end** within its window, so the network gave no answer, not a wrong
  one. The next question (`up two`, the same two climbs and a relation more) is right. Why it stalled is not traced;
  one seed cannot tell whether Brian2 loses more questions than the GPU (0.05 of them over 40 seeds).
- **Rates agree**: over the reads' windows, correlation 0.987, mean 78.6 against 78.4 Hz; over the session, 0.992 over
  7,351 populations, 0.99 of them within a factor 1.5.
- **Two units of a store of token 0 (`link_b_0_36`, `link_b_0_58`) are lit on Brian2 and silent on the GPU** at every
  read (about 446 Hz against 0): a link was written with two units more. They are there in the questions answered
  right too, so they are not shown to be the cause of the loss.

### Predictions

- **Time is linear in the relations of a question**: 900, 1660, 2451 ms, about 775 ms a relation.
- **A climb costs more than a relation**: two climbs add 2180 ms (3079 against 900), about 1090 ms a climb (the
  relation is first asked of the token and reaches nothing, then `is a` is followed).
- **Computed, then retrieved, by item**: 2239 ms the first time, 944 ms the second (the time of one relation); door
  2's first ask is as long as door 1's (2313 ms) although door 1's answer is stored: the gain does not transfer.
  Without the store the second ask is as long as the first (2245 ms).
- **No effect of the load on time**: the same fact is read in 903 ± 4 ms on a token whose store holds three links,
  900 ± 3 ms with two. The human fan effect is in time; the circuit's cost of load is in accuracy and abrupt (three
  links a store, L74). A difference from the data, stated as such (`docs/design/predictions_human_data.md`).

## Limits

- Eleven tokens, one name, one definition; nothing inferred that was not told as a relation.
- About one question in twenty is still lost, not traced (the three longest loops of `up` did not end).
- L70 to L74 keep the gates that leak; their numbers are theirs.
