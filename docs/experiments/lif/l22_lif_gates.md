# Experiment L22: the leak of the AND, and a gate by disinhibition (`l22_lif_gates.py`)

In the position register of L21, the nodes (ANDs of a place held and a move) sometimes fired on one input:
on the place alone when it fired fast just after being written, or on the move alone. An AND made of a sum
under a threshold leaks whenever one input gets strong enough, and in a composition the rates leave the band
where the AND of L19 is selective. Two remedies are compared to it, on a bench and in the register.

## Three ANDs (`proto.lif.motifs`)

- **Threshold** (`and_gate`, as in L21): both inputs excite the node through fast synapses, the place 2 mV
  and the move 6 mV.
- **Depressing** (`and_gate` with `depress`): the place's synapses are depressing (Tsodyks and Markram
  1997). Each spike uses a share (0.3) of a resource that recovers in 300 ms, so that a held input's drive
  levels off as its rate rises. The place 30 mV, the move 4 mV, fast.
- **Gate by disinhibition** (`gated`): the place excites the node (6 mV); a population of the node's own,
  the **hold** (20 neurons, driven tonically at 30 mV), inhibits it (10 mV); the move inhibits the hold
  (10 mV). The move brings no excitation, and while it is off the hold stands against the place however fast
  it fires. Cortex has circuits of this shape, where one class of interneurons inhibits another that
  inhibits the principal cells (Pi et al. 2013); the motif is not a model of them.

## A. A node on a bench

A place of 40 neurons and a move of 20, driven from outside; every pair of neurons between two populations is
joined with probability 0.5. The node's rate over 200 ms:

| Case | What is on |
|---|---|
| place 47 | the place alone, at 25 mV (about 47 Hz), on for 1 s before |
| place 83 | the same at 35 mV (about 83 Hz) |
| place onset 83 | the place alone at 83 Hz, read in its first 200 ms |
| move | the move alone |
| both 47, both 83 | the move on while the place has been on for 1 s |

The lesions of the gate remove the hold's inhibition of the node (no hold) or the move's inhibition of the
hold (no release).

20 seeds, with standard errors over seeds. Rates in Hz.

| Condition | Place 47 | Place 83 | Place onset 83 | Move | Both 47 | Both 83 |
|---|---:|---:|---:|---:|---:|---:|
| threshold | 1.4 ± 0.2 | 17.1 ± 0.6 | 13.9 ± 0.4 | 7.9 ± 0.5 | 36.2 ± 0.6 | 62.2 ± 1.0 |
| depressing | 0.7 ± 0.1 | 1.3 ± 0.1 | 25.5 ± 0.4 | 1.5 ± 0.1 | 17.6 ± 0.5 | 19.4 ± 0.6 |
| gate | 0.0 ± 0.0 | 1.5 ± 0.4 | 1.2 ± 0.4 | 0.0 ± 0.0 | 41.1 ± 0.9 | 102.7 ± 1.2 |
| gate, no hold | 59.0 ± 1.3 | 128.7 ± 1.2 | 115.2 ± 1.2 | 0.0 ± 0.0 | 59.8 ± 1.0 | 129.1 ± 1.1 |
| gate, no release | 0.0 ± 0.0 | 1.5 ± 0.4 | 1.2 ± 0.4 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.6 ± 0.4 |

## B. The position register

The register of L21 with two phases and no clear (its best form), on random walks of 8 moves, walls
included, with the same task and measures (path, step, lost, walls, held; see L21). Its 14 nodes and 6 copy
gates are, in turn:
- threshold ANDs (L21's: 2 and 6 mV);
- depressing ANDs (the item's synapses depressing, 30 mV; the move or the copy gate 4 mV; a write of 40 mV);
- gates by disinhibition (the item 6 mV, hold 10 mV, release 10 mV): one hold population more per gate;
- the gates without their hold, or without their release, in every node and copy.

20 seeds, with standard errors over seeds.

| Condition | Path | Step | Lost | Walls | Held (Hz) |
|---|---:|---:|---:|---:|---:|
| threshold | 0.82 ± 0.06 | 0.89 ± 0.03 | 0.02 ± 0.01 | 0.80 ± 0.05 | 44.0 ± 0.6 |
| depressing | 0.15 ± 0.02 | 0.25 ± 0.03 | 0.25 ± 0.05 | 0.75 ± 0.08 | 38.9 ± 1.6 |
| gate | 0.88 ± 0.05 | 0.94 ± 0.01 | 0.01 ± 0.01 | 0.88 ± 0.04 | 45.5 ± 0.8 |
| gate, no hold | 0.04 ± 0.02 | 0.09 ± 0.04 | 0.82 ± 0.08 | 0.28 ± 0.12 | 46.1 ± 6.3 |
| gate, no release | 0.25 ± 0.04 | 0.37 ± 0.05 | 0.00 ± 0.00 | 1.00 ± 0.00 | 39.9 ± 1.5 |

## What it shows

- **The threshold AND leaks as its inputs get strong.** A place held at 47 Hz alone fires the node at
  1.4 Hz, at 83 Hz at 17.1 Hz, half of what both inputs give at 47 Hz (36.2); the move alone gives 7.9 Hz.
  No weight removes this: a sum under a threshold passes as soon as one term is large enough.
- **Depressing synapses bound a held input, but not its onset.** Held for a second, the place fires the
  node at 0.7 and 1.3 Hz whatever its rate, and with the move the node's rate barely depends on the place's
  (17.6 and 19.4 Hz). But in its first 200 ms, with its resources full, the place alone fires the node at
  25.5 Hz, more than with both inputs. In the register, where a place is written anew at each step, this
  onset is the moment that counts: steps are right 0.25 of the time, and the place is lost after a quarter
  of them.
- **The gate by disinhibition doesn't leak.** The place alone fires the node at 1.5 Hz at most, even at
  83 Hz and at its onset, and the move alone never fires it (0.0): it brings no excitation. With both, the
  node fires at 41 and 103 Hz. Each part is needed: without the hold the place alone fires the node
  (59 to 129 Hz), and without the release nothing does (1.6 Hz with both).
- **In the register, the gate does better than the threshold, by a little.** A step is right 0.94 ± 0.01
  of the time against 0.89 ± 0.03, a move into a wall 0.88 against 0.80, and after 8 moves 0.88 of the
  steps are on the path against 0.82. The gaps are about one and a half standard errors: on 20 seeds, the
  gate is at least as good and less variable across seeds, not clearly better. Without the hold the nodes
  write on every place and the register loses it (lost 0.82); without the release nothing moves (walls
  1.00, since staying put is right there, and steps 0.37).
- **A leak of the AND explained part of L21's errors, not all.** With nodes that don't fire on one input,
  6 % of the steps are still wrong. Where they come from was not traced.

## Limits

- The weights of the gate in the register (`w_relay` 6 mV) were found by hand on seeds 0 to 5, where steps
  were right 0.98 of the time; on seeds 6 to 11, in probes with neighbouring settings, 0.88 to 0.94. The
  composition stays sensitive to the random connections.
- A gate costs a population (its hold) and a tonic drive given from outside: 20 more populations in the
  register.
- The released node's rate follows the place's (41 to 103 Hz): the gate removes the leak, not the
  dependence on the input's rate.
- The depressing synapses were tested with one setting (0.3, 300 ms); a slower onset (a facilitating
  input, or a delay before the move) was not tried.
- As in L21, the phases are a clock given from outside, the inputs are steady, and nothing is learned.
