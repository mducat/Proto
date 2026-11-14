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
| threshold | 1.3 ± 0.1 | 16.7 ± 0.5 | 14.2 ± 0.5 | 8.2 ± 0.3 | 35.8 ± 0.7 | 61.7 ± 0.8 |
| depressing | 0.6 ± 0.1 | 1.3 ± 0.1 | 25.5 ± 0.5 | 1.3 ± 0.1 | 17.5 ± 0.5 | 18.6 ± 0.5 |
| gate | 0.0 ± 0.0 | 1.5 ± 0.4 | 1.1 ± 0.3 | 0.0 ± 0.0 | 40.6 ± 0.6 | 102.4 ± 1.4 |
| gate, no hold | 58.3 ± 0.8 | 127.5 ± 1.1 | 114.8 ± 1.2 | 0.0 ± 0.0 | 58.3 ± 0.7 | 129.0 ± 1.3 |
| gate, no release | 0.0 ± 0.0 | 1.5 ± 0.4 | 1.1 ± 0.3 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.4 ± 0.4 |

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
| threshold | 0.71 ± 0.07 | 0.88 ± 0.03 | 0.03 ± 0.02 | 0.74 ± 0.06 | 42.5 ± 0.8 |
| depressing | 0.21 ± 0.04 | 0.29 ± 0.04 | 0.18 ± 0.04 | 0.83 ± 0.05 | 37.0 ± 1.9 |
| gate | 0.89 ± 0.05 | 0.94 ± 0.01 | 0.00 ± 0.00 | 0.88 ± 0.04 | 44.1 ± 0.7 |
| gate, no hold | 0.04 ± 0.03 | 0.09 ± 0.04 | 0.84 ± 0.08 | 0.23 ± 0.12 | 51.4 ± 5.2 |
| gate, no release | 0.25 ± 0.04 | 0.37 ± 0.05 | 0.00 ± 0.00 | 1.00 ± 0.00 | 39.8 ± 1.5 |

## What it shows

- **The threshold AND leaks as its inputs get strong.** A place held at 47 Hz alone fires the node at
  1.3 Hz, at 83 Hz at 16.7 Hz, half of what both inputs give at 47 Hz (35.8); the move alone gives 8.2 Hz.
  No weight removes this: a sum under a threshold passes as soon as one term is large enough.
- **Depressing synapses bound a held input, but not its onset.** Held for a second, the place fires the
  node at 0.6 and 1.3 Hz whatever its rate, and with the move the node's rate barely depends on the place's
  (17.5 and 18.6 Hz). But in its first 200 ms, with its resources full, the place alone fires the node at
  25.5 Hz, more than with both inputs. In the register, where a place is written anew at each step, this
  onset is the moment that counts: steps are right 0.29 of the time, and the place is lost after a fifth
  of them.
- **The gate by disinhibition doesn't leak.** The place alone fires the node at 1.5 Hz at most, even at
  83 Hz and at its onset, and the move alone never fires it (0.0): it brings no excitation. With both, the
  node fires at 41 and 102 Hz. Each part is needed: without the hold the place alone fires the node
  (58 to 128 Hz), and without the release nothing does (1.4 Hz with both).
- **In the register, the gate does better than the threshold, by a little.** A step is right 0.94 ± 0.01
  of the time against 0.88 ± 0.03, a move into a wall 0.88 against 0.74, and after 8 moves 0.89 of the
  steps are on the path against 0.71. The gap in steps is about two standard errors: on 20 seeds, the gate
  is better and less variable across seeds, by a small margin. With the first build of the circuits (one
  Brian2 object per population, other random connections), the same comparison gave 0.94 ± 0.01 against
  0.89 ± 0.03. Without the hold the nodes write on every place and the register loses it (lost 0.84);
  without the release nothing moves (walls 1.00, since staying put is right there, and steps 0.37).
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
