# Where the project stands against the literature

Written 2026-12-06 after a quick search and one paper read in full; searched again on 2026-12-17, through L121, with
the Dehaene angle searched for the first time; on 2026-12-28, for the groups active now ("Closest recent work"
below); and on 2026-12-31, for a rule and its exceptions (S17) and for the senses an act needs (S18). What a reference is worth is marked: **read** (in full), **text** (its text questioned through a reading tool
on 2026-12-28, some of it cut at the end: more than an abstract, less than a reading), **abstract** (its abstract, its
publisher's page or its lab's listing, found by search), **memory** (cited from memory, not found again). Only Crawford
et al. 2015 has been read in full. Before a claim below is made to a
supervisor, the papers it stands against are to be read: the list at the end says which.

Aim: a proposal for a PhD with Chris Eliasmith's group if possible, otherwise with Stanislas Dehaene's. The two read
the same work differently. Eliasmith's group asks what a spiking architecture can do that the SPA does not; Dehaene's
asks what it says about the global workspace, conscious access and self-monitoring (his C1 and C2), the chaining of
mental operations, and his group's "languages of thought", with contact to human data.

`docs/synthesis.md`, "Against the literature", gives the short form for L68 to L109.

## What exists

### Eliasmith's group (Waterloo)

- **Semantic Pointer Architecture and Spaun** (Eliasmith et al. 2012, Science; memory). Binding by circular
  convolution in spiking neurons, clean-up memories, action selection by a basal ganglia model; eight tasks.
- **Spaun 2.0** (Choo 2018, PhD thesis; abstract): about 6.6 million neurons, 12 tasks, a visual system on 256 by
  256 colour images, an adaptive arm, and *the ability to follow general instructions*. This is the nearest thing in
  that group to control by the network itself, and the claim below on control has to be stated against it, not only
  against Crawford 2015. Not read: how instructions are given and held is to be read before the claim is made.
- **Crawford, Gingerich and Eliasmith 2015, Cognitive Science** (read). WordNet, 117,659 items, in about 2.5 million
  spiking neurons; five relation types; a single link read at 99 %, hierarchies up to 13 levels at 98 %. Each item has
  a random identity vector apart from its content, so items that look alike stay distinct. By its own words: no online
  learning (the weights are derived offline), no control (the experimenter sequences each step); both are its stated
  future work. No inheritance with exceptions.
- **Rasmussen and Eliasmith 2011, Topics in Cognitive Science** (abstract): rules for Raven's Progressive Matrices
  *generated* from examples in a spiking model, with human effects reproduced (accuracy improving over trials,
  variability between runs). Our induction of a rule from one or two successes (L83, L85 to L89) is not the first in
  spikes; what differs is that ours is written as a link in the store every fact uses and is then used by the same loop
  of questions.
- **Chateau-Laurent, Eliasmith and Thill 2020, CogSci, "A spiking neural architecture for conscious chaining of mental
  operations"** (abstract). A global workspace and specialist processors in the SPA, spiking, chaining operations (add
  2 to a digit, then compare with 5: Sackur and Dehaene's task), response times and accuracy compared with human data.
  **This is the work nearest to ours and at the meeting of both groups.** It was not known on 2026-12-06. Our L70
  (relations of a question followed in order through the workspace) and L110 (the workspace's ignition and competition
  in the network that reasons) are not the first spiking workspace that chains operations; they must be stated
  against it. Owed: read it in full.
- **Recent work of the lab** (abstracts of 2025 and 2026 listings): spatial semantic pointers for exploration by
  Bayesian optimisation (Furlong et al. 2026, Nature Communications), a model of short and intermediate-term memory
  with semantic pointers in spikes (CogSci 2026), spiking reinforcement learning with successor features (Dumont,
  thesis 2025), a spiking SLAM (Habashy and Eliasmith, preprint 2026). None takes up WordNet-scale knowledge with
  online learning; the active-exploration paper is the nearest to L112 (curiosity) and L90 to L92 (a world found by
  walking), by a different route (a vector space and an acquisition function, not a spiking loop of questions).

