# Roadmap

Claims C1 to C16 and section numbers are those of the essay (`essay_v0.0.3.md`, §1.2).

The ultimate aim: symbolic structures that allow compositional reasoning (operations, inference) in
biologically plausible networks. The essay's compute slot (§3: comparison, combination, substitution)
is where it would happen. The rate model does none of it: a bound coalition such as `A+B` is a conjunction
with no roles, so "A acts on B" and "B acts on A" are the same state, and the deliberation that
composes steps into a plan is written by hand. The spiking core does a part of it, since its facts have
roles (L27 on) and its objects are tokens (L53 on).

This file gives where things stand, what was done last and what comes next. The orders followed until
2026-12-15, every item in them done or moved here, are kept in `docs/archive/roadmap_history.md`: the item
numbers older docs cite (the rate model's steps 1 to 8, the spiking core's items 0 to 9, "roadmap item 7") are
theirs.

## Where things stand (2026-12-15)

- **The rate model (e01 to e26) is closed.** Its steps 1 to 7 are done; step 8, role binding, moved to the spiking
  core once the rate model could recite facts with roles but not use them to act (experiments 22 and 23). Its known
  problems stay in `docs/limits.md`.
- **The spiking core (L01 to L109) is where the work is**, written as text since L64 (`proto.lif.lang`,
  `docs/netlang.md`) and run on the GPU simulator (`docs/tools.md`). In order: motifs and a planner (L19 to L26);
  facts with roles and a search over them (L27 to L52); tokens with bound links (L53 to L65); a map explored, written
  and planned on (L66, L67); knowledge placed on it, inherited, told as rules and reasoned over (L68 to L75); puzzles
  solved by acting, facts found by trying (L76 to L79); links held in synapses (L80); kinds deduced and seen, a rule
  induced (L81 to L84); rules with and, or and not (L85 to L89); the world found by walking (L90 to L92); rules
  chained, applied to things never seen, holding a variable (L93 to L97); time (L98 to L100); and two agents that
  communicate: a rule told and said, knowledge split, signs agreed, heard and taught, then put in an order, with
  their turns and their noise the circuits' own and an ear of spiking neurons (L101 to L109).
- **Checks.** From L66 on the results are the GPU simulator's; on Brian2 only the eye of L82, one seed of L84 and L104
  to L106 have been run since. The checks owed are listed in `docs/tech_debt.md` ("Checks owed").
- `docs/synthesis.md` gives the account, the status table (`docs/experiments/README.md`) the numbers, `docs/limits.md` what they do not show.

## Last done

After the five steps (asked for on 2026-12-15):

1. [x] **Signs in an order (L107).** Two signs one after the other for a scene of two objects, the order saying which
   acts and which is acted on; the order itself agreed by a shared success. It opens: a word for the relation, a
   sentence of another length, words and order agreed together, the place in the sentence counted by the listener.
2. [x] **The turns and the noise from the circuits**, not the protocol (L108): L104's game with the neurons' own noise
   picking a sign or a guess, and each agent making its sign, pointing and letting the round go by itself. It opens:
   the same for a sentence (L107), whose words' times are still the protocol's, and roles that turn.
3. [x] **An ear of neurons** in place of L105's computed filters (L109): resonators and fibres that spike, simulated
   beside the network; the agreement holds at 0 dB of noise, 10 dB lower than with the filters. It opens: the cochlea
   inside the network's simulator (a resonating neuron, a waveform as input), and the fibres' phase used.
4. [x] **The agent that waits at rest**, for the cost of a run with two agents: `rest` and `rouse` in a protocol, L102
   and L103 about 1.7 and 1.6 times faster with the same measures (`docs/tools.md`).

Back to the essay (asked for on 2026-12-15, family `15_essay`):

- [x] **The workspace in the network that reasons (L110).** L80's network asked C1 and C2: access whole or not at
  all with a threshold and a time that grows toward it, one of two objects, a question that waits for a write; each
  with its lesion. It opens: an eye that takes one object at a time against the third token chosen for two objects
  held together (essay §9.7), a lesion of the broadcast, the same measures under a puzzle.
