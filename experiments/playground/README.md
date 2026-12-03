# Playground

A small circuit written as text, to try the language: three lights, a memory of the one shown, and its recall on a
cue (and, with no light shown, the cue answered by `nothing`). Four files:

- `circuit.net` — the logic: two buses (`lit`, every light summed into one population; `code`, the light shown as a
  pattern of two units, by two lists of links, `code[TO] += light[FROM]`: an array indexed by a list is a pattern,
  in the order of the list, and `+=` links two patterns unit with unit; `encode(light, CODES)` says the same with a
  table of codes); a module `slot` copied once a light, each holding a `state seen`; a
  `register answer` written by the cue while a slot holds; `nothing`, the cue vetoed by any slot that holds. A bus
  only sums what reaches it by `+=`; each `+=` needs a weight in `circuit.params` (`lit : w=10`).
- `circuit.consts` — what changes the graph (`LIGHTS = 3`).
- `circuit.params` — the values: named sets, then each role of the circuit with its set (`slot.seen : LATCH, floor=2`).
- `circuit.protocol` — what is shown and when, what is read and what counts; two conditions, `intact` and
  `no memory`, whose lesion (`lesion "no memory": slot.seen.recurrent` in `circuit.net`) cuts each slot's loop: a slot
  then forgets once its light is off, and the cue finds nothing to recall.

## Gates: which side is the source

`cue while seen` (or `cue & seen`) relays the cue while the slot holds: the left operand is the source, whose
spikes go through, the right one opens the gate. They are not interchangeable: `seen while cue` relays the slot's
latch, which fires at about 200 Hz for as long as it holds, and a gate holds a source shut only up to the rate its
values allow (`--check` prints it: about 50 Hz for `GATE`), so it leaks and the answer is written all the time. Put
the brief signal on the left; the compiler warns when a gate's source is a state or a register's item.

## Values: a line in `circuit.params` for each role

Every statement that makes a projection takes its values from `circuit.params`, by role: the name it defines, after
its module's name if it is inside one, then a colon and the values (named sets and `key=value`):

    slot.seen : LATCH, floor=2        # the state `seen` of the module `slot`
    nothing   : w=20, veto=30         # an OR: the weight of its inputs and of its vetoes
    answer    : ITEM, write=GATE, relay=20, clear=150

A `+=` takes the role of its target, `w` its weight: for `address += light`, either

    address : w=10                    # every input of address
    address.light : w=10              # this edge only: the target, a dot, the first name of what is added

(`code[TO] += light[FROM]` takes `code.light`, or `code`.)

and inside a module, `slot.match.cur : w=20` for `match += cur` in `in slot:`. A missing value stops the compiler with
the line to add.

See it run (one seed, a page with the rate of every population, the phases, each read with its answer, and the
circuit drawn as a blueprint lit by its activity):

    .venv\Scripts\python -m proto.lif.lang.view experiments/playground

The page goes to `results/traces/playground_s0.html`. Run it as an experiment, every seed of the report (with
`PLAY_N=8`, the first eight):

    .venv\Scripts\python -m proto.lif.lang.run experiments/playground

Print the circuit as equations, with its size and fingerprint (`--check`: each operator's values tested alone):

    .venv\Scripts\python -m proto.lif.lang experiments/playground

Things to try: more lights (`LIGHTS = 5`), a longer delay (`DELAY` in `circuit.params`), no floor under the memory
(`slot.seen : LATCH`: a cleared slot comes back from its noise and the recall mixes two lights), two lights shown
together, or a second cue that clears the answer. The language: `src/proto/lif/lang/__init__.py` (the circuit),
`src/proto/lif/lang/protocol.py` (the protocol), `docs/tools.md`.
