# Experiment 12: allocation from a minimal sensory layer (`e12_senses.py`)

Roadmap step 2 (§9.11, §9.5). Until now an input named a concept: the experiment handed the mesh the
concept's own vector. Here the mesh starts empty and sees only what senses make of a few latent objects.

**The sensory layer** (`proto.perception.senses`, parameters in `Config` under "Senses"):

- **Objects.** 4 objects, each the normalised sum of 3 parts drawn from a pool of 12 random unit
  vectors in the mesh's 64-dimensional space. With a smaller pool, objects share parts (for step 7).
  A view can be whole or restricted to one part.
- **Senses.** 2 senses, each seeing a random 48-dimensional subspace of the latent space, with noise
  relative to the signal (`sense_noise` 0.5: an observation keeps about 0.8 of its similarity to the
  object's projection).
- **Input modules.** Each sense encodes its observation back into the mesh's space, exactly on its
  subspace. Nothing is learned, so two senses give two different projections of one object (their
  similarity is about 0.87 without noise, 0.70 at noise 0.5), and the mesh must find they are one.
- The world draws from its own generator, so the system's draws are unchanged.

**Protocol.** Each agent sees 80 presentations: an observation of a random object through a random
sense, held for 150 steps at strength 1, then 150 steps of no input, with learning. Allocation is the
placeholder rule: a new group of 3 replicas when no unit is within the novelty threshold (0.7), and
otherwise drift of the matching units toward the input (`pattern_lr` 0.02 per step). Then 40 new
observations are tested without learning.

- **groups**: groups of replicas formed, per object that exists;
- **covered**: share of objects that are the best match of at least one group;
- **fit**: a group's similarity to the latent of the object it matches best (one sense alone sees at
  most 0.87 of it);
- **recognised**: share of new observations some unit matches above the threshold (nothing new
  would be allocated);
- **correct**: share of new observations whose best-matching group is of their object;
- **ignited**: share of presentations during which a state held a group of the presented object.

Controls: the drift removed (`pattern_lr` 0, the lesion), a slow drift (0.02 / 150 per step, about one
step of 0.02 per presentation), and a world with no objects to find (each presentation of a new one).
20 agents per condition; means with standard errors.

**A. Noise**

| Condition | Groups per object | Covered | Fit | Recognised | Correct | Ignited |
|---|---:|---:|---:|---:|---:|---:|
| noise 0 | 1.31 ± 0.05 | 1.00 | 0.86 ± 0.01 | 1.00 | 1.00 | 1.00 |
| noise 0, slow drift | 1.30 ± 0.06 | 1.00 | 0.87 ± 0.01 | 1.00 | 1.00 | 1.00 |
| noise 0, no drift | 1.30 ± 0.06 | 1.00 | 0.86 ± 0.01 | 1.00 | 1.00 | 1.00 |
| noise 0.5 | 2.60 ± 0.12 | 1.00 | 0.79 ± 0.00 | 0.95 ± 0.01 | 1.00 | 1.00 |
| noise 0.5, slow drift | 2.08 ± 0.04 | 1.00 | 0.79 ± 0.00 | 1.00 ± 0.00 | 1.00 | 1.00 |
| noise 0.5, no drift | 2.19 ± 0.05 | 1.00 | 0.77 ± 0.00 | 0.99 ± 0.00 | 1.00 | 1.00 |
| noise 1 | 10.75 ± 0.00 | 1.00 | 0.61 ± 0.00 | 0.05 ± 0.01 | 1.00 | 0.79 ± 0.01 |
| noise 1, slow drift | 10.75 ± 0.00 | 1.00 | 0.61 ± 0.00 | 0.06 ± 0.01 | 1.00 | 0.79 ± 0.01 |
| noise 1, no drift | 10.75 ± 0.00 | 1.00 | 0.61 ± 0.00 | 0.06 ± 0.01 | 1.00 | 0.79 ± 0.01 |
| noise 0.5, no objects | 0.54 ± 0.00 | 0.54 | 0.77 ± 0.00 | 0.29 ± 0.01 | 0.52 ± 0.02 | 0.54 ± 0.00 |

Standard errors not shown are 0.00.

**B. Senses, at noise 0.5**

| Condition | Groups per object | Fit | Recognised |
|---|---:|---:|---:|
| one sense, all 64 dimensions | 1.04 ± 0.02 | 0.91 ± 0.00 | 0.99 ± 0.00 |
| one sense, 48 dimensions | 1.16 ± 0.05 | 0.78 ± 0.00 | 0.99 ± 0.00 |
| two senses, 48 dimensions | 2.60 ± 0.12 | 0.79 ± 0.00 | 0.95 ± 0.01 |
| two senses, 32 dimensions | 2.35 ± 0.06 | 0.63 ± 0.00 | 0.98 ± 0.01 |

Covered, correct and ignited are 1.00 in every row.

**C. How many objects, at noise 0.5** (parts not shared)

| Objects | Groups per object | Recognised | Ignited |
|---:|---:|---:|---:|
| 2 | 3.65 ± 0.35 | 0.97 ± 0.01 | 0.98 ± 0.01 |
| 4 | 2.60 ± 0.12 | 0.95 ± 0.01 | 1.00 ± 0.00 |
| 8 | 2.16 ± 0.04 | 0.96 ± 0.01 | 1.00 ± 0.00 |

**Results**

- **The units formed are the objects, split but never mixed.** Every object gets a group, every new
  observation is matched to a group of its own object (correct 1.00 in every condition with objects),
  and each presentation ignites a state of its object. With no objects to find, groups grow until the
  mesh is full (43 groups for 80 objects), which shows the count above follows the objects.
- **One object becomes about one group per sense.** With one sense, 1.04 to 1.16 groups per object;
  with two, 2.35 to 2.60. Nothing joins the two groups of an object: the mesh has no way to learn that
  two senses see one thing. The essay's answer (§5.2) is a hub unit linked to one unit per sense, which
  would need the two groups to be held together, as when both senses see the object at once. Here a
  presentation is seen by one sense only.
- **Noise splits objects further, and drift at every step makes it worse.** At noise 0.5, 2.60 groups
  per object with the usual drift, 2.19 without drift, 2.08 with the slow drift. The usual drift moves
  a unit by 0.02 at each of 150 steps, so it ends a presentation near the last observation rather than
  at a mean, and the next observation through the other sense falls out of its reach. The slow drift
  averages, and it is the only condition where every new observation is recognised (1.00). So the drift
  is the right mechanism at the wrong rate for noisy input. It was set for inputs that never varied.
- **At noise 1 allocation breaks.** Observations of one object are less similar to each other (about
  0.45) than the novelty threshold, so nearly every presentation allocates, the mesh fills (43 groups),
  and only 0.05 of new observations are recognised. A threshold fixed in advance can't serve every
  level of noise.
- **More presentations per object, more groups.** With 2 objects each is seen about 40 times and
  splits into 3.65 groups; with 8, about 10 times and 2.16. Splitting goes on as observations
  accumulate, since a rare noisy observation allocates and nothing ever merges groups.

**Limits.** The encoders are fixed and exact on their subspace, so a sense loses information but adds
no distortion. Objects are random vectors, nearly orthogonal, so they never compete for a unit (part
sharing is there for step 7). The allocation rule is the placeholder; the residual of step 3 and the
specialisation of step 6 are meant to replace it.

Functional markers only (§9.3, §9.4). Running time: 1.7 min.
