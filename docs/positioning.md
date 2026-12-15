# Where the project stands against the literature

Written 2026-12-06 after a quick search and one paper read in full, brought up to date with the experiments on
2026-12-15 (through L109; the literature itself was not searched again); to be redone properly (a day of reading)
before any claim is made to a supervisor. `docs/synthesis.md`, "Against the literature", gives the short form, with
the references on rules, induction and signalling games added since L83. Aim: a proposal for a PhD, if possible with Chris Eliasmith's group; otherwise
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
   the network runs. Crawford 2015 leaves it to future work. To be said with it: our memory was held in activity, not
   in synapses until L80 (in fast synapses since), and the scale is 11 to 18 tokens.
2. **Control by the network itself**: which relation to follow next. On 2026-12-06 the protocol sequenced the steps of a
   question and paced the wave; this was our largest gap and is Crawford 2015's other stated future work. The first piece
   planned: inheritance with exceptions, where the network itself goes up `is a` when its own link leads nowhere.
   Done since: L69 (the climb is the search's own, inherited 0.91, about 1.1 s a level) and L70 (a question of up to
   three relations held in slots and followed with nothing named from outside: 0.85 to 0.93, about 800 ms a relation),
   L71 (the order of the relations taken from the telling) and L72 (the answer stored as a link at the loop's own
   end and asked in one step afterwards, 0.85: the two angles meet, a fact written by the network's own reasoning
   while it runs; and what an entity loaded with facts costs: a token unreadable past three links under a veto, false
   answers to what it lacks under a count) L73: a definition told once is applied to any individual, computed the first time and
   retrieved the second (2.2 s, then 1.0 s), item by item: the pattern of instance-based automatization (Logan
   1988), here from a circuit, to be checked against that literature before it is claimed. Since: L75 puts L69 to
   L74 in one session (0.95 of 440 questions on 40 held-out seeds); puzzles solved by acting on what was told (L76 to
   L78), facts and rules found by trying and written by the network (L79, L83, L85 to L89), the world itself found by
   walking (L90 to L92), rules chained, applied to things never seen and holding a variable (L93 to L97), and the
   world's time kept by a clock the network learns (L98 to L100). What is still paced from outside: the planning
   wave, the ticks of an attempt, the world's part.
3. **The whole loop in one network**: explore, map, place knowledge, query, plan, act; since L84, from pixels (a
   spiking eye trained offline) to a rule induced and used, in one session. Integration alone is a weak argument.
4. **A link store in fast synapses**, for biological realism: done (L80), a three-factor rule, the same answers as the
   latches with 2.4 times fewer neurons; the kind of local rule neuromorphic chips run (Loihi 2).
5. **Knowledge passed between two networks** (L101 to L109): a rule told and said, knowledge split and asked for, then
   signs agreed from shared successes alone (a Lewis signalling game, Lewis 1969, Skyrms 2010; the robots' naming
   games, Steels), heard through a cochlea, taught by a person pointing (fast mapping, Carey and Bartlett 1978), and
   two signs whose order carries two roles (L107). The games are classical; what is ours is that a convention is
   written by the same spiking write as a fact, and a word heard enters the same loop of questions as a thing seen.
   For Dehaene's "language of thought" this is the nearest point of contact, and still far from it: two roles, two
   words, no recursion.

Open: what the essay's theory predicts that the SPA does not. A supervisor will look for that sentence.

The time and load measures against human data (hierarchies, automatization, the fan effect), a first reading:
`docs/design/predictions_human_data.md`.