### Dehaene's group (and the global workspace)

- **The neuronal global workspace in simulation**: Dehaene, Kerszberg and Changeux 1998 (memory; the essay's ground);
  Dehaene and Changeux 2005, PLoS Biology (abstract): a thalamocortical spiking network where access is an ignition
  whose threshold depends on the spontaneous activity before the stimulus, and an ignited workspace blocks other
  inputs (inattentional blindness). Mashour, Roelfsema, Changeux and Dehaene 2020, Neuron (abstract): the review.
- **The workspace as a router and a "human Turing machine"**: Zylberberg, Fernández Slezak, Roelfsema, Dehaene and Sigman 2010, PLoS
  Computational Biology (abstract): a spiking network that routes information between processors, with a serial
  bottleneck at the router. Zylberberg, Dehaene, Roelfsema and Sigman 2011, Trends in Cognitive Sciences (abstract):
  serial programs from productions selected by competing accumulators, each step parallel. Our loop of questions
  (L70, L119) is a program of this kind; theirs is the framework, ours a circuit that runs one on stored knowledge.
- **Chaining needs conscious access**: Sackur and Dehaene 2009, Cognition (abstract): an operation on a digit can run
  subliminally, the chaining of two does not; chaining is slow, effortful and partly parallel. Fan et al. 2012: a
  cost of chaining beyond the dual-task cost.
- **C1 and C2**: Dehaene, Lau and Kouider 2017, Science (abstract): global availability (C1, selection for broadcast)
  and self-monitoring (C2, knowing one's own certainty or error) as two orthogonal dimensions, mostly absent from
  deep networks.
- **Metacognition in neurons**: Kiani and Shadlen 2009, Science (abstract): monkeys offered a sure but small reward
  after the stimulus take it when they would be wrong, and are right more often when they decline it; the same LIP
  neurons carry choice and confidence. Spiking models of it: Insabato, Pannunzi, Rolls and Deco 2010, J.
  Neurophysiology (abstract), a second attractor network deciding on the confidence of the first; Wei and Wang 2015,
  J. Neurophysiology (abstract), the monkey data reproduced by a spiking network.
- **Languages of thought**: Planton et al. 2021, PLoS Computational Biology (abstract): binary sequences memorised as
  nested chunks, their difficulty predicted by the shortest description in a language with repetition and nesting,
  better than six other models. Al Roumi et al. 2021, Neuron (from a lecture's slides): the same for spatial sequences
  on an octagon, with MEG. Sablé-Meyer, Ellis, Tenenbaum and Dehaene 2022, Cognitive Psychology (abstract): a language
  for geometric shapes. Dehaene, Al Roumi, Lakretz, Planton and Sablé-Meyer 2022, Trends in Cognitive Sciences
  (abstract): several languages of thought, discrete symbols and recursive composition, in circuits apart from the
  language areas; *the neural codes for symbols and syntax are still to be found* (a lecture's abstract). Dehaene,
  Sablé-Meyer and Ciccione 2025, Trends in Cognitive Sciences (abstract): one language for geometry and arithmetic.
- **A developmental model in the workspace's terms**: Volzhenin, Changeux and Dumas 2022, PNAS (abstract): three
  levels (local, global non-conscious, global conscious), Hebbian learning locally and reward globally, tested on
  trace and delay conditioning.

### Closest recent work (search of 2026-12-28, one added on 2026-12-31)

- **Rate-Coding Bundle Memory**: van Gils, Sommers, Ostarek and Hagoort 2026, arXiv 2608.29189 (text, the end not
  seen). Symbols as rates; the attributes of a thing bound in one showing, by fast Hebbian plasticity, to a memory
  neuron taken at random among the free ones; control neurons for novelty, a known thing, ambiguity and suppression;
  14 tasks of their own above 95 %, with lesions; the problem of two addressed. **The nearest to our tokens** (L53,
  L65, S03): one-shot binding to a recruited individual under a wired control. What differs: rate units, not spikes;
  "a" or "the" and an end-of-sentence sign tell the control when to open and close a memory (in ours too the protocol
  says when to write); a memory is a flat bundle of attributes, tested up to four, where ours are links between tokens
  that a loop of questions follows one after another. In the text seen, no chain over several stored relations and no
  action in a world. It predicts what fMRI or EEG should show of novelty and ambiguity, and we have no prediction as
  direct.
- **Hebbian memory in a spiking network**: Limbacher, Özdenizci and Legenstein 2022, arXiv 2205.11276, in IEEE TNNLS
  under another title (text of the preprint). LIF neurons; a key layer and a value layer of 100 neurons joined by
  synapses that a local Hebbian rule writes online, from zero at each sequence; everything around them trained offline
  by gradient (BPTT). Up to 50 pairs held above 90 %; one-shot Omniglot 92.2 %; bAbI's questions with a mean error of
  10.9 %, 16 tasks of 20 solved. **So facts written online in spiking synapses, then questioned, are not new with
  L80.** What differs: our weights are set by design or, in the S-series, learned by local rules, never by gradient;
  in theirs recall is repeated by a feedback whose delay is fixed by hand, and the network does not choose what to ask
  next nor when to stop. Its weakest tasks are those that chain (three supporting facts, about 59 % of errors; path
  finding, about 66 %), which is where our loop of questions stands. The tasks differ, so our rates cannot be set
  beside theirs.
- **Planning on a learned cognitive map**: Lin, Yang, Zhao, Pezzulo and Maass 2026, Nature Machine Intelligence (text
  of the preprint, bioRxiv 2025.05.14.654027, the end not seen; the published version not opened). Maps learned online
  by local, self-supervised rules; plans drawn step by step with noise, on a plane, a graph of 32 nodes and
  silhouettes to take apart. The units are linear and spikes optional. **The nearest to S05** (a wave over learned
  links) and to the puzzles, and it goes further than S05, whose far goals are lost (0.50). What differs: one map per
  task, no facts told once, no question on them, the goal given from outside.
- **Language acquired by assemblies**: Mitropolsky and Papadimitriou 2025, arXiv 2507.11788 (text). Binary neurons in
  areas laid out by hand, a k-winners cap, one Hebbian rule: nouns and verbs learned from about ten sentences a word,
  then word order, then sentences generated. **The nearest in spirit to the S-series** (a generic area, local rules,
  no gradient). What differs: neurons without membrane or time constant; about ten showings, not one; no question
  answered, reasoning left to future work. Its areas and moods are set by hand, as much of our agent is.
- **Situations and acts found by a spiking agent**: Grimaud, Longin and Herzig (IRIT, Toulouse), arXiv 2411.12308,
  version of October 2025 (text, the end not seen). A spiking network of 100 units for things and places and 400 for
  acts is the semantic memory of an agent on a grid. A unit comes to stand for a set of features, or for a triple (a
  situation, an act, what it brought), by a local rule, online; the units silent the longest are taken for what is
  new. The network foretells what an act will bring (96.7 % of its predictions right and whole after 65,536 steps), by
  general units where the case is new, and a more particular unit goes before a more general one. **The nearest to S08
  and S17**: situations found by units recruited from a pool, what they share, and the exception. What differs: theirs
  learns what an act leads to, without reward, one act at a time, and a separate program chooses from what it
  foretells; ours learns what to do, from a reward that comes after four acts, and the choice is in the network. The
  particular goes first there by a scaling that is given; S17 asks what a network needs in order to learn it. No
  facts told, no chain of questions, planning left to future work.
- **A workspace that chains, in deep learning**: Chateau-Laurent and VanRullen 2025, arXiv 2503.01906 (text). By the
  first author of the 2020 spiking workspace above: a router (LSTM) opens gates to a shared workspace and adds two
  digits by repeated increments. Not spiking, trained by gradient, a fixed number of steps; no stored facts. It shows
  where that line went: the routing is *learned*, which ours is only in S04 and S06 to S08.
- **Planning as an attractor over future steps**: Jensen et al. 2026, eLife, from Behrens's group (text of a reviewed
  preprint, the end not seen). A rate network, one population per future step, settles on a whole path at once. An
  alternative to our waves, with predictions for prefrontal recordings; problems of the key-and-door kind (our L76 on)
  are left to future work.
- **Binding by fast Hebbian synapses in a spiking cortex**: Fiebig, Herman and Lansner, bioRxiv 334821 (abstract). A
  joint assembly formed through prefrontal cortex binds items of long-term memory for a while: the biology nearest to
  L80's store, with no control or questions.

### Other neighbours

- **Wavefront planning in spiking networks**: Ponulak and Hopfield 2013, Frontiers in Computational Neuroscience
  (abstract): waves of spikes reshape synapses into a vector field that leads to the goal, planning done in one pass.
- **Assemblies**: assembly calculus (Papadimitriou et al. 2020, PNAS; memory); assembly projections for binding
  (Müller, Papadimitriou, Maass and Legenstein 2020, eNeuro; abstract): a structure assembly formed when a space is
  disinhibited while a content assembly is active, bound by fast Hebbian plasticity, the nearest mechanism to our
  write; planning in the blocks world in the assembly calculus (d'Amore, Mitropolsky, Crescenzi, Natale and
  Papadimitriou 2022, AAAI; abstract).
- **Cognitive maps over relations**: the Tolman-Eichenbaum Machine (Whittington et al. 2020, Cell; abstract), and a
  spiking version (bioRxiv 2025.10.16.682754; abstract): grid and place codes as spike vectors, with STDP and theta.
- **Knowledge graphs in spiking networks, trained**: SpikE and its follow-ups (Dold and Soler Garrido 2021; Dold et al.
  2022, ICONS; abstract), GRSNN (Xiao et al. 2024, synaptic delays as relations; abstract). Trained offline by
  gradients: they answer link prediction, not questions asked online.
- **Spiking logic gates, wired by hand**: Ayuso-Martinez, Casanueva-Morato, Dominguez-Morales, Jimenez-Fernandez and
  Jimenez-Moreno 2022, IJCNN (arXiv 2205.04430; read, its tables taken from a summary): OR, AND, NOT, XOR, an SR
  latch, oscillators and an edge detector as small networks of LIF neurons on SpiNNaker (PyNN, released as
  sPyBlocks), weights and delays set by design with no plasticity, the largest block of four inputs; future work
  registers, memories and a "spiking computer". This is how our circuits are built (gates and latches whose weights
  and thresholds are set so that a group fires on its inputs, `--lite` reproducing the LIF by treating groups as
  gates), so the method is not ours and is the opposite of the NEF's, where weights are computed by least squares
  from the function wanted. What is ours over it: the blocks composed into a system that reasons on knowledge it
  writes while it runs, in synapses (L80), not logic alone. A supervisor may read our circuits as digital logic in
  spikes; the answer is in what they predict (times, errors, capacity), not in the gates.
- **Vector-symbolic architectures on neuromorphic chips**: resonator networks for scene understanding on Loihi
  (Renner et al. 2024, Nature Machine Intelligence; abstract).
- **Writing gated by prediction error**: blocking (Kamin 1969; memory) and the Rescorla-Wagner rule (1972; memory);
  third-factor rules where surprise or a neuromodulator gates a Hebbian change (reviewed in arXiv 2504.05341, 2025;
  abstract), including spiking models where surprise is a mismatch of excitation and inhibition.
- **A rule and its exceptions** (S17): people learn by the features first and by whole objects where the features
  foretell badly (Farashahi et al. 2017, Nature Communications; abstract); among three features, by the one that tells
  the most, then by the pair of the others, and so do recurrent networks trained on it, which fall back on whole
  objects once their connections from inhibitory to excitatory units are cut (Farashahi and Soltani 2021, Nature
  Communications; text, the end not seen). In conditioning the exception is negative patterning (each of two cues
  rewarded, not the two together): the Rescorla-Wagner model learns it with a cue for the pair that must become as
  inhibitory as its parts are exciting, so after them and slowly (Delamater, Garr, Lawrence and Whitlow 2016,
  Behavioural Processes; text). Models of the striatum give the refusal of an act weights of its own, which grow when
  it disappoints (Collins and Frank 2014, Psychological Review; text). A rule beside its exceptions in memory:
  Nosofsky, Palmeri and McKinley 1994; O'Reilly and Rudy 2001 (abstracts). What S17 has to add is small and precise:
  in a spiking network that finds its situations and whose learned synapses only excite, which act each missing sense
  will teach by mistake (four confusions foretold, four seen), and what the exception needs in order to be said.
- **What an act needs, and what to hear** (S18): that an act which works again although something has changed does not
  need it is Mill's method of agreement, the rule by which programs learn an action's preconditions (Stern and Juba
  2017, arXiv 1705.08961; text) or refine them by experiments (Carbonell and Gil 1990; text), and Grimaud et al. 2025
  have it in spikes by pruning. A useless state variable is dropped in reinforcement learning when the best policy does
  not depend on it (Jong and Stone 2005; abstract); people learn which dimension to attend to from reward (Niv et al.
  2015; text). The trap it falls in when reward comes early is known as a learning trap (Rich and Gureckis 2018,
  Denrell and March 2001; abstracts), to which children are less prone than adults (Liquin and Gopnik 2022; text).
  People who are told to hold an act back now and then, to see what comes without it, lose the illusion that it is the
  cause (Matute et al. 2015, [PMC4488611](https://pmc.ncbi.nlm.nih.gov/articles/PMC4488611); text).
  That the time to find them grows only as the logarithm of how many change nothing is what good algorithms reach
  (Littlestone 1988, abstract; Efroni et al. 2022, arXiv 2206.04282, text).
  What S18 has to add: the rule and the learning from reward in one spiking circuit, so that what the acts need decides
  what the whole network hears; and from the two together, how often a superstition stays, which act keeps it, and what
  ends it (needs without reward first; an act tried where one thing only has changed). On eight tuning lives the first
  part holds: two useless senses are found out in 2 to 7 needs, and two lives keep the superstition. On eight more, one
  taught on purpose by a coincidence is undone within two needs by a network that tries its acts out.
- **A choice that repeats the last one** (S07's habit, its cause in S18): in perceptual choices people tend to choose
  again what they chose last, more so when the evidence is weak and less so after a longer pause, and a network of
  competing populations does the same by what the last choice leaves in its slow excitation (Bonaiuto et al. 2016,
  eLife, [PMC5243027](https://pmc.ncbi.nlm.nih.gov/articles/PMC5243027); text). Ours falls into it unasked, with the
  time constant of its own slow synapses. What S18 adds is what it does to an agent that
  has still to learn its acts (one act in two was the one before it, for one in four by chance) and that a tenth of a
  second more before each choice takes it away.
- **Curiosity by learning progress**: Gottlieb, Oudeyer, Lopes and Baranes 2013, Trends in Cognitive Sciences
  (abstract); Oudeyer and Kaplan 2007 and Schmidhuber 1991 (memory).
- **Needs that compete**: homeostatic reinforcement learning (Keramati and Gutkin 2014, eLife; abstract), where reward
  is the reduction of a need's deficit; action selection by the basal ganglia (Redgrave, Prescott and Gurney 1999;
  memory), which the SPA uses.
- **Suppositions**: mental models and counterfactuals (Johnson-Laird; Byrne 2005; memory). One search found no neural
  network that holds a supposition apart from beliefs and drops it; this is an absence of a search, not of the work.
- **Communication**: the signalling game (Lewis 1969; Skyrms 2010), robots' naming games (Steels), fast mapping
  (Carey and Bartlett 1978), joint attention (Baldwin; Tomasello); all memory.
- **Markers of consciousness in machines**: indicator properties drawn from the theories (Butlin, Long et al. 2023,
  arXiv 2308.08708; abstract), among them a limited workspace with a bottleneck, broadcast, and metacognitive
  monitoring; testing the theories on artificial systems by lesions (arXiv 2512.19155, 2025; abstract). Our lesioned
  controls are of that kind; our outputs are functional markers, not evidence of experience (essay §9.3, §9.4).
- **Jackendoff 2002** (memory): the challenges to neural models (the problem of two among them), which our `types`
  control addresses directly.

## What a program does as well

Everything, as a function: a dictionary and a breadth-first search answer L68's questions exactly and at once, and a
few lines of Python keep a doubt per key (L121) or a stack of suppositions (L116). The same holds for the literature
(the WordNet network is a lookup table; Spaun's tasks are trivial for a script). No work in this field wins on
capability. What a program does not give: predictions about a brain (times, patterns of error, limits of capacity,
effects of lesions) and constraints that explain. This is why each experiment reports measures of that kind
(CLAUDE.md).

## Where ours could add something

1. **Knowledge acquired online, in one showing**, then queried and used to act: new individuals and new facts while
   the network runs. Crawford 2015 leaves it to future work, and the lab's recent listings do not take it up. To be
   said with it: our memory was held in activity until L80 (in fast synapses since), and the scale is 11 to 18 tokens.
   **To be narrowed** (2026-12-28): facts written online in spiking synapses and questioned exist (Limbacher et al.
   2022), and so does one-shot binding to an individual (van Gils et al. 2026, in rates). What is left to claim is the
   two together with point 2: facts written once, then followed link after link by a control the network runs itself.
2. **Control by the network itself**: which relation to follow next, when to climb, when a question is done. Done:
   L69 to L73 (climbs, a question of up to three relations held in slots, its order from the telling, the answer
   stored and retrieved), L75 (0.95 of 440 questions), the puzzles and the rules found by trying (L76 to L97), the
   world's time (L98 to L100). Since L110 the network also decides what to ask and what to suppose: it proposes, tests
   and drops its own suppositions (L117, L119: 35 of 36, 2.1 to 2.3 s a supposition), and needs compete for the
   workspace and start their own questions with nobody asking (L120: two needs served in turn on 136 of 144). **To be
   narrowed**: Spaun 2.0 follows general instructions, and Chateau-Laurent et al. 2020 chain operations through a
   spiking workspace; the control claim is no longer against nothing, it is against these. What is ours: control
   over *stored relational knowledge written online* (which relation, which supposition, when to stop), not control
   as such. What is still paced from outside: the planning wave, the ticks of an attempt, the world's part.
3. **The whole loop in one network**: explore, map, place knowledge, query, plan, act; since L84 from pixels to a rule
   induced and used. Integration alone is a weak argument.
4. **A link store in fast synapses** (L80): a three-factor rule, the same answers as the latches with 2.4 times fewer
   neurons; the kind of local rule neuromorphic chips run (Loihi 2). Since L111 the third factor is what was not
   predicted (below).
5. **Knowledge passed between two networks** (L101 to L109, L115): the games are classical; what is ours is that a
   convention is written by the same spiking write as a fact, and a word heard enters the same loop of questions as a
   thing seen.
6. **The essay's claims asked of the network that reasons** (L110 to L121). This is the part that speaks to Dehaene's
   group, item by item:
   - *C1, access by ignition* (L110): an object shown weakly gets in whole or not at all (answered 0.06 at 16 mV, 0.94
     at 18 mV), later the nearer the threshold (52 ms at 40 mV, 414 ms at 17 mV); with the hold cut nothing is
     answered, with the competition cut wrong answers rise to 0.50. Dehaene and Changeux 2005 showed ignition in a
     spiking workspace; what is ours is that the content that ignites is then *used* by a loop of questions on
     stored knowledge. A prediction to state against Sackur and Dehaene 2009: in our circuit nothing below the
     threshold is processed even one step, where people perform one operation subliminally. Either a difference to
     say or a part to add (a specialist that acts without the workspace); L110's runs can tell which.
   - *C2, self-monitoring* (L113 to L115, L121): confidence read from the workspace's own competition (two tokens
     chosen at once), a question declined when doubted and what is answered right more often than what is forced at
     the same strengths (+0.22 at 20 to 22 mV), with the monitor cut no gain. This is Kiani and Shadlen's design in a
     circuit; Insabato et al. 2010 and Wei and Wang 2015 already have confidence in spiking attractors. What is ours:
     the doubt becomes a link to a token of doubt in the same store as facts (L114), so it is kept (75 s later), asked
     by the loop of questions, and *said* to another agent (L115); and a graded doubt per supposition orders what is
     tried next (L121: 127 of 132). C1 and C2 coexist in one network and can be lesioned apart (the monitor cut leaves
     the answers unchanged), which is Dehaene, Lau and Kouider's orthogonality in a circuit.
   - *Chaining and mental programs* (L70, L118, L119): a chain of relations followed through the workspace, about
     800 ms a relation; kept under a sign's token and called on other things (L118: 120 of 120), which names a
     procedure and applies it to a new argument. For the languages of thought this is the nearest point: a sequence of
     operations stored as one symbol. Still far from them: no repetition, no nesting, no recursion, no measure of
     compression. A prediction to state: a chain called takes as long as told (1650 against 1667 ms), so naming a
     chunk spares telling it, not running it; in Planton et al. the compressed sequence is easier to *hold*, which our
     slots do not yet test.
   - *Writing by surprise and curiosity* (L111, L112): a link written only when not predicted gives Kamin's blocking
     (the card in hand at a predicted opening never fetched, 0 of 12, against 12 of 12 in both controls), and
     curiosity for the place where the error falls (Gottlieb et al. 2013, Oudeyer) avoids the noise (0.23 of visits
     against 0.76 drawn by error). Both are classical in their principle; what is ours is that the prediction is a
     question of the loop and the write the same as a fact's.
   - *Suppositions* (L116, L117, L119): a link supposed on layers of its own, its consequences drawn, dropped, tested
     against what is seen, proposed by the network; with one store the supposition stays (believed facts 0.70). No
     neural model of this was found in one search; that absence must be checked before it is claimed.
   - *Needs that compete* (L120): drives that take the workspace and start a question; with the competition cut both
     goals enter together. Homeostatic reinforcement learning (Keramati and Gutkin 2014) is the normative account; the
     selection itself is the basal ganglia's in the SPA. What is ours: the need starts a question on stored knowledge.

Open: what the essay's theory predicts that the SPA does not. A supervisor will look for that sentence. A candidate
since L110: in our network access to the workspace (C1) and the monitor of its competition (C2) come apart under
lesion, and the monitor's signal is the competition itself; the SPA has no workspace in this sense and no such signal.
Chateau-Laurent et al. 2020 gives the SPA a workspace, so this is to be checked against it.

The time and load measures against human data (hierarchies, automatization, the fan effect), a first reading:
`docs/design/predictions_human_data.md`.

## Biological means not used yet

Approved by Mathias on 2026-12-17 as future work, in this order, after the integrated agent. Each answers a criticism a
supervisor could make.

1. **Distributed codes** (first candidate). Today a token's identity is already a sparse code (five units of 64,
   decoded by a count since L72), but a relation, a gate, a slot is a small dedicated group: the circuits read as
   logic in spikes (Ayuso-Martinez et al. 2022, above). A code spread over many heterogeneous neurons would give
   tolerance to noise and to the loss of neurons, graded similarity between things (the typicality L74's climbs lack,
   `docs/design/predictions_human_data.md`), and a capacity that degrades gracefully where ours is all or none (a
   fourth link silences a token; eighteen tokens fill the identity code). References: the NEF and SPA (Eliasmith and
   Anderson 2003; memory), where weights are computed by least squares from the function wanted; sparse distributed
   memory (Kanerva 1988; memory); phasor associative memories with spikes timed on a rhythm (Frady and Sommer 2019,
   PNAS; abstract), the code behind the resonator networks on Loihi. The question it would let us state: does the
   online one-shot write (L80) survive on a distributed code, and what does it cost in neurons against the SPA's.
   **First answer** (S03, 2026-12-24): it survives on assemblies recruited from a pool, 18 things and 18 facts for four
   areas of 800 cells, with a gradual loss past that. The cost against the SPA's is not worked out.
2. **Phase-amplitude coupling (theta-gamma)** for working memory: items held each in one gamma cycle of a theta cycle
   (Lisman and Idiart 1995, Science; memory), a capacity of about seven by the ratio of the periods (a figure from a
   lecture's slides, to check); reviewed by Lisman and Jensen 2013, Neuron (abstract); items seen in sequence at
   different theta phases in human recordings (Bahramisharif et al. 2018, PLoS Biology; abstract). For us: the slots
   of a question (three relations, L70) and the links a store reads (three, L72) are limits of wiring; on a theta-gamma
   code they would become limits of time, a capacity predicted from two frequencies and a time per item that a person
   can be measured on. Its order of a question's relations would come from phase, where L71 takes it from the telling.
3. **Astrocytes** as a slow state, seconds to minutes: a doubt kept (L114, L121), the urgency of a need (L120), what a
   place last taught (L112). Models: working memory held by astrocyte-induced enhancement of synapses in a spiking
   network (Gordleeva et al. 2021, Frontiers in Cellular Neuroscience; abstract); astrocytes as many-neuron synapses
   giving a dense associative memory (Kozachkov, Slotine and Krotov, arXiv 2311.08135, at NeurIPS 2024; a later
   journal version not confirmed). The evidence for astrocytes in cognition is more debated and the models less
   settled than the two above. The established neuronal alternative is activity-silent memory held by short-term
   facilitation (Mongillo, Barak and Tsodyks 2008, Science; abstract), which is close to what our fast synapses do;
   it should be the control an astrocyte variant is stated against.

## To read before any claim is made

In this order, each with the claim it bears on:

1. Chateau-Laurent, Eliasmith and Thill 2020 (and the master's thesis): the workspace and chaining claims, L70, L110.
2. Choo 2018, the chapter on instructions: the control claim.
3. Sackur and Dehaene 2009: the subliminal step, L110's prediction.
4. Dehaene, Lau and Kouider 2017, and Kiani and Shadlen 2009: C2, L113 to L115.
5. Planton et al. 2021 and Dehaene et al. 2022: what a language of thought needs that L118 lacks.
6. Rasmussen and Eliasmith 2011: the induction claim, L83.
7. Insabato et al. 2010, Wei and Wang 2015: confidence in spiking attractors.
8. A search for neural models of supposition and hypothetical reasoning, done properly.
9. van Gils et al. 2026 and Limbacher et al. 2022: the one-shot claim, L80, S03. Before any contact, these two go
   first with Chateau-Laurent et al. 2020.
10. Lin et al. 2026, and Mitropolsky and Papadimitriou 2025: what the S-series adds, S03 and S05.
11. Grimaud et al. 2025 and Farashahi and Soltani 2021: situations found and shared, S08 and S17; the first also for
    the rule of S18.
