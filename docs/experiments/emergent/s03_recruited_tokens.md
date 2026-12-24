# Experiment S03: tokens and links with no place of their own (`experiments/emergent/s03_recruited_tokens/`)

In the wired circuits a token is a place: token 7 has its own neurons, and so has each of its links. Here there are only
pools of alike cells. A new thing, or a new fact, recruits the cells it finds, and they are bound in one go by L80's
rule. This is experiment 2 of `docs/design/emergent_circuits.md`: do tokens and links survive that?

## The circuit (`experiments/lib/recruited_tokens`)

Four areas of one kind, 800 excitatory cells each under shared inhibition:

| Area | What an assembly stands for | Recruited by |
|---|---|---|
| `shown` | the thing looked at (a token) | its features |
| `current` | the same token, where the network stands; tied to the first both ways | the token in `shown` |
| `link_on` | one fact, written onto the token shown | the current token and a relation |
| `link_back` | the same fact the other way, written onto the current token | the token shown and the inverse relation |

- **Recruitment.** A signal of novelty drives the whole area evenly. Fixed random synapses, heard only then, favour some
  cells for each content.
- **Excitability that rises with disuse.** An inhibitory population active only at recruitment has plastic synapses
  onto the area (S01's rule). They grow on the cells that fire and fall back on the others, so a cell just used is
  passed over, and comes back after a while.
- **One-shot binding.** Every stored synapse is L80's: written when both ends fire at 50 Hz or more under the write
  signal.
- **Holding.** An assembly holds itself by slow recurrent synapses, bounded by two inhibitions, one with a high
  threshold.
- **A fact needs its two inputs.** The link areas are under a steady inhibition that one input alone does not overcome.

An assembly has about 30 cells in `shown`, 50 in `current`, 45 in the link areas. The circuit has 6256 neurons, against 292,510
for the wired L68 (which also holds the wave and the walk of its fetches; those are not here).

**What is still given.** The protocol says when something is new (as L68's does), when to write, and names the relation
of each step. The answer is read by probe cells, one a token, taught when the token is recruited; nothing in the
network hears them.

Values were chosen by hand on tuning seeds 0 to 5; seeds 12 to 19 were looked at to choose between the last two
settings. The report seeds were run once.

## 1. L68's questions (`2_placed_knowledge`)

The same draws as the wired L68, so the same worlds and questions seed by seed: 13 tokens (nine places, two doors, two
keys that look alike) and 15 facts. The fetches are not asked: they need the wave and the walk.

GPU, 12 report seeds (100 to 111), mean ± standard error over seeds; `results/s03_2_placed_knowledge_gpu.txt`,
`results/l68_1_things_s03_seeds_gpu.txt`:

| Questions right | one fact | none | fact and move | through a key | three links | the five kinds |
|---|---|---|---|---|---|---|
| wired L68 (`bound`) | 0.97 ± 0.03 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.96 ± 0.04 | 0.92 ± 0.08 | 0.977 ± 0.023 |
| **recruited** | 0.97 ± 0.03 | 0.89 ± 0.05 | 0.92 ± 0.06 | 0.92 ± 0.06 | 0.92 ± 0.08 | **0.924 ± 0.022** |
| recruited, no excitability rule (`by chance`) | 0.08 ± 0.06 | 0.00 ± 0.00 | 0.04 ± 0.04 | 0.08 ± 0.06 | 0.08 ± 0.08 | 0.053 ± 0.018 |
| recruited - wired, seed by seed | 0.00 ± 0.00 | -0.11 ± 0.05 | -0.08 ± 0.06 | -0.04 ± 0.07 | 0.00 ± 0.12 | -0.053 ± 0.031 |

- **Facts are recalled at the wired rate.** Overall the store is 0.053 ± 0.031 below, under 2 standard errors.
- **It is worse at saying nothing.** Where a relation leads nowhere, it answers 0.11 ± 0.05 of the time; the wired circuit
  never does. Wrong answers are 0.05 ± 0.02 of the questions against 0.00: an assembly that shares cells with the right
  one can be lit in its place.
- The two links that name the place of a key (`goal token`) are right 0.96 ± 0.04 of the time.

**What the control `by chance` shows, and what it does not.** With no excitability rule, assemblies do not fall at random:
the first one, which already holds itself, wins every later recruitment, and assemblies share 0.8 to 0.9 of their cells.
On six tuning seeds, a stronger random drive (x1.5 to x4, with or without a weaker even one) changed little: 0.03 to 0.12 of the
questions right. So in this circuit something must keep used cells out. Whether that something has to be excitability is
the question of section 3.

**On Brian2** (`recruited`, report seeds 100 to 107, `results/s03_2_placed_knowledge_brian2.txt`): 0.885 ± 0.044 of all the
questions right (goal token included) against 0.952 ± 0.020 on the GPU for the same seeds, 0.067 ± 0.051 apart. No measure is 2 standard errors
apart, but six of the seven lean the same way, so eight seeds do not exclude a slightly lower rate.

## 2. Load and likeness (`1_load`)

n things (four features of 24) and n facts, each written both ways. GPU, the same 12 seeds;
`results/s03_1_load_gpu.txt`. *One*: a fact asked from either end. *Two*: two facts in a row. *None*: a relation that leads
nowhere, which nothing should answer.

| Things and facts | recall | one | two | none | all questions |
|---|---|---|---|---|---|
| 6 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.000 ± 0.000 |
| 12 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.95 ± 0.03 | 0.98 ± 0.01 | 0.987 ± 0.006 |
| 18 | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.94 ± 0.02 | 0.90 ± 0.03 | 0.968 ± 0.006 |
| 24 | 1.00 ± 0.00 | 0.93 ± 0.02 | 0.81 ± 0.04 | 0.77 ± 0.05 | 0.898 ± 0.013 |
| 36 | 0.99 ± 0.01 | 0.75 ± 0.03 | 0.61 ± 0.04 | 0.55 ± 0.06 | 0.756 ± 0.021 |
| 48 | 0.95 ± 0.02 | 0.65 ± 0.04 | 0.34 ± 0.06 | 0.43 ± 0.06 | 0.636 ± 0.021 |
| 6, by chance | 0.17 ± 0.04 | 0.19 ± 0.04 | 0.12 ± 0.03 | 0.14 ± 0.06 | 0.157 ± 0.028 |
| 12, by chance | 0.08 ± 0.01 | 0.09 ± 0.02 | 0.02 ± 0.01 | 0.04 ± 0.04 | 0.066 ± 0.008 |
| 24, by chance | 0.05 ± 0.02 | 0.02 ± 0.01 | 0.02 ± 0.01 | 0.00 ± 0.00 | 0.025 ± 0.006 |

**Stated load: 18 things and 18 facts** for these 800 cells an area.

Twelve things in pairs whose two members share m of their four features:

| Shared | recall | one | two | none | taken for its twin (recall) |
|---|---|---|---|---|---|
| 0 | 1.00 ± 0.00 | 0.98 ± 0.01 | 0.95 ± 0.02 | 0.98 ± 0.01 | 0.00 ± 0.00 |
| 1 | 1.00 ± 0.00 | 0.98 ± 0.01 | 0.99 ± 0.01 | 0.94 ± 0.02 | 0.00 ± 0.00 |
| 2 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.98 ± 0.02 | 0.93 ± 0.02 | 0.00 ± 0.00 |
| 3 | 1.00 ± 0.00 | 0.94 ± 0.02 | 0.85 ± 0.06 | 0.94 ± 0.02 | 0.00 ± 0.00 |
| 4 (they look the same) | 0.47 ± 0.02 | 0.40 ± 0.03 | 0.24 ± 0.05 | 0.58 ± 0.07 | 0.51 ± 0.02 |

## 3. Against a true lottery (`3_lottery_load`, `4_lottery_questions`)

Does the excitability rule choose cells better than chance, or does it only keep the first assembly from capturing the
later ones? In `experiments/lib/lottery_tokens` the recruitment is taken away: no excitability rule, no novelty drive.
**The draw comes from outside**: at each recruitment the protocol drives a set of cells drawn beforehand, and an inhibition
of the whole area keeps every other cell out at that moment. Binding, holding and the probe are S03's. The sets have the
sizes S03 writes (50, 66, 70 and 74 cells, area by area, tuning seed 0). Two ways to draw:

- `drawn`: each set at random among all 800 cells, used or not.
- `dealt`: without replacement. The cells are shuffled and cut into disjoint sets, and shuffled again once they have all been
  used (after 16 things, 11 facts).

The three drives of the draw were set on tuning seeds 0 to 2. GPU, the same 12 report seeds and the same worlds;
differences are taken seed by seed. `results/s03_4_lottery_questions_gpu.txt`, `results/s03_3_lottery_load_gpu.txt`,
`results/s03_3_lottery_dealt_gpu.txt`.

| L68's questions | one fact | none | fact and move | through a key | three links | all, with the goal token | less `recruited` |
|---|---|---|---|---|---|---|---|
| recruited | 0.97 ± 0.03 | 0.89 ± 0.05 | 0.92 ± 0.06 | 0.92 ± 0.06 | 0.92 ± 0.08 | 0.929 ± 0.018 | |
| drawn | 0.97 ± 0.03 | 0.94 ± 0.04 | 0.96 ± 0.04 | 0.92 ± 0.06 | 1.00 ± 0.00 | 0.955 ± 0.018 | +0.026 ± 0.022 |
| dealt | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.000 ± 0.000 | +0.071 ± 0.018 |

All the questions of the load curve:

| Things and facts | recruited | drawn | drawn - recruited | dealt | dealt - recruited |
|---|---|---|---|---|---|
| 6 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| 12 | 0.987 ± 0.006 | 0.989 ± 0.007 | +0.002 ± 0.010 | 1.000 ± 0.000 | +0.013 ± 0.006 |
| 18 | 0.968 ± 0.006 | 0.983 ± 0.006 | +0.015 ± 0.010 | 0.996 ± 0.003 | +0.028 ± 0.008 |
| 24 | 0.898 ± 0.013 | 0.981 ± 0.005 | +0.083 ± 0.016 | 0.994 ± 0.003 | +0.097 ± 0.013 |
| 36 | 0.756 ± 0.021 | 0.858 ± 0.021 | +0.102 ± 0.022 | 0.992 ± 0.004 | +0.237 ± 0.021 |
| 48 | 0.636 ± 0.021 | 0.449 ± 0.017 | -0.188 ± 0.021 | 0.972 ± 0.007 | +0.335 ± 0.019 |

- **Excitability is a local way to get what a chance allocation gives, not an improvement on it.** The lottery does as well
  up to 18 things, and better at 24 and 36. What the rule adds is that no one outside has to draw.
- **At 48 the lottery falls below it, by silence**: one fact 0.07 ± 0.03, a relation that leads nowhere 0.98 ± 0.01 (nothing
  answers either), where `recruited` answers wrongly. The cause was not traced.
- **The ceiling is far above.** `dealt` still gets 0.97 at 48, on the same cells, sizes, binding and holding. So the loss of
  `recruited` with load comes from which cells are recruited, not from the synapses or the holding.

**The capacity law.** Disjoint sets fill an area at its size over an assembly's: 800 / 50 = 16 things, 800 / 70 = 11 facts. That
is not where the store fails: `dealt` holds 48 facts, over four times that, though from the twelfth on each fact shares
cells with earlier ones. `drawn` and `dealt` differ in one thing, how evenly the cells are used: at 48 facts a cell of
`dealt` is in two to five sets, one of `drawn` in none to eleven. The reading, not tested apart:
capacity is set by the cells used most, so a rule that spreads use evenly is what a better recruitment would need.

## 4. Each value moved by ±20 % (`2_placed_knowledge`, `--all`)

23 values, each at x0.8 and x1.2 with the others unchanged, on the 12 report seeds (`results/s03_2_sweep_gpu.txt`; the five kinds of
questions together, 0.924 ± 0.022 with the values as they are). No value was changed after this.

- Over the 46 settings the mean is 0.886 ± 0.010; 41 settings stay at 0.85 or above. None reaches the collapse of
  `by chance`.
- **Five settings lose clearly**, all on what lets a fact be lit and held:

| Setting | Questions right |
|---|---|
| hold of the link areas x0.8 | 0.64 ± 0.04 |
| steady inhibition of the link areas x1.2 | 0.71 ± 0.04 |
| the relation's synapses x0.8 | 0.74 ± 0.03 |
| drive of the high-threshold inhibition x0.8 | 0.75 ± 0.03 |
| the same x1.2 | 0.77 ± 0.05 |

- The excitability rule is not delicate: its rate, speed and ceiling at ±20 % give 0.89 to 0.96. Nor is the size of an area:
  640 cells 0.86 ± 0.03, 960 cells 0.92 ± 0.03.
- With 46 settings compared, one or two would pass 2 standard errors by luck; eight are below by that much, none above.

## What it predicts

- **Facts are lost before things.** Tripling the load from 12 to 36 leaves recognition at 0.99 and takes one fact to
  0.75, two in a row to 0.61.
- **Overload answers wrongly, it does not fall silent.** At 48, a question on one fact gets another token 0.34 ± 0.04
  of the time and no answer at all in about 0.01; a question with no answer gets one 0.57 of the time.
- **Old facts are not lost first.** At every load, facts of the first and last thirds are recalled alike (0.80 ± 0.04
  and 0.75 ± 0.06 at 36): interference spreads over the store, with no gradient of age.
- **Likeness costs late.** Two things that share half their features are as good as unlike; at three quarters, chains of
  two facts begin to fail (0.85) though each thing is still recognised; only at full likeness is one taken for the other,
  half the time.

## What was tried

- **No bound on the rate of a held assembly**: it ran away to over 400 Hz, or did not hold. The second, high-threshold
  inhibition settled it.
- **A slow rise of excitability** (target rate 0.5 Hz): at 36 things every cell was marked used and nothing more was
  recruited. At 4 Hz the cells come back in time.
- **One input enough to recall a fact**: a token alone lit its links. The steady inhibition on the link areas closed it.
- **A stronger pair of inputs and floor** (x1.15 to x1.2) on seeds 12 to 19: 0.865 ± 0.019 of questions right against
  0.942 ± 0.019 for the values kept.

## Limits

- Novelty, the moment of writing and the relation asked come from the protocol, and the steps are paced by its clock.
- The lottery's sets come from outside, from one table of 60 sets an area, whose order is drawn for each seed.
- The areas and what connects them are designed: only the choice of cells is not.
- No forgetting on purpose, no replacement of a fact by another: the store only fills.
- A question starts from a thing seen. Of two things that look the same, a look cannot say which.
- The probe is trained by the protocol; what is read is a decoder's answer, not an action.
- Paths (L68's fetches) are not here; they belong to experiment 4.