- [x] **Confidence read from the workspace's competition (L113).** A monitor of the
  choice itself (two tokens chosen at once, for long enough) held as doubt; a question that may be declined is
  declined in doubt, and what is answered is right more often than what is forced at the same strengths (+0.22 ±
  0.04 where the second object is 3 to 5 mV under the first, nothing within 2 mV); a lesion of the monitor removes
  the declining only. It opens: a wager sized by the confidence (the graded rate is there, read by the protocol
  only), a look that brings something new (one object at a time, essay §9.7) where looking again at the same scene
  brings little, a walk or a puzzle that turns back on a doubt, and the same monitor on L111's prediction (a doubt
  about a rule before it is refuted).
- [x] **A chain of relations kept under a token (L118).** The question followed is bound to a sign's token and
  called by showing the sign, on any thing (120 of 120), extended by a word and kept again as one chain; by token or
  the chains are one. It opens: the network deciding what to keep (a chain that surprised, L111) and reaching for a
  sign itself, a chain with a thing or a condition in it, questions about chains (a doubt on a chain, L114; which
  sign holds this), a chain said to another agent (L115), a chain tried under a supposition (L116).
- [x] **A doubt on each supposition (L121).** Each candidate holds a level of doubt from one question to the next
  (down a step when it stands, up when refuted) and the least doubted is supposed first: 127 episodes of 132 as the
  levels say (59 with no doubt kept, 105 with a refutation not counted); perseveration after a change is one
  episode a level. It opens: the doubt on the supposition rather than on the token (L114's linked token), a sure
  supposition written as a belief, more candidates, L118's chains kept by the same count.
- [x] **A supposition proposed by the network (L119).** Told a question once with the outcome in view, the network
  lists the individuals of the kind the question ends on (a kind's token fires its things), supposes them in turn,
  drops and marks those refuted and stops on the one that stands or on none left (35 episodes of 36, as L117 with
  the suppositions proposed; 12 of 36 with no list or with the tried forgotten). It opens: candidates weighed (a
  doubt noted, L114; what was right before), a supposition that stands written as a belief, the question itself
  the network's (a need, L120; a prediction that failed, L111), the same for L118 (a chain kept when it served,
  called when its sign is seen, without `keep` and `recall`).
- [x] **Suppositions (L116, L117).** A link written apart while supposing, read with what is believed, dropped
  with what was concluded from it and nothing else (believed facts 84 of 84 afterwards; 0.70 and 0 of 84 with one
  store); and dropped by the network itself when its consequence is not what is seen, so that keys supposed in turn
  are eliminated and a link no fact says is found (35 episodes of 36, against 15 with the test cut). It opens: the
  network proposing what to suppose (the individuals of a kind, the things in sight), a supposition that stands
  written as a belief, a supposition against a believed link (counterfactuals), a plan tried in supposition before
  it is walked, and a doubt (L114) as what starts a supposition.
- [x] **Needs that compete for the workspace (L120).** Three needs with a level each; the one in control puts
  its own question (what would meet it, where it is kept, what opens that) and lets go when met: two needs both
  served in turn on 136 trials of 144 (7 with the competition cut, 7 with no release), three in the order of their
  levels on 20 of 24, a late need waiting or taking over by its level. It opens: what meets a need learnt from the
  level falling after an act (L111's writing by surprise) instead of wired; curiosity (L112) as one of the needs,
  giving way when another presses (§4); the other goals judging the answer before the act (the vote, the motor
  gate); the act carried out as a walk to the key and the store (lib/kinds/kind_rules); a question asked again when it
  ends wrong; the losses of seeds 100 and 109 traced.
- [x] **Doubt as a token, kept and said (L114, L115).** The doubt is linked to a token that stands for it, on the
  tokens chosen: consulted tens of seconds later with the latch silent (declined 0.65 ± 0.11 against 0.13 ± 0.06,
  +0.10 ± 0.05 right among the wagers taken), reached by questions of two relations (0.97 against 0.00), and said
  to another agent, which declines what it was told and nothing else (1.00 against 0.00). It opens: the note on the
  thing asked about rather than on the tokens chosen (half of the doubts are lost or misplaced there), a doubt on a
  link (a rule) and its use in a walk, a doubt taken back (L111's wipe), a listener that weighs what it is told
  against what it sees.
- [x] **The residual as the gate of writing (L111).** A question that ends with nothing lacking is a prediction: an
  opening it predicted writes nothing (blocking, 12 seeds of 12 against the card fetched on 12 of 12 in both
  controls), and a door it said would open and that stays shut wipes the rule, told or found (12 of 12; two walks
  lost, once; every episode lost without the wipe). This is "a rule told that experience contradicts". It opens: a
  rule weakened by degrees where the world is right most of the time (the store is all or none), a rule that is
  short told from one that is wrong (L86's completion against the wipe), the chain of two rules with the wipe.
- [x] **Curiosity that follows the fall of the error (L112).** Three screens (known at once, a cycle to learn,
  noise): the voice that follows the fall gives the noise 0.23 of the visits where the one that follows the error
  gives it 0.76 and stays, and the cycle 0.44 against a third in turn; the cycle is covered on 10 seeds of 12 against
  7 in turn and 3 by error. It opens: a thing learned by degrees, where the error falls over many visits and the gain
  over taking turns can be large; places walked to rather than named; curiosity as a goal among L110's.

## Next

- **A separate tree of experiments: the same capacities, emerging** (Mathias, 2026-12-23). The circuits written as
  text give the same rows as their gates, so their function is in the wiring written by hand.
  `docs/design/emergent_circuits.md` gives the diagnosis, a proposed architecture (one generic column, local rules
  with a third factor, a gating loop that learns the control) and five first experiments, the wired circuits kept as
  controls. It starts with the first: one column whose regimes are the language's operators, its balance set by
  inhibitory plasticity. A prior found by gradient is a last resort. **Experiment 1 is done** (S01,
  `docs/experiments/emergent/s01_one_column.md`, 2026-12-24): the four operators come from one set of weights on 12
  seeds of 12, and stand ±20 % of each weight nearly always, but not ±20 % of the drive that picks the AND or the
  timer. **S02**
  (`docs/experiments/emergent/s02_tone_learned.md`, same day) has the column learn that drive, context by context: 12 of
  12, and the signal stands ±20 %. **Experiment 2 is done** (S03, `docs/experiments/emergent/s03_recruited_tokens.md`,
  same day): tokens and facts that recruit their own cells answer L68's relational questions at 0.92 against 0.98 wired,
  up to 18 things and 18 facts. Open: the timer's sensitivity to its inputs, a column that finds which situation it is
  in, a store that stays silent when nothing is known, a recruitment that uses cells as evenly as a deal
  without replacement (0.97 at 48 things, against 0.64). **Experiment 3 is done** (S04,
  `docs/experiments/emergent/s04_learned_order.md`, same day): in L69's circuit, the choice between asking the relation
  and climbing to the type is learned from a late reward by 12 lives of 12, within 16 questions. Making each choice pay for its
  wait removes the useless step in 7 lives of 12, punishing a futile choice at once in 13 of 16 (tuning seeds, not reported). Open: a rule that separates two choices paid together, in every life (this
  also decides giving up where nothing is known), situations found rather than given. **Experiment 4 is done** (S05, `docs/experiments/emergent/s05_learned_plan.md`,
  2026-12-25): a wave over learned links plans near goals as well as L67's wired one (0.96, 0.88) and far ones less (0.50, 0.88). Slowing the wave or pacing it did not lengthen its reach. Open: what ends its order after three steps. `docs/synthesis_emergent.md` puts these experiments together. **The decoder** (2026-12-28, `docs/design/decoder.md`) reads S03's tokens and facts without names, and L62's; next, the agent's recruited memory (S09). **S06** (same day, `docs/experiments/emergent/s06_learned_sequence.md`, the line of experiment 3): twelve choices in a row learned from one late reward by 12 lives of 12, through a learned worth of each situation, by none with the reward withheld; by none with S04's rule and values, though the reward alone does it too with marks set for that length. In L69's circuit the rule's first version removes the useless step in 10 lives of 16 only. Open: a rule that holds in L69's circuit in every life; situations found rather than given (S03's recruited assemblies under S06's rule). **S07** (2026-12-26, `docs/experiments/emergent/s07_learned_errand.md`, chosen by Mathias): the same rule learns the order of the wired agent's four acts in its own circuit, 12 lives of 12, against 6 with the reward alone and 0 with the reward withheld; over 48 needs 2 lives of 12 lose it again. Open: what makes a want that is not chosen climb, an order that changes, longer errands. **S08** (chosen by Mathias, 2026-12-26: `docs/experiments/emergent/s08_found_situations.md`): the situations found rather than given. On the bench units recruited on the body's three senses learn the order (50 lives of 52, tuning seeds); in the agent, with those three senses, 12 report lives of 12 learn it, 0 of 12 with no reward and 0 of 12 with units drawn by lot; over 48 needs 8 lives of 8 end with it, with slips in 2. **Closed as reported on 2026-12-28.** Not run, with command, prediction and cost in their docs: S08's lives of 192 needs with two useless senses, S07's strong side over 48 needs. Open, Mathias's to choose: the synthesis of S06 to S08; a repair of the handover between situations (a sturdier signal); learning to leave a sense out. **Open, not started: learning to leave a sense out.** With senses that do not matter each combination is learned apart, some 2.3 needs a pattern, and with two of them 2 lives of 4 learn. An idea, not a plan: a unit answers to a pattern that matches all its lines but one, and leaves that line out if what follows is what it foretold; else a new unit is recruited.

**One agent (asked for on 2026-12-17, family `17_agent`).** Step 1, L123, is done and reported: needs, the chain
as their question, relations not named, suppositions where a link lacks, graded doubt, the world's answer as the
test, what stood kept as a belief, in one network with nobody asking (71 episodes of 72). Step 2, L124, is done and reported: no fact is
shown unless the network looks (curiosity as a fourth need; a need that cannot be met yields, and the look goes
where its question stopped): the world found on 12 seeds of 12. Step 3, L125, is done and reported: what a thing is, is seen
(L82's eye, lib/kinds/kinds's kinds): every image sorted, the episodes as well as with the kinds told. Step 4, L126, is done and reported: a belief that fails is let go (the
world changes), the thing looked at again, the need met all the same. Step 5a, L127, is done and reported: four effectors nobody
names, the one the world answers to found by trying (2.75 ± 0.28 fired, then 1), kept, and let go when another
becomes the one that acts; 96 questions of 96 with the agent acting by itself. Step 5b's first half, L128, is done and reported: things have places, the
agent goes to the key, takes it, comes back and uses it (94 questions of 96), each effector kept for the effect it
brought. Step 5b's second half, first brick, L129, is done and reported: on a map it was led along, the agent plans by itself (the wave paced by its own
stages), walks a step at a time and finds the effectors that move it (first need on 7 report seeds of 12, later episodes 0.70 ± 0.12, none without the
pointers; a plan takes 5.5 s a move away). Mathias chose on 2026-12-18 the full map by the network: L130 is done and reported, the map explored and written by the agent itself
(the five squares found on 39 report seeds of 40; needs met about half the time, losses mostly untraced). Then, asked for by Mathias on 2026-12-17: 5c (approved by Mathias on 2026-12-17) a pushing puzzle of the sokoban kind in small
levels (one box, two or three pushes): a push cannot be undone, so the agent has to suppose a push and follow
its chain before acting (taken up as gate experiments G01 to G12, `experiments/gate/`); 6 communication (a second agent says what it found and its doubt): L131 is done and reported (2026-12-19: A says which key opened the store, B writes it and meets the same need with nothing supposed, 63 s against 175 s; the doubt is not carried yet). Then the doubt read from the workspace's competition on what is seen, and kinds found without being taught.

**Relations not named (asked for on 2026-12-16, family `16_relations`).** Step 1, L122, is done and reported
(2026-12-17: 132 questions of 132 with no relation named, as with them named).
Proposed after it, in this order, each a relation understood by what it lets infer:

1. *The converse found by going back*: a move, then another that brings the agent back onto the token it
   left, writes a synapse from one way to the other; from then on a link shown under the first is also written back
   under the second, with no table `INV`. Measured on moves never taken backward.
2. *What `is a` is for, found by success*: a question that fails on a thing is tried again from what the thing is
   linked to, under each way in turn; the way under which the answer proves right (the world confirms) is kept as the
   one to climb by, in place of key 7 wired as `is a`.
3. *The displacement computed, not given*: where each thing is seen (a position), the agent's own moves grouping the
   pairs of positions that one move joins; two things seen side by side are then related with no move made.
4. *The same on `lib/kinds/kinds`*: the evidence for `is a` is the network's own judgement of resemblance (L81), with no
   input for it.

Also proposed, not decided: a chain three rules deep. Open since L89,
with no place in the order: a failure that can mean several things, so that the network has to choose between a
condition, an alternative and a prohibition, and a kind taken out of a rule (`docs/limits.md`, item 27).

Put off: the Brian2 checks of L84 to L92, until there is more to show (decided 2026-12-13); the walls seen kept by the
token, against the one loss traced in L90 to L92; a library for what L85 to L92 copy from each other
(`docs/tech_debt.md`).

A later candidate, with no place yet: binding by permutation (one store, the relation as a key) against a port per
relation, compared on their signatures in time (a fan effect by relation, `docs/design/predictions_human_data.md`).

Postponed to the thesis itself: facts as tokens, one-to-many relations, the wave paced by the network (L74 to L77
of the archived order keep their numbers until then; in the folders the split store took L74's place and the integrated
demonstration takes L75's).

Apart, with no place in the order: what is left of the GPU simulator, only when running times call for it and
grouped with a check against Brian2 already due (each change calls for one); the two cheap tests of the rate model
(§9.2, §6.3), done (e24 to e26); deliberation inside the network, at its lower priority (below); and Later.

## Open from earlier orders

Left open in the archived orders and still open (their history is in the archive):

- **Deliberation inside the network (C8, §9.1)** for the first spiking agent (L11 to L18), in place of `LIFAgent.decide`: initiation
  (L16), needs weighting the goals (L17) and competing (L18) are done; accepting, rejecting, blaming, retrying, acting
  and switching modes are not. A lower priority than the spiking core's own control, which the token circuits took up.
- **Distributed codes at scale.** Objects and identities are patterns since L61, but the identity code is full at
  eighteen tokens (L83); hundreds would need another code.
- **Control learned rather than wired.** Control by selection is built (L51 on) and the network sequences its own
  questions (L70 on), but the circuits that do it are wired; reward-modulated STDP is under Later.
- **The GPU simulator's remaining speed-ups** (a lighter neuron state, the next batch built while one runs), when
  running times call for them, grouped with a Brian2 check.
- Two debts of the first spiking agent: unbounded membrane potentials, whose bounding needs a new tuning (L15), and
  staggered binding, which fails (L07).

## Later

After step 7:

- [ ] A curiosity goal that follows the fall of the prediction error, with a source of noise as
      control (C13, §4). Needs a trace of each unit's error over time.
- [ ] Motor modules behind a gate opened by the verdict, in place of the agent walking a plan
      (C15, §4).

After step 8, or with no date:

- [ ] Compute slots and the meta-order (§3).
- [ ] Sleep mode: offline streams, and whether they consolidate (§6.2).
- [ ] A moved resource and danger over a life (experiment 10), which need directed search.
- [ ] A social module (§7.2). A second agent exists on the spiking core (L101 to L109: two networks joined by
      a channel), with no module that models the other.
- [ ] Bidirectional, then N-directional loss (§7.4; will probably need PyTorch for gradients).
- [ ] Explainability panel with outcome distributions (§8). `CognitiveSystem.history` records the raw
      data and `proto.rate.viewers.agent` replays an agent's life, for a person to read, not for the system
      itself.
- [ ] On the spiking core: a neuromodulator for the plasticity gate, and reward-modulated STDP in
      place of the vote and blame. To be reconsidered once step 4 has a result on the rate model.
