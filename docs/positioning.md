# Where the project stands against the literature

Written 2026-12-06 after a quick search and one paper read in full; to be redone properly (a day of reading) before
any claim is made to a supervisor. Aim: a proposal for a PhD, if possible with Chris Eliasmith's group; otherwise
with Stanislas Dehaene's. For the second, what matters is different: the global workspace (the essay's ground, and the
rate model here), his group's work on a "language of thought" (sequences and geometric shapes described by nested
rules, compressibility predicting behaviour and brain signals), and contact with human data. Not searched yet: to be
read before the framing is written for him.

## What exists

- **Semantic Pointer Architecture, Spaun** (Eliasmith). Binding by circular convolution in spiking neurons, clean-up
  memories, action selection by a basal ganglia model.
- **Crawford, Gingerich & Eliasmith, Cognitive Science 2015** (read in full). WordNet, 117,659 items, in 2.5 million
  spiking neurons; five relation types; a single link read at 99%, hierarchies up to 13 levels at 98%. Each item has
  a random identity vector apart from its content, so items that look alike stay distinct. By its own words: no
  online learning (the weights are derived offline), no control (the experimenter sequences each step); both are its
  stated future work. No inheritance with exceptions.
- **Wavefront planning in spiking networks** (Ponulak & Hopfield 2013; cited from memory, not read again).
- **Assemblies**: assembly calculus (Papadimitriou et al. 2020), assembly projections for binding (Müller,
  Papadimitriou, Maass & Legenstein 2020), planning in the blocks world (d'Amore et al. 2022).
- **Cognitive maps generalised to relations**: the Tolman-Eichenbaum Machine (2020), a spiking version (preprint, 2025).
- **Knowledge graphs in trained spiking networks**: Dold et al. 2022, GRSNN 2024.
- **Jackendoff 2002**: the challenges to neural models (the problem of two among them), which our `types` control
  addresses directly.

## What a program does as well

Everything, as a function: a dictionary and a breadth-first search answer L68's questions exactly and at once. The
same holds for the literature (the WordNet network is a lookup table; Spaun's tasks are trivial for a script). No
work in this field wins on capability. What a program does not give: predictions about a brain (times, patterns of
error, limits of capacity, effects of lesions) and constraints that explain. This is why each experiment reports
measures of that kind (CLAUDE.md).

## Where ours could add something

1. **Knowledge acquired online, in one showing**, then queried and used to act: new individuals and new facts while
   the network runs. Crawford 2015 leaves it to future work. To be said with it: our memory is held in activity, not
   in synapses, and the scale is 13 tokens.
2. **Control by the network itself**: which relation to follow next. Today the protocol sequences the steps of a
   question and paces the wave; this is our largest gap and Crawford 2015's other stated future work. First piece
   planned: inheritance with exceptions, where the network itself goes up `is a` when its own link leads nowhere.
   Done since: L69 (the climb is the search's own, inherited 0.91, about 1.1 s a level) and L70 (a question of up to
   three relations held in slots and followed with nothing named from outside: 0.85 to 0.93, about 800 ms a relation),
   L71 (the order of the relations taken from the telling) and L72 (the answer stored as a link at the loop's own
   end and asked in one step afterwards, 0.85: the two angles meet, a fact written by the network's own reasoning
   while it runs; and what an entity loaded with facts costs: a token unreadable past three links under a veto, false
   answers to what it lacks under a count) L73: a definition told once is applied to any individual, computed the first time and
   retrieved the second (2.2 s, then 1.0 s), item by item: the pattern of instance-based automatization (Logan
   1988), here from a circuit, to be checked against that literature before it is claimed.
3. **The whole loop in one network**: explore, map, place knowledge, query, plan, act. Integration alone is a weak
   argument.
4. **A link store in fast synapses**, for biological realism (not started).

Open: what the essay's theory predicts that the SPA does not. A supervisor will look for that sentence.

The time and load measures against human data (hierarchies, automatization, the fan effect), a first reading:
`docs/design/predictions_human_data.md`.
