# Experiment 19: a hierarchy for role binding (`e19_hierarchy.py`)

Roadmap step 8 (§9.7), "both at once". In experiment 18 the areas design answers both ways but never
chains: an object is one group of units per area (its **copies**), and nothing links them. Two levels are
added above the copies, and each is lesioned:

```
level 2   node of a fact      (allocated at the first presentation, no pattern)
             /        \
level 1   A (concept)   B (concept)      (identity, the same in every role)
          |     \        /     |
level 0   A·s   A·t    B·s    B·t        (copies in the areas: they carry the role)
```

The setup is experiment 18's areas design (six objects, six facts in a cycle, ten presentations each,
two input channels and residual plasticity), with room in the workspace for five groups
(`workspace_capacity` 15).

## Level 1: concepts (`concept_area`)

An **identity pathway** encodes an object through a rotation of its own, the same whatever the role. Its
groups are the concepts. An object seen alone, before the facts, is shown through its area and through
the identity pathway at once, so its copy and its concept get linked. Getting this to work took five
choices, each forced by a failure seen in the traces:

| Choice | Without it |
|---|---|
| The identity pathway is a second input module: its input is split against the concepts' prediction only, and the copies' input against the copies' | Four stimuli summed into one input: each object matched the sum at about 0.5, the residual stayed high, and its reset suppressed everything |
| Concepts have their own inhibition | Two copies and two concepts could not be active at once under one inhibition: only two of the four survived |
| The identity pathway sees one object at a time: two objects in view give it no input | Concepts of two objects seen together got linked to each other and to each other's copies: a symmetric link with no roles, as in experiment 18's control |
| Links that touch a concept learn at the identity pathway's own surprise | The same contamination, through the copies' surprise |
| A concept drives its copies only in thought (no input, recalling), and a unit joins a state by its links to the state's units of its own kind (concepts, or the others) | A concept brought up its copy in every role during perception; a recalled target was kept out of the cue's state by the cue's concept |

## Level 2: conjunction nodes (`conjunction_nodes`)

When a state ignites under input, its copies and those of the state just before it (within
`successor_window`) are its **conjunction**. If no node binds them all, a node is allocated:

- three units with no pattern, so no input reaches them, they predict nothing and match nothing;
- linked at once to the copies of the conjunction (`node_link` 1), links that Hebbian learning doesn't
  change afterwards;
- a node made in the last `successor_window` steps that binds part of the conjunction and nothing else
  is extended instead, since the conjunction is still being perceived.

A fact seen in turn (time) is then bound like a fact seen at once (place): the source's state is the one
just before the target's. Nodes bind copies only, not concepts.

A node alone could not bring back the copies it binds against inhibition. With its gain doubled
everywhere, perception locked into attractors. Its drive is doubled in thought only (`node_gain` 2),
like a concept's.

## Conditions

| Condition | Concepts | Nodes | Role |
|---|---|---|---|
| flat | | | experiment 18's areas design |
| concepts | yes | | the lesion of the nodes |
| nodes | | yes | the lesion of the concepts |
| concepts and nodes | yes | yes | the design |
| both, area inhibition | yes | yes, at gain 1 | each area of input, the concepts and the nodes inhibited by their own activity and half of the others' (`area_inhibition`, `inhibition_across` 0.5) |

## Worlds and questions

