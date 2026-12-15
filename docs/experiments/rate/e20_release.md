# Experiment 20: releasing a bound fact (`e20_release.py`)

Roadmap step 8 (§9.7). In experiment 19, concepts over an object's copies made facts chain, and a node per
fact made them answerable backward. With both, the chain was lost, for two reasons seen in the role
viewer:
- **by place**, the completed fact held recall;
- **by time**, recall moved on along the cycle, but blurred over several objects, and settled into no
  state, so nothing was read as an answer.

Three ways to release a fact were proposed: nodes that tire, a dedicated recall area, and an outside
control. Only the first two are tested here; the third is left for later.

## Conditions

All have experiment 19's concepts and nodes (`release_condition` in `proto.rate.roles`).

| Condition | What changes |
|---|---|
| e19 | nothing: experiment 19's design |
| content coherence | the workspace measures coherence on the content only, copies and nodes, and leaves out the concepts and recall groups that steer it (`content_coherence`) |
| concept competition | inhibition among concepts four times as strong (`concept_inhibition` 4) |
| settled | both of the above, so that recall settles into one state per object |
| settled, tiring nodes | and nodes adapt three times as strongly as copies (`node_adaptation` 3) |
| settled, recall area | and a recall group per concept (`recall_area`): units with no pattern, in an area of their own with a sharp competition (`recall_inhibition` 4), driven by the concept and feeding it back at half strength. Whenever a state binds a copy in the source's area with one in the target's, a successor link is set from the source object's recall group to the target's |
| settled, recall area, undirected | the same links set both ways: the lesion of direction |

The two settings of "settled" came from the traces:
- **Content coherence.** With concepts, a state holds an object's copy with another object's concept or
  recall group, which aren't linked to it. Measured over all units, coherence stayed near 0.7, under the
  0.85 needed to ignite.
- **Concept competition.** Without it, the previous object's concept stayed active with the next one's,
  so two objects were held at once.

## Results

Questions and measures as in experiment 19. 20 seeds, with standard errors over seeds.

**Time:**

| Condition | Forward | Backward | Reversed | Chain | Novel | Perceived | Nodes |
|---|---:|---:|---:|---:|---:|---:|---:|
| e19 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| content coherence | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.15 ± 0.03 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| concept competition | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.51 ± 0.03 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| settled | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | **1.00 ± 0.00** | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| settled, tiring nodes | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| settled, recall area | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| settled, recall area, undirected | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |

**Place:**

| Condition | Forward | Backward | Reversed | Chain | Novel | Perceived | Nodes |
|---|---:|---:|---:|---:|---:|---:|---:|
| e19 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.81 ± 0.02 | 1.00 ± 0.00 |
| content coherence | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.91 ± 0.01 | 1.00 ± 0.00 |
| concept competition | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.91 ± 0.01 | 1.00 ± 0.00 |
| settled | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.91 ± 0.01 | 1.00 ± 0.00 |
| settled, tiring nodes | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.91 ± 0.01 | 1.00 ± 0.00 |
| settled, recall area | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.91 ± 0.01 | 1.00 ± 0.00 |
| settled, recall area, undirected | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.91 ± 0.01 | 1.00 ± 0.00 |

**Mixed** (three facts by place, three by time):

| Condition | Forward | Backward | Reversed | Chain | Novel | Perceived | Nodes |
|---|---:|---:|---:|---:|---:|---:|---:|
| e19 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.13 ± 0.02 | 1.00 ± 0.00 | 0.94 ± 0.01 | 1.00 ± 0.00 |
| content coherence | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.13 ± 0.02 | 1.00 ± 0.00 | 0.95 ± 0.01 | 1.00 ± 0.00 |
| concept competition | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.16 ± 0.02 | 1.00 ± 0.00 | 0.95 ± 0.01 | 1.00 ± 0.00 |
| settled | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.00 ± 0.00 | 0.17 ± 0.02 | 1.00 ± 0.00 | 0.95 ± 0.01 | 1.00 ± 0.00 |
| settled, tiring nodes | 1.00 ± 0.00 | 0.50 ± 0.00 | 0.00 ± 0.00 | 0.17 ± 0.02 | 1.00 ± 0.00 | 0.95 ± 0.01 | 1.00 ± 0.00 |
| settled, recall area | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.17 ± 0.02 | 1.00 ± 0.00 | 0.95 ± 0.01 | 1.00 ± 0.00 |
| settled, recall area, undirected | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.17 ± 0.02 | 1.00 ± 0.00 | 0.95 ± 0.01 | 1.00 ± 0.00 |

## What it shows

- **By time, one system now chains and answers backward.** With recall settled, forward, backward and
  chain are all 1.00 and the reverse never comes (0.00). This is the roadmap's criterion for "both at
  once", met for facts seen in turn. Neither setting is enough alone: content coherence gives 0.15 and
  concept competition 0.51; together, 1.00. Experiment 19's failure by time was a failure to settle, not a
  missing structure.
- **The recall area adds nothing measurable, and neither does its direction.** By time it changes no
  number. The successor links that the time format already learns between states give the direction,
  and the recall groups only follow them; in the traces they take turns with the objects. By place they
  never start: the cue's concept stays weak (about 0.45) and can't drive its recall group past threshold.
- **Tiring nodes release too soon.** By time, a node that tires before the source has come back loses the
  backward answer (0.00); by place it changes nothing.
- **By place nothing releases the fact.** The chain stays at 0.00 in every condition. The cue's fact is a
  deep attractor: source and target copies are bound twice, by their node and by the symmetric link
  learned when they were seen together (near 1.00 after ten presentations). In probes on 3 seeds (with a setting since
  removed), slowing that link's learning to 0.5 changed nothing, and to 0.2 or 0 the fact no longer ignited at all during
  perception, so no node formed (forward 0.72 and 0.00). The mixed world chains no better (0.17): a chain
  needs the target's own fact, and half the facts are given by place.

## Limits

- The two settings of "settled" are new hand choices, found on 1 to 3 seeds: what counts as content for
  coherence, and how hard concepts compete.
- The recall area is tested in one form: its links set at once, from the source's area to the target's,
  and fed by the concepts. A recall area driven by the copies, or by attention, is untested.
- By place, the release is still missing. The attractor of a fact seen at once is made by the same
  co-activation that makes the fact perceived; releasing it seems to need something that acts on the
  stream (a control), not one more link.
- Experiment 19's settings are kept, including its own hand choices for concepts and nodes.
