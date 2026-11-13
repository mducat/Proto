# Experiment 16: a persistent residual becomes a subcategory (`e16_specialisation.py`)

Roadmap step 6, for the first half of claim C12 (§2, §9.5): a residual that persists across examples
seen whole is a usable pattern for a new unit, a subcategory. Falsifier: units made from residuals
predicting later input no better than units made from the whole input.

**Objects with kinds** (`proto.perception.senses`, `subcategories`, `sub_spread`). Each of 4 objects has 3 kinds,
its latent plus an offset of its own, orthogonal to it, of size 0.5. Two kinds of one object are then
at about 0.8 from each other, above the novelty threshold of 0.7, so plain allocation makes one group
per object and can't tell its kinds apart.

**Specialisation** (`allocation="specialise"`, in `Mesh.imprint`):

- **Match before allocating.** The input is compared with each group's pattern. With none within the
  novelty threshold, a new group is allocated. Otherwise only the best group drifts toward the input:
  competitive learning, where the placeholder moves every unit within the threshold.
- **A residual counts once per presentation.** At the first step of a presentation, the residual of
  the input against the best group counts toward the candidate residual it resembles (similarity to the
  candidate's mean at least 0.5, `persistence`), or starts a new one (4 at most per group). Below 0.2
  (`residual_min`) it counts for nothing.
- **Persistent means seen in 5 presentations** (`persistent_after`). The candidate then becomes a group
  of its own, at the parent's pattern plus the candidate's mean residual. The mesh records the parent.
- **The bias rule.** A candidate seen in at least 0.8 of the presentations the group matched since it
  started (`bias_share`) is the group's own error, and moves the group instead. This was found on 1 then
  3 seeds: a group starts at its first observation, which is noisy, so the residual of every later
  observation points back toward the object, persists, and became a spurious subcategory on objects that
  have no kinds (2.0 groups per object where there should be 1).

The default stays the placeholder, and the runs of experiments 01 to 15 are unchanged bit for bit.

**Protocol.** One sense seeing all 64 dimensions, noise 0.3, the slow drift of experiment 12 (0.02 per
presentation) in every condition. 240 presentations of a random kind of a random object, 100 steps of
input and 100 without, with learning. Then 60 new observations, without learning:

- **groups**: groups formed per object;
- **error**: 1 less the similarity of an observation to the group that matches it best;
- **kind**: share of observations whose best group is closest to their own kind among the object's
  kinds (chance 0.33);
- **object**: share whose best group is closest to their own object.

Conditions: plain allocation at the usual threshold (0.7) and at one fine enough to separate kinds
directly (0.85); specialisation; the lesion of persistence (a residual becomes a subcategory the first
time it is seen; the bias rule is off too, since every residual seen once would otherwise count as the
group's error); specialisation without the bias rule; and the last three on objects with no kinds. 20
agents per condition; means with standard errors.

| Condition | Groups per object | Error | Kind | Object |
|---|---:|---:|---:|---:|
| plain 0.7 | 1.38 ± 0.06 | 0.111 ± 0.002 | 0.43 ± 0.02 | 1.00 |
| plain 0.85 | 3.00 ± 0.00 | 0.062 ± 0.000 | 1.00 ± 0.00 | 1.00 |
| specialise | 3.91 ± 0.07 | 0.049 ± 0.000 | 1.00 ± 0.00 | 1.00 |
| no persistence | 10.50 ± 0.00 | 0.064 ± 0.001 | 0.96 ± 0.02 | 1.00 |
| no bias rule | 4.29 ± 0.07 | 0.049 ± 0.000 | 1.00 ± 0.00 | 1.00 |
| specialise, no kinds | 1.41 ± 0.04 | 0.043 ± 0.000 | | 1.00 |
| no persistence, no kinds | 10.50 ± 0.00 | 0.052 ± 0.000 | | 1.00 |
| no bias rule, no kinds | 1.94 ± 0.03 | 0.043 ± 0.000 | | 1.00 |

Object is 1.00 ± 0.00 in every row.

- **Subcategories form, and they predict new input better than plain allocation.** Specialisation ends
  with about one group per object and one per kind (3.9; 4 would be exact), every new observation goes
  to a group of its own kind, and the error is 0.049 against 0.111 for the placeholder, which can't
  tell kinds apart (0.43, near chance). So C12's falsifier is not met in this setting.
- **It also beats a threshold set for the kinds.** At 0.85, plain allocation separates the kinds too,
  but its error is higher (0.062). Its groups start at one observation and drift slowly, where a
  subcategory starts at the mean of the 5 residuals that made it, which averages the noise out. And
  0.85 was chosen knowing how far apart the kinds are; specialisation found them at the usual threshold.
- **Persistence is what makes it work.** Without it every residual above 0.2 makes a group, the mesh
  fills (42 groups, its capacity), and the error is no better than plain allocation at 0.85.
- **The bias rule removes most spurious subcategories, not all.** On objects with no kinds,
  specialisation still makes 1.41 groups per object, against 1.94 without the rule. The rest are
  residuals of noise that happened to persist, or a correction seen in fewer than 0.8 of presentations.

**Limits.** One sense, low noise, and kinds that are random offsets, nearly orthogonal to each other.
With two senses, experiment 12's split by sense would come first, and a residual between senses could
be taken for a kind. A subcategory has no link to its parent beyond the record in `Mesh.parent`, so
the mesh doesn't yet use the hierarchy (a desk recalling table). Five presentations, 0.5, 0.2 and 0.8
were set by hand, the last on 3 seeds. The allocation of experiments 01 to 15 and of the agents is
unchanged.

Functional markers only (§9.3, §9.4). Running time: 2.9 min.
