# Playground

A small circuit written as text, to try the language: three lights, a memory of the one shown, and its recall on a
cue (and, with no light shown, the cue answered by `nothing`). Four files:

- `circuit.net` — the logic: a module `slot` copied once a light, each holding a `state seen`; a `register answer`
  written by the cue while a slot holds; `nothing`, the cue vetoed by any slot that holds.
- `circuit.consts` — what changes the graph (`LIGHTS = 3`).
- `circuit.params` — the values: named sets, then each role of the circuit with its set (`slot.seen : LATCH, floor=2`).
- `circuit.protocol` — what is shown and when, what is read and what counts; two conditions, `intact` and
  `no memory`, whose lesion (`lesion "no memory": slot.seen.recurrent` in `circuit.net`) cuts each slot's loop: a slot
  then forgets once its light is off, and the cue finds nothing to recall.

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
