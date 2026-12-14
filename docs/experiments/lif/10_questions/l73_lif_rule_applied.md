# Experiment L73: a rule applied (`experiments/lif/10_questions/l73_rule_applied/`)

L72 kept the answer of a question for the individual asked. Here the question itself is kept: a name is defined
once as two relations, with no object, and then asked alone for any individual. The network first asks the name as
a relation: if the individual holds a link under it (a conclusion stored before), that is the answer, in one step.
If the name reaches nothing, the definition is put back into the slots, followed as a question told (L71), and its
answer stored under the name (L72). Retrieved if it can be, computed if not; nothing outside says which. Built on
L72's circuit and world; 336k neurons.

## The world

L72's, and door 2 has its key: key B opens it and belongs to the room's keeper. The definition, told once before
any question: `new` = opened by, belongs to (whose key opens it). Its answer is the person for door 1 and the keeper
for door 2. The tokens are decoded with lib/map's veto (no token here holds more than three links; L72's count is
not used).

## The circuit, added to L72's

- **The definition kept** (`rule`, 8 units a slot): the relations just told, copied from the slots when `learn` is
  given. One definition, for the one name.
- **Calling it.** The name is the relation to ask (`new_head`), it was asked and reached nothing (`tried`), and a
  definition is held: `calling`, which sets `expanding`.
- **Expanding.** Each slot takes its relation of the definition (`loading`); the name leaves its slot once the
  slot holds that relation; the name is noted as the name to store under (L72's `named`). It ends at the first
  step taken.
- **Not the end.** While the name is the relation to ask and has a definition, and while the slots change, having
  nothing to ask is not the end of the loop; and the name is not climbed for (a type holds no conclusion).

About 30 lines. Three defects found on one tuning seed. The loop ended (`exhausted`) in the same 50 ms as the name
was given up, before the expansion (the veto on the end, from the name itself). The name left its slot before the
slot held its relation, the slot was empty for 50 ms, and the next slot's relation was asked first (the name now
leaves on `swapped`). And under L72's count the name read a token on a door that holds no such link (two units at
a high rate passing for four), so the definition was never called: lib/map's veto is used here.

## Questions

`before`: the name asked alone for door 1 before the definition is told (the rate of reading the answer). Then,
for door 1 and for door 2: `first` (the name asked alone: the definition is followed) and `again` (the name asked
alone once more: the stored answer).

Conditions: `rule`; `no rule` (the definition is not kept: the lesion of what L73 adds); `no store` (nothing is
written at the end of a question, L72's lesion: the definition is followed every time). Extra, not run: `one key`.

## Results (40 report seeds, GPU, `results/l73_rule_applied_gpu.txt`; mean ± standard error over seeds)

| condition | before | first, door 1 | again, door 1 | first, door 2 | again, door 2 |
|---|---|---|---|---|---|
| rule | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.88 ± 0.05 | 0.88 ± 0.05 | 0.93 ± 0.04 |
| no rule | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no store | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.88 ± 0.05 | 0.90 ± 0.05 | 0.90 ± 0.05 |

- A definition told once, with no object, is applied to two individuals it was never told for, each with its own
  answer (0.85 and 0.88), and never before it is told or when it is not kept.
- The second time is at least as good as the first (0.88 and 0.93): an answer missed the first time is not always
  a wrong link stored, the definition is followed again when the first loop concluded nothing.
- The report seeds were run once. Not checked on Brian2. No value searched.

### A prediction: computed the first time, retrieved the second, and the time shows which

Time from the start of the loop to its end, both doors (wrong answers included: a loop that ended):

| condition | first | again |
|---|---|---|
| rule | 2211 ± 48 ms | 978 ± 62 ms |
| no store | 2213 ± 47 ms | 2183 ± 30 ms |

The first time costs the name's own ask (given up after about 300 ms), the expansion and two steps; the second one
step. With nothing stored the second time costs as much as the first. So the circuit predicts a speed-up with one
practice, item by item (door 2 is slow the first time even after door 1 is fast), with no change of accuracy: the
signature of an answer retrieved in place of computed, for each instance apart.

## Limits

- One name and one definition, of two relations, told by the protocol as a definition (`learn`); the name is a
  spare relation, not learned as a word.
- The definition is followed for the individual asked only: nothing is concluded for a type, and a conclusion is not
  inherited (the name is not climbed for).
- A conclusion stored is not checked, and is not undone when a fact it rests on changes.
- With L72's count decoding the name is read where it is not (above): the two do not yet go together, so a token
  of more than three links cannot use a rule.
- About one question in eight is lost, as in L70 to L72, not traced; a loop that did not end is 5 of the 14 lost
  on the first asks.
