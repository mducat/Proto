# Experiment L61: distributed codes inside the modules (`l61_lif_patterns.py`)

In L53 to L60, a module holds an object as one population per object, so its size grows with the number of objects.

Here an object is a pattern of 3 units active out of 8. The same code is used in every module and on every bus, and
11 objects (more than units) share the space. A module holds a pattern on its 8 units, whatever the number of
objects. The answer is read out by a clean-up memory outside the modules: a population per object, which fires when
its pattern is on the answer's units and is held off by any unit outside the pattern. This is the first step of
roadmap item 7's distributed codes: patterns inside the modules, with L60's pointers between them.

## The codes

There are 11 codes: the 7 triples of 8 units that overlap by one unit at most, and 4 more that overlap some of the 7
by two units.

## The circuit

- **The input.** An object shown drives its code's units on a feature layer (`f_u`).
- **A module.** It has 8 holding latches (`mu_k_u`), written from the feature layer while the module is recruited
  (L54's recruitment; `taken` once any unit holds).
- **The links.** L60's pointers of log₂K bits.
- **The agent.** A pattern on 8 latches (`x_u`), loaded from the origin's code.
  - The first step finds the modules whose pattern matches it: `match_k`, a coincidence per unit, biased so that
    three coincidences fire it and fewer do not.
  - One matched module is kept by a winner-take-all (`msel`).
- **The answer.** The token reached (`res_k`) puts its module's pattern on the answer units (`a_u`). The clean-up
  (`ans_i`, a register of the objects) takes the object whose code is on them.
- **The step.** L55's token step, on L50's clock.

## Fixes found while tuning

- **Writing.** With the features (400 Hz) as the write gates' source, every module took units and its holding
  latches kept them. The recruitment is now the source, and the features give the permission.
- **The gap between objects.** In the gap, the next free module was recruited weakly by the input's tail and took
  the fading features. Recruitment is now vetoed while no input is on.
- **Reading.** With a module's units as the source of the read gates, every module's pattern leaked onto the answer.
  The token reached is now the source.
- **The first match.** A module that shares two units with the agent matched at 50 to 70 Hz beside the right one.
  Both pointers were then read, and the mixed address was vetoed everywhere, so the question got no answer. The
  match is now biased, and one module is kept by a winner-take-all.

## Conditions

| Condition | What changes |
|---|---|
| patterns | as above |
| no clean-up | the answer's clean-up without its veto by units outside a code, so an object that shares two units with the answer competes with it |

## Questions and measures

**The questions.** L55's path X r1 A r2 B r3 A r2 C, on four of the 11 objects, three trials a seed, with its
questions of one to four steps.

**The measures:**
- the questions of each length answered right;
- **wrong**: a question answered with the wrong object;
- **confused**: of the wrong answers, the share whose code shares two units with the right one's.

Settings were tuned on 8 tuning seeds and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L61_GPU=8`, 3 min 18 s for the two conditions on an RTX 4070), with
standard errors over seeds (`results/l61_lif_patterns_gpu.txt`):

| Condition | One | Two | Three | Four | Wrong | Confused |
|---|---:|---:|---:|---:|---:|---:|
| patterns | 0.92 ± 0.03 | 0.95 ± 0.02 | 0.93 ± 0.03 | 0.87 ± 0.04 | 0.01 ± 0.00 | 0.33 ± 0.33 |
| no clean-up | 0.47 ± 0.05 | 0.45 ± 0.05 | 0.42 ± 0.04 | 0.49 ± 0.05 | 0.54 ± 0.03 | 0.62 ± 0.05 |

**Patterns.** With 11 objects as patterns of 3 units out of 8 in each module, the path is walked at 0.87 to 0.95 on
one to four steps. With L60's localist modules (6 objects, a population each) it was walked at 0.98 to 1.00.
- A failed question gets no answer rather than a wrong one (wrong 0.01).
- A module holds its pattern on 8 units, whatever the number of objects; a localist module would need 11 for these
  11 objects.
- Confused is the share of the wrong answers, about one in a hundred; its error over seeds is wide (0.33 ± 0.33)
  because only a few seeds have a wrong answer at all.

**No clean-up.** Without the veto by units outside a code, half the answers are wrong (0.54). Of those, 0.62 share two
units with the right object: the confusion of overlapping codes, which the clean-up's veto prevents.


**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l61_lif_patterns_brian2_check.txt`, 34 min on
Brian2 for 16 runs): the gain of patterns over no clean-up, paired by seed, at four steps +0.292 on both (difference 0.000 ± 0.109), on the wrong answers −0.562 against −0.542 (difference −0.021 ± 0.014).

## Limits

- **The codes are chosen and fixed.** Eleven codes on 8 units; the 7 with overlap one are a Steiner-like set.
  Random codes, or more objects, would overlap more.
- **The clean-up memory is localist.** It has one population per object, outside the modules, so the answer's
  readout still grows with the number of objects; only the modules no longer do.
- **The first step by content needs a winner-take-all among the modules.** One module is matched at a time.
- **The relations are still localist**, one pointer set per relation.
- **The step runs on L50's clock.**
- **Not checked on Brian2.**
- **Functional markers only** (§9.3, §9.4).

## Then

- **Patterns for the relations and the pointers.** The binding of a relation to its link becomes a pattern too (the
  SPA's circular convolution, or Papadimitriou's assemblies), so that the number of relations no longer multiplies
  the pointers.
- **The step on the loop.**