The three worlds of experiment 18 (place, time, mixed) and their questions: forward, backward, reversed,
chain, novel (experiment 18's file). Two more measures:
- **perceived:** share of presentations in which both objects of the fact were held in a state, each in
  its area;
- **nodes:** nodes made per fact.

A fourth world, **crossed**, is where nodes should matter. Three sources, two relations (two more
objects, seen in a third area) and three targets; source *i* under relation *j* acts on target
*(i + j) mod 3*, all by place. Given a source and a relation, the source's links point to two targets and
the relation's to all three: pairwise links can't tell the target, a node binding the three can.
- **crossed:** cue the source and the relation at once: is the target first in the target's area? Chance
  is about 1/3.
- **any:** cue the source alone: is the first target one of its two?

## Results

20 seeds, with standard errors over seeds.

**Place:**

| Condition | Forward | Backward | Reversed | Chain | Novel | Perceived | Nodes |
|---|---:|---:|---:|---:|---:|---:|---:|
| flat | 0.99 ± 0.01 | 0.98 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.92 ± 0.01 | 0.00 ± 0.00 |
| concepts | 0.97 ± 0.02 | 0.98 ± 0.01 | 0.03 ± 0.01 | 0.40 ± 0.04 | 1.00 ± 0.00 | 0.90 ± 0.01 | 0.00 ± 0.00 |
| nodes | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.92 ± 0.01 | 1.00 ± 0.00 |
| concepts and nodes | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.81 ± 0.02 | 1.00 ± 0.00 |
| both, area inhibition | 0.18 ± 0.02 | 0.19 ± 0.02 | 0.14 ± 0.02 | 0.07 ± 0.02 | 0.30 ± 0.11 | 0.50 ± 0.04 | 2.95 ± 0.14 |

**Time:**

| Condition | Forward | Backward | Reversed | Chain | Novel | Perceived | Nodes |
|---|---:|---:|---:|---:|---:|---:|---:|
| flat | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 |
| concepts | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.26 ± 0.03 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 |
| nodes | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| concepts and nodes | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| both, area inhibition | 0.93 ± 0.02 | 0.09 ± 0.03 | 0.00 ± 0.00 | 0.83 ± 0.04 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.02 ± 0.02 |

**Mixed** (three facts by place, three by time):

| Condition | Forward | Backward | Reversed | Chain | Novel | Perceived | Nodes |
|---|---:|---:|---:|---:|---:|---:|---:|
| flat | 1.00 ± 0.00 | 0.48 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.96 ± 0.01 | 0.00 ± 0.00 |
| concepts | 0.61 ± 0.03 | 0.13 ± 0.02 | 0.00 ± 0.00 | 0.14 ± 0.02 | 0.50 ± 0.11 | 0.95 ± 0.01 | 0.00 ± 0.00 |
| nodes | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.96 ± 0.01 | 1.00 ± 0.00 |
| concepts and nodes | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.13 ± 0.02 | 1.00 ± 0.00 | 0.94 ± 0.01 | 1.00 ± 0.00 |
| both, area inhibition | 0.45 ± 0.07 | 0.29 ± 0.03 | 0.12 ± 0.02 | 0.15 ± 0.03 | 0.35 ± 0.11 | 0.75 ± 0.05 | 2.54 ± 0.10 |

**Crossed:**

| Condition | Crossed | Any | Perceived | Nodes |
|---|---:|---:|---:|---:|
| flat | 0.28 ± 0.05 | 0.45 ± 0.06 | 0.02 ± 0.01 | 0.00 ± 0.00 |
| concepts | 0.22 ± 0.04 | 0.35 ± 0.07 | 0.01 ± 0.01 | 0.00 ± 0.00 |
| nodes | 0.22 ± 0.04 | 0.50 ± 0.07 | 0.03 ± 0.01 | 1.19 ± 0.11 |
| concepts and nodes | 0.18 ± 0.03 | 0.33 ± 0.06 | 0.01 ± 0.01 | 0.91 ± 0.07 |
| both, area inhibition | 0.31 ± 0.03 | 0.60 ± 0.05 | 0.10 ± 0.02 | 0.97 ± 0.07 |

## What it shows

- **Nodes make every fact answerable both ways, whatever its format.** One node per fact forms (1.00),
  and the source comes back from the target (backward 1.00) in the time world, where experiment 18's
  areas design was at 0.00, and in the mixed world (1.00 against 0.48). The reverse never comes (0.00).
  A node is allocated at once from known copies, so this holds for combinations never seen.
- **Concepts make facts chain for the first time in the areas design.** With concepts alone the chain goes
  from 0.00 to 0.40 ± 0.04 by place and 0.26 ± 0.03 by time. Recall then runs from a fact to the next
  that shares an object, through the object's concept. In the traces it runs as often backward along the
  cycle as forward: by place nothing in the links says which way a fact goes, so the walk is undirected.
  In the mixed world concepts alone cost forward answers (0.61), where facts of the two formats compete.
- **Together they don't add up.** With both levels, the chain falls back to 0.00 by place and by time,
  for two different reasons, seen in the role viewer (`--experiment 19`, seed 0):
  - **by place, a node holds recall in the fact.** The cue's fact (source, target, the source's concept
    and the node) is completed and held for the whole 1500 steps, or ignites again and again. The
    target's concept can't bring up its other copy against it. A node strong enough to bring back a fact
    from one part (backward) is strong enough to keep the stream there;
  - **by time, the stream moves on but no state forms.** After the cue's fact and the target with its
    concept, activity runs along the cycle through the other targets and their concepts, as with
    concepts alone, but blurred over several groups at once: no state ignites, so nothing is read as an
    answer.
- **Inhibition by area shows the other side of the trade-off.** With nodes at gain 1 and each area
  inhibited mostly by itself, the stream goes from fact to fact along the successor links of the time
  world (chain 0.83 ± 0.04), but nodes no longer complete a fact (backward 0.09). By place,
  perception fails (0.50) and nodes multiply (2.95 per fact): objects held in areas of their own sustain
  each other.
- **The crossed world tests nothing yet: three objects at once are not perceived.** The source, the
  relation and the target were held together in at most 0.10 of the presentations. All conditions are
  near chance (crossed 0.18 to 0.31, chance about 1/3). The advantage of nodes over pairwise links can't
  be measured until three objects can be held at once.

So the roadmap's criterion for "both at once", a chain and a backward answer in the same system, is not
met. Each level does what it was built for when alone: nodes bind a fact so it can be asked both ways,
concepts carry an object's identity across roles. What's missing is a way to **release** a completed
fact and move on through a shared object: a control over the stream, which the free dynamics doesn't
give.

## Limits

- The identity pathway, its own inhibition, its one object at a time, and its silence during perception
  are choices given by hand, each found from a failure on 1 to 4 seeds. So is `node_gain`, and so are the
  conjunction rule (the state and the one before) and the extension rule.
- The novel object's source copy is made during the facts, when the identity pathway sees two objects
  and is silent: it is never linked to its concept.
- The chain, where it holds, is an undirected walk by place and follows successor links by time.
- One-shot learning was planned but not measured on its own: nodes are made at the first presentation,
  but the questions are asked after ten.
- In the crossed world the failure is perception, not binding: it measures nothing about nodes.
