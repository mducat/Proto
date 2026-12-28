# Synthesis: where Proto stands (December 2026)

A short account of this project for a prospective supervisor: the question, what has been shown so far, what has
not, and what a thesis would take up. The details are in the essay (`essay_v0.0.3.md`), the status table
(`docs/experiments/README.md`) and one file per experiment in `docs/experiments/`. Every number below is a mean with its standard error over seeds,
on seeds never used for tuning, unless it says otherwise; where a result comes from tuning seeds only, it says so.
All outputs are functional markers; nothing here bears on experience (essay §9.3, §9.4).

`docs/synthesis_emergent.md` is the companion of this account: which of these capacities a network can learn rather than be wired for (S01 to S07).

## In short

A network of about 400 thousand LIF neurons, built from a handful of circuit motifs (gates by disinhibition,
latches, winner-take-all, vetoes) and written in a small text language that compiles to Brian2 or to a GPU
simulator, is shown facts once while it runs and then, with nothing sequenced from outside once a question is told,
answers questions of one to three relations, inherits properties up a hierarchy of types, applies a rule told once
to individuals it was never told for, and stores the conclusion so that the second ask is a retrieval: 420 of 440
questions right (0.95) on 40 held-out seeds, in one session per seed (L75). Put in a small world that answers, the
same network solves a puzzle of doors and keys from a goal and a rule it was told: 0.81 with one door (L76), 0.95
with two doors once it keeps what is left to do (L78); it finds by trying a fact it was not told and writes it
itself (L79). The links can be held in fast three-factor synapses instead of latches at no loss and 2.4 times fewer
neurons (L80).

Then nothing is told any more but two kinds, each taught from one image (L84, 290 thousand neurons): a spiking eye
reads the things of a small world from pixels, the network writes what kind each one is (L81, L82), opens two doors by
trying, writes the rule "a KEY opens a DOOR" itself after two successes (L83), and opens a third door and a key it has
never seen in the fewest attempts: the three doors are opened 1.00, 0.95 and 0.95 of the time on 40 held-out seeds,
the third in three attempts 0.85 ± 0.06 (never with the eye cut, which leaves a search of five). Two things were added
since, on twelve held-out seeds each, on the GPU simulator only and with kinds known by their traits rather than seen.
The rule the network writes can hold a condition, an alternative or a prohibition, or be completed after a
counter-example, each learned by trying (L85 to L88), and one rule holds the three at once (a BADGE, or a KEY and a
CARD, and no MAGNET: 58 doors of 60 opened, L89). And the world is no longer shown: the network finds the things, then
the places and the doors, by walking (L90, L91), and explores only when something is lacking, opening 47 doors of 48
on a map it wrote itself (L92). Rules found by trying are then chained, applied to things never seen and foreseen
before a door shuts the way (L93 to L95), one rule holds a variable (each gate opens to the key of its own colour,
L96), written only when a contrast shows it matters (L97), and a cycle in the world is foreseen by a clock the network
keeps at the world's pace (L98 to L100).

Last, two networks talk. One agent says the rules it found and the other, told nothing else, solves its first episode
in the fewest walks (L102); with knowledge split between them, one asks for the kind it lacks and the other answers
with a place (10 seeds of 12 solved, none without the channel, L103). Then no word is given: two agents agree on
signs for five objects from shared successes alone (0.84 ± 0.06 of the last rounds right against 0.15 with the channel
cut, L104), also through sound and filters like a cochlea's (0.88 clean, 0.82 at 10 dB of noise, L105), and words a
person names while pointing are learnt in one round each (0.99 ± 0.01 understood alone, L106). These are on twelve
held-out seeds; L104 to L106 are confirmed on Brian2 seed by seed, L102 and L103 are on the GPU simulator only. Since,
on the GPU only: two signs in an order carry two roles, the order itself agreed by the first shared success (0.98 ±
0.01 of sentences understood with no roles exchanged, against 0.47 ± 0.04 with the order cut, L107); the turns and the
variability of the game come from the circuits, the neurons' own noise picking a sign (0.89 ± 0.04, L108); and an ear
of spiking resonators and fibres holds the agreement at 0 dB of noise, where computed filters fell to chance (0.64 ±
0.09 against 0.26 ± 0.04, L109).

Beside its rates of success each result gives what a program doing the same task would not: times that grow linearly
with the relations of a question and the levels climbed, a computed-then-retrieved pattern item by item, an abrupt
capacity of three links a store, generalisation as a step after one or two successes rather than a slope, and lesions
that remove one ability and leave the others. Tracing the last losses gave a law of its own: with wiring drawn link by
link, faults that depend on the seed alone grow with the size of the network, and a rule of wiring, not a stronger
weight, removes them. The positioning against Eliasmith's Semantic Pointer Architecture is in its own section below:
what this adds is knowledge written online in one showing and the control of the steps by the network itself, the two
pieces Crawford, Gingerich and Eliasmith (2015) leave as future work; not scale.

## The question

Can compositional reasoning (holding facts with roles, chaining them, applying a rule, searching for a path between
two things, acting on the result) be built from biologically plausible parts, organised around a global workspace?

The essay proposes an architecture: a mesh of replicated units linked by learning, an inhibitory layer that selects
which units win, a workspace that broadcasts the selected set as one **coherent state**, a recorder that feeds
recent states back, input modules that return a match and a residual, and goal units that evaluate what the
workspace holds. It states 16 claims (C1 to C16), each with what would count against it.

The method is the same throughout: build the smallest circuit that should show a marker, remove the part the claim
names (a **lesioned control**), and measure both on fixed seeds. Settings are tuned on one set of seeds and reported
on another; since L66 a value that trades one thing against another is searched on a third set and kept only if its
gain, seed by seed, is over two standard errors (`docs/design/tuning.md`).

## The tools

1. **A rate model** (e01 to e26): the whole loop in a few hundred lines, to test the architecture's dynamics.
2. **A spiking core** in Brian2 with LIF neurons (L01 to L109), which replaces the rate model's hand-written rules
   with local mechanisms, one at a time. A CuPy simulator of the same equations runs batches of seeds on one GPU
   (RTX 4070); it is checked against Brian2 statistically, on about 8 seeds, before a result is shown and when its
   dynamics change (`docs/tools.md`). Checked so far up to L65; from L66 on the eye of L82, one seed of L84, and L104
   to L106 (see the limits).
3. **A text language for circuits** (`proto.lif.lang`, `docs/netlang.md`): populations, gates, latches, vetoes and
   plastic synapses written as lines (`reading = asking & !unread`, `layer <~ port when writing`), with libraries,
   pinned versions, protocols that wait on the network (`wait until found`), lesions by name, and debugging tools
   (watches, timelines, triage of failures, replay of a session in its world). Every experiment since L64 is
   written in it; a test checks that the circuits already written keep their fingerprint when it changes. Since
   L82 it also wires a trained matrix (`x += weights(xs, M)`), and since L84 a circuit can ask for even wiring (every
   neuron of a target the same number of synapses, `WIRING = "even"`).

## What the rate model shows (e01 to e26)

- **The workspace's dynamics hold, each with a part whose removal undoes it** (C1 to C7): ignition has a threshold,
  inhibition selects, states end and follow each other, links learned during a state bind and chain. Known
  behaviours of recurrent networks; they show the architecture is workable, not that it is right.
- **The recorder's feedback matters** (C9, e11): without it a stream with no input never returns to a recent
  concept (0.00 against 0.72 ± 0.05). **A sense and its residual** (C11, C12, C16; e12 to e17) behave as
  predicted under lesions. **Two streams need two workspaces** (e24, e26).
- **A negative result** (e25): weaker inhibition on the loops shortens states but does not loosen associations, as
  the essay predicted it would. The essay must change.
- **Where it stops**: it recites facts with roles but cannot *use* them; planning on a grid does worse than a random
  walk (0.17 ± 0.02 against 0.29 ± 0.03, e22). It lacks operations, which is why the work moved to spikes.

## What the spiking core shows

### From operations to search (L01 to L52)

The rate model's results again in spikes (L01 to L18), then **operations as small circuits** (L19 to L26: an AND, a
latch, a selector, a gated register, each tested alone with its lesions, composed into a planner guided by a wave
from the goal that reaches the goal around walls in 1.01 times the fewest steps). **Facts with roles** stored in one
presentation, recalled by either filler and chained across relations (L27 to L37), with binding units recruited by
use. **Search for a path between two objects** (L38 to L47): asked how A relates to C, the network tries programs of
two relations ordered by a wave learned while storing the facts; on 40 report seeds it finds 0.95 ± 0.01 of the
paths, 0.93 ± 0.01 with 9 objects instead of 6 and 0.95 ± 0.01 with 3 relations instead of 2, a wrong program almost
never accepted. **A path walked one step at a time** (L50) removes the wired programs, so a three-step question can
be asked for the first time. **Control by selection** (L51, L52): each command a channel, candidates driven by
detectors of the network's state, a winner-take-all whose winner releases its command and holds until its effect
is seen (the basal ganglia's scheme, as in Spaun); alone on a bench it does as well as a clock (0.99 ± 0.01) in
1.2 s against 2.0 s, and run on the walk and on storage it replaces every timed command but the cues of the facts.

### Tokens: two things that look alike (L53 to L65)

A localist code has one population per object, so it cannot hold two keys that look alike, nor a path that passes
the same object twice: Jackendoff's "problem of two". From L53 an object met in a fact gets a **token**, a module
recruited on the fly, and facts are links between tokens. Links became pointers (L60), then bound patterns: a link
stored as its target's identity permuted by the relation and read through the inverse permutation (L62, the analogue
of the SPA's binding by circular convolution, with a veto as the clean-up), two to four relations superposed in one
store (L63, L65a). The control that makes a claim is always the same: **types**, one population per kind of object.
On a tour of a grid with two places that look alike (L65, rerun on the current map library), goals past the
look-alike are reached at 0.92 ± 0.04 with tokens against 0.37 ± 0.07 with types, and 0.96 ± 0.03 against
0.96 ± 0.03 before it.

### A map, a plan, a world that answers (L66, L67)

The protocol waits on the network (a question ends when the walk ends), and the moves the network takes are carried
out in a world that shows the place reached; a mismatch stops the walk (L66). Exploring a torus by curiosity covers
0.89 ± 0.02 of the places in 12 moves against 0.77 ± 0.02 for a random walk. A plan made before the walk (L67): a
wave from the goal's token sets a pointer on each token, and the walk follows the pointers: on a map written by a
tour, goals at two moves at most 0.96 ± 0.02 and further ones 0.84 ± 0.04, always by a shortest path, against
0.62 ± 0.06 and 0.64 ± 0.05 for the search alone. On a map the agent explored itself behind walls, 0.88 ± 0.04 and
0.80 ± 0.05, its twelve moves covering 0.97 ± 0.01 of the places; on a map explored at random 0.70 ± 0.05 and
0.24 ± 0.05, for 0.66 ± 0.03 of the places. (The first report had 0.49 and 0.46: the input that shows a wall was too
weak, so walled moves were asked and chosen.)

### Knowledge placed on the map, then reasoning over it (L68 to L73)

The map circuit pointed at knowledge other than places: doors and keys that look alike stand at places, with eight
relations (moves, `holds`, `at`, `opens`, `opened by`). "Go to the place of what opens this door" (two links give a
token, the wave is seeded on it, the walk carried out in the world) is done at 0.88 ± 0.05 near and 0.75 ± 0.07 far,
always by a shortest path; with one token for the two keys (`types`) the question through a key falls to 0.44 ± 0.06
(L68). Then, one capability at a time, each with the lesion that removes it:

| | what the network does | 40 report seeds | lesion |
|---|---|---|---|
| L69 | inherits a fact stored once on a type, climbing `is a` when the relation asked reaches nothing | inherited 0.91 ± 0.04, from the type's type 0.90 ± 0.04 | no climb: 0.00 |
| L70 | holds a question of up to three relations told once, and follows it with nothing named from outside | 0.82 to 0.97 | slots never emptied: 0.00 to 0.15 |
| L71 | takes the order of the steps from the order of the telling | two words swapped (another answer) 0.85 ± 0.06 | one slot: 0.00 |
| L72 | stores the answer it reached as a link under a name, so the name is one step afterwards | 0.75 to 0.85 | nothing written: 0.00 |
| L73 | applies a definition told once with no object to individuals it was never told for | first ask 0.85 to 0.88, second 0.88 to 0.93 | definition not kept: 0.00 |

### More than three links a token (L74)

A token read back three links in one store and was silent with a fourth (0.33). The cause is measured, not guessed:
a store of n links read with one relation gives the true link a share 1/n of what is lit, and a relation the token
lacks gives any identity about 1/4; at n = 4 they cross, and no weight of a linear decoding separates them. So the
store is divided by relation rather than the decoding changed: the fourth link is read **0.90 ± 0.05 against
0.33 ± 0.07**, the fact held before 0.97 ± 0.02 against 0.35 ± 0.08, and the climbs are kept (445k neurons against
314k). Stated as a prediction: what an entity can hold is three links a store, stores are paid in neurons, and
which relations share a store predicts which facts interfere.

### The central figure: one network, one session (L75)

What L69 to L74 showed one at a time, in one network (`lib/questions/held_question`, 421k neurons) and one session per seed:
facts shown; questions of one to three relations told and followed; a property inherited by two climbs; a name
defined once, computed for two individuals and retrieved at the second ask; a fact read again once its token holds
a link more. Building it traced the loss L70 to L73 shared (about one question in eight): the read of a store
leaked through gates whose source was a fast held state; both are vetoes now, and fixing it is what lifted the questions from about 0.85 to 0.95.

| L75, 40 report seeds | one | two | three | inherited (2 climbs) | rule, first ask | rule, again | a link more |
|---|---|---|---|---|---|---|---|
| right | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.93 ± 0.04 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.97 ± 0.02 | 0.95 ± 0.03 |
| time (ms) | 900 ± 3 | 1660 ± 5 | 2451 ± 7 | 3079 ± 21 | 2239 ± 25 | 944 ± 55 | 903 ± 4 |

420 of 440 questions right. Lesions: without the definition kept the name is never answered (0.00) and the rest is
untouched; with nothing written at the end of a question the second ask takes as long as the first (2245 ms).

**Against human data** (`docs/design/predictions_human_data.md`; a first reading from secondary sources, to check on
the papers before it is claimed):

- **Hierarchies (Collins and Quillian 1969)**: the same in kind, a property stored once at the type and a time
  linear in the climbs; ten times slower in size (about 750 to 1090 ms a climb against a textbook slope near 75 ms,
  itself to be checked). What the circuit predicts is a ratio: a climb costs about what a relation of the question
  costs, since both are one turn of the same loop. It has no typicality, so it inherits the hierarchy model's known
  failure (Rips, Shoben and Smith 1973); the claim is the mechanism, not the hierarchy as a theory of semantic
  memory.
- **Automatization (Logan 1988; Rickard 1997)**: the same in kind, computed where nothing is stored, retrieved where
  it is, item by item; the gain does not transfer (door 2's first ask is as long as door 1's, 2313 ms). Retrieval is
  tried first and the procedure only when it reaches nothing, Rickard's exclusive choice rather than Logan's race.
  Different: the gain is whole at the second ask, so no power law; the circuit predicts two modes per item.
- **The fan effect (Anderson 1974)**: **absent**. A fact is read in 903 ± 4 ms on a token holding three links in its
  store and 900 ± 3 ms with two. The human cost of load is in time and graded; the circuit's is in accuracy and
  abrupt (L74). A difference from the data, stated as such.

### Acting on what was worked out: puzzles (L76 to L78)

A goal is told once and kept, a rule told once with no object (`new` = `opened by`, `at`: where what opens a thing
is), and then attempts all alike, in which the protocol gives the same ticks and names no relation and no object:
the network chooses what to ask (the goal, or the rule's name when the world said the way is shut), follows it to a
token, and a wave and a walk take the agent there in L68's world. About 520k neurons.

| 40 or 20 report seeds | solved | questions right | attempts | rule computed / retrieved (ms) | lesions |
|---|---|---|---|---|---|
| L76, one door (80 puzzles) | 0.81 ± 0.05 | 0.96 ± 0.03 | 3.00 | 2249 ± 21 / (one ask) | no goal kept 0.00; no rule 0.00, first question still 0.94 |
| L77, two doors, no list (20) | 0.75 ± 0.10 | goal 0.95, fetch 0.92 | 6.07 ± 0.07 | 2250 ± 40 / 1047 ± 40 | nothing seen to bar 0.00 |
| L78, what is left kept (20) | 0.95 ± 0.05 | goal 0.95, fetch 0.96 | 5.00 ± 0.00 | 2274 ± 18 / 1011 ± 11 | no last one met: fetch 0.49 ± 0.07 |

What these show beyond the rates: **what fails is the acting, not the working out** (questions right 0.96, puzzles
0.81, about what three waves and walks in a row leave); **the rule transfers** to a door it was never asked of (L77:
door B is met on the way and its key fetched by the same definition); **memory has a cost that can be counted**:
with one barring token n doors take 3n attempts, with a list of what is left 2n + 1 (measured for n = 2: 6.07
against 5.00 on the same worlds, seed by seed); and a lesion of the list's order leaves an agent that knows what is
left but not what comes first, at chance on the fetch.

### Facts found by trying (L79)

In L76 to L78 every fact was shown, so a reader can say the puzzle is a search in a table written by hand. In L79
the fact that matters (which of one to four look-alike keys opens the door) is not shown. The network says when it
does not know (its loop ends with a relation still to ask: 1306 ± 33 ms, against 2313 ± 24 ms for the name computed
when the fact is there), tries the first key the door did not refuse, keeps those refused, and when the door opens
writes `opened by` on the door's token by the same write a shown fact uses; a second episode then needs no search.

On the twenty report seeds: solved 0.80 ± 0.09, 0.95 ± 0.05, 0.95 ± 0.05 and 0.75 ± 0.10 with one to four keys,
in 3.00, 4.05, 5.53 and 5.67 attempts against 3.00, 4.10, 5.40 and 5.80 for a search with no repeat on the same
worlds (2n + 1 for a search with no memory: 3, 5, 7, 9); 0.20 ± 0.09 without the trace of the keys refused. The
second episode is solved in three attempts on 0.84 ± 0.09, as with the fact told, against 0.16 ± 0.09 when the
fact is not written. Not known is said in 1380 ± 57 ms, against 2249 ± 38 ms for the name computed. On links held
in synapses (L79.synaptic, 241k neurons against 601k) the circuit is level with the latches (0.85, 0.90,
0.85 and 0.85 solved; the second episode in three attempts on 0.94 ± 0.06 against 0.29 ± 0.11) and answers 100 to
250 ms sooner; it says not known on 0.90 to 0.97 of the questions with no fact, against 1.00. Predictions: trying
costs what a search with no repeat costs, key by key; a fact found is used at the cost of a fact told, with no sign
of how it was got; not knowing is said about 0.9 s sooner than an answer; an agent that loses the mark on what it
tried perseverates on the first candidate rather than drawing at random.

### Links held in fast plastic synapses (L80)

Until L79 a token kept its links as activity: latches, 25 to 30 thousand of a token's 43 thousand neurons. L80 holds
them in synapses written in one go by a three-factor rule (both ends firing at 50 Hz or more while a write signal is
on; cleared by a fourth signal; the same on both simulators), the relatives being fast weights (von der Malsburg
1981; Ba et al. 2016), fast Hebbian working memory (Fiebig and Lansner 2017) and three-factor rules (Frémaux and
Gerstner 2016). What is ours is its use: the synapses hold a permuted identity written from a layer every token
shares, read back through the relation asked.

*Tuning seeds only (twenty), not on Brian2:* L75's session as written gives **217 of 220
questions right, the same count as on latches** on the same worlds, the same times to within 50 ms (873, 1628, 2398
ms for one to three relations), a conclusion retrieved in 878 ms against 2198 ms computed, with **173,520 neurons
against 421,120**, and about 3.6 times faster to simulate (a rough ratio, on a shared GPU). Two predictions come
with it: a link shown for 80 ms is written whole where latches need longer, and since the layers are shared, a
token cannot be read while another is written (a question asked during a fact waits for its end), a constraint
with a parallel in the hippocampus's separation of encoding and retrieval (Hasselmo et al. 2002), cited as a
parallel, not a claim. Capacity is unchanged (three links a store): the limit is the code's, not the latches'.


### A kind deduced from traits (L81)

From L69 on `is a` was told, one link for each thing. In L81 nothing says what a thing is: a kind is shown once
with its traits (localist inputs, kept in bound synapses), a thing looked at later resembles it when it lacks none,
and the network writes the thing's `is a` link itself by the write every link uses. A fact of the kind asked of a
thing is then right 1.00 of the time, as by a link told, and 0.00 with the deduction lesioned, in the same time
(1991 ± 9 against 1987 ± 9 ms in the first report); two traits of three sort nothing; none of 360 questions failed.
In L79's puzzle among two keys and two coins, the question about the door ends "not known" on the kind KEY and only
things of that kind are tried: every episode is solved (1.00, as by L79's rule) in 3.98 ± 0.17 attempts against
5.83 ± 0.37, no coin fetched against 0.93 an episode, the second episode 1.00 in 3.00 attempts, none of 399
questions failed; without the deduction 0.00. 40 report seeds, GPU, run with the fixes of L84 (the first report,
before them, had solved 0.75 and 0.88, the losses being the base's); not checked on Brian2. Predictions: a link deduced costs and
serves as a link told; the match is all or none, a subset test (no "almost a key", no typicality); not knowing has a
content, the kind of what is missing, which is what the search is given.

### Kinds seen (L82)

The traits come from an image of 16 by 16 pixels through a spiking eye (pixels, 300 hidden neurons, the traits;
1,504 neurons), its matrices trained once offline as rates on the neuron's own rate curve (the method of Hunsberger
and Eliasmith 2015) and then run as spikes unchanged. On 40 report seeds **on Brian2**, a trait the image has is
seen 0.96 ± 0.00 of the time and one it lacks rejected 0.97 ± 0.00, 14 ms after the image comes on; the GPU gives
the same to the second decimal. Put in front of L81's questions (L82.2, 40 report seeds, with the eye's output taken as the
traits, before L84's clean-up stage), a fact of the kind asked of a thing whose kind was deduced from what the eye
saw is right 0.89 ± 0.02 on clean images (two relations 0.88 ± 0.05; traits given: 1.00; eye cut: 0.00), 0.53 ± 0.05
on noisy ones, against 0.61 predicted from the reads of single traits. The prediction is a product: a kind needs every one of its traits, so a
thing is sorted with probability about p³ for traits seen with probability p, and a kind taught from one image with
a trait missed or made up is wrong for all its things.

### A rule induced from a few successes (L83)

Until here a rule on kinds was told (a KEY opens a DOOR). In L83 nothing says what opens what. Three doors and three
look-alike keys (any key opens any door) and a coin stand on the ring; the network opens doors by trying (L79). When
a door opens it reads back from its own memory the kind of what opened it (the `is a` link it wrote when it looked at
the key), counts the success on that kind (a latch), and at the second success writes DOOR `opened by` KEY on the
token where its failed question had ended, by the write every link uses. 288,560 neurons, eighteen tokens.

On 40 report seeds, run with the fixes of L84 (the runner, even wiring, three timings; below):

| L83, 40 report seeds | episodes solved (each of 3) | rule read after door 2 | door 3 in three attempts | attempts, door 3 | coin fetched, door 3 |
|---|---|---|---|---|---|
| rule after two successes | 0.97 ± 0.02 | 0.95 ± 0.03 | 0.95 ± 0.03 | 3.05 ± 0.05 | 0.03 ± 0.02 |
| rule after one | 0.97 to 1.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 3.00 ± 0.00 | 0.00 ± 0.00 |
| no rule (lesion) | 0.97 to 1.00 | 0.00 ± 0.00 | 0.03 ± 0.02 | 4.95 ± 0.05 | 0.97 ± 0.02 |
| rule told (extra) | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 3.00 ± 0.00 | 0.00 ± 0.00 |

Before the rule, a door costs what a search with no repeat costs (3.62 then 4.28 attempts against 3.60 and 4.30);
from the success that writes it, the minimum. With the rule after one success the second door is already opened in
three attempts on 1.00 of the seeds, against 0.35 ± 0.08 after two. The network says it does not know on 1.00 of the
questions asked with the way shut, and 4 questions of 595 failed (`after two`). The same report before the fixes (20
seeds) had lost episodes in every condition alike (0.85, 0.80, then 0.55 to 0.70, the rule told included): those
were the base's losses, traced in L84 and gone here.

Predictions: **generalisation is a step, not a slope** (a search's cost until the success that writes the rule,
then the minimum, three attempts); **without the rule experience does not transfer** (two facts about individuals
are no knowledge about a third: the third door is searched as the first); **a rule induced serves as a rule told**
(the third door in three attempts 0.95 against 1.00 with the rule told, the gap being the seeds where the rule was not read); **knowing the rule makes the question longer
and the search shorter** (the question goes one step further, 3167 ± 11 against 2495 ± 12 ms, and saves two attempts
of about 25 s). Against
human few-shot generalisation (Gick and Holyoak 1983: two analogs induce a schema one does not; Xu and Tenenbaum
2007) the shape is that of a step after one or two instances; nothing here is graded or weighs a counter-example
(L86, below, completes a rule after one), and the number of successes is set by hand.

### The second central figure: from pixels to a rule, in one session (L84)

One session holds L81, L82 and L83: two kinds taught from one image each; doors, keys and a coin seen as images at
their places; each thing's kind written from what the eye saw; two doors opened by trying; the rule written after
two successes; a third door and a third key, seen only then, dealt with at once. Nothing says what a thing is nor
what opens what. 290,384 neurons, 40 report seeds, GPU, run once.

| L84, 40 report seeds | door 1 | door 2 | door 3 | rule read after door 2 | door 3 in three attempts | coins fetched (door 3) |
|---|---|---|---|---|---|---|
| seen (from pixels) | 1.00 ± 0.00 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.93 ± 0.04 | 0.85 ± 0.06 | 0.10 ± 0.05 |
| traits given | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.03 ± 0.02 |
| eye cut | 0.97 ± 0.02 | 0.93 ± 0.04 | 0.95 ± 0.03 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 |

The first two doors cost what a search with no repeat costs in every condition (3.55 ± 0.14 then 4.26 ± 0.16
attempts, the ideal 3.60 and 4.30). Things are sorted from images 0.99 of the time. With the eye cut nothing has a
kind, no rule can be written, and every door is a search (five attempts for the third, the coin always fetched).
**The cost of seeing is paid at sorting, and only there**: a key or a door whose trait flickered under the floor at
its one look has no kind, founds no rule and answers no call, and is found by search; that is the 0.10 between seen
and given. Getting there needed a clean-up stage between the eye and the traits: the eye's output taken as the
traits (L82.2's wiring) wrote stray 20 Hz glimpses as traits of a kind at its one teaching (things sorted 0.87 ± 0.03
against 0.98 ± 0.01 with a glimpse gating the look). **What the eye glimpses is not what is known.**

### Faults that grow with the size of the network

L81 to L83 lost episodes in every condition alike, the rule told included. Traced neuron by neuron on tuning seeds,
the losses had three causes, none in what those experiments add:

- **The runner**: a wait on the network looked back to an earlier signal and ended at once, the clock set back. A
  defect of the tool, fixed with a test; it touched protocols that chain waits on the network (L67, L76 on).
- **The wiring.** A projection was drawn link by link with probability 0.5: a neuron gets 10 of a population's 20
  synapses on average, three or fewer once in 770 pairs, **none once in about a million**. A network of 290,000
  neurons holds several million such pairs, so a few neurons in every network are not reached by one of their inputs.
  On one seed a single neuron of a 20-neuron latch had no synapse from the move a walk asks, fired through a veto of
  any weight (30, 90 and 240 failed alike), and ended the walk before its first step, every time that move was asked.
  With even wiring (each neuron of a target the same number of synapses, the sources still drawn) the same seeds are
  solved 14 of 14.
- **Three timings** of the call of a kind that held by a few tens of ms, exposed once the wiring was even.

Stated as a prediction: **with wiring drawn independently, faults that depend on the seed alone appear at a rate
that grows with the network's size** (a circuit of a thousand neurons almost never holds one, one of 300,000 holds a
few), each one recurring at every use of its gate; the cure is a rule of wiring or larger populations (40 neurons:
once in 10¹²), not stronger weights. This is a scaling law for spiking circuits built from small populations, which
matters for the next order of magnitude; and even wiring is a modelling choice (a brain has neither exact counts nor
independent draws), stated in `docs/modelling-choices.md`.

### Rules with and, or and not (L85 to L89)

L83's rule names one kind, and once written it is never put in doubt. Five experiments go on from there, one step each,
on the same base (289 to 330 thousand neurons, eighteen tokens, kinds given by their traits). Nothing is told of what
opens what. When a door opens the network reads back the kinds of what it holds, or of what it has put down, and writes
them on DOOR; the next doors are dealt with by what it wrote. Twelve report seeds each, GPU.

| | a door opens to | what the network writes | attempts where it serves | without it (lesion) |
|---|---|---|---|---|
| L85 | a KEY **and** a CARD | the two kinds in one link | 4.25 ± 0.25 (the least possible is 4) | no rule 6.33 ± 0.28; a rule of one kind, the door opened on 0.08 ± 0.08 |
| L86 | a KEY, then a KEY and a CARD | a rule too short, completed once the door stayed shut to it | 7.00 ± 0.00 at that door, 4.00 ± 0.00 at the next | no revision: the two doors opened on 0.00 ± 0.00 and 0.08 ± 0.08 |
| L87 | a KEY **or** a CARD | the second kind apart, under a key of its own | KEY gone 4.17 ± 0.17; KEY back 3.00 ± 0.00 | 6.00 ± 0.00 with the KEY gone |
| L88 | a KEY, **no** CARD held | the kind of what was put down, under a third key | a CARD in hand 3.00 ± 0.00 | 6.42 ± 0.15 |
| L89 | a BADGE, or a KEY and a CARD, and no MAGNET | the three links, on one token | MAGNET in hand 3.42 ± 0.42; BADGE gone too 5.00 ± 0.00 | no prohibition 8.00 ± 0.00 and 6.00 ± 0.00; no alternative 3.42 ± 0.42 and 7.00 ± 0.00 |

The full circuits opened 213 doors of 216. The write and the read are those of every other link; what makes an "and",
an "or" or a "not" is where a kind is written, and the state of the network when the door opens settles that. Two kinds
in hand go into one link, and both are fetched. A kind that opened a door while the rule's could not be had goes under a
second key, read only when the rule's kind cannot be had; written in the rule's own link instead, the same two kinds are
an "and", and both things are fetched where one would do (1.92 ± 0.08 against 0.92 ± 0.08). A kind put down before the
door opened goes under a third key, and a thing of that kind in hand is put down before the next door is tried.

Predictions, as measured on the report seeds: **each connective is paid for once, at its own price** (in L89 three
attempts for the first rule, six for the conjunction beside it, eight for the prohibition, since a thing is put down
only when nothing is left to try); **a counter-example costs one vain visit, then the search over what is left** (seven
attempts on the twelve seeds of L86), because what the rule named stays in hand; **the order of learning stays the order
of trying** (each time the KEY is gone, its empty place is visited before the alternative is read); **a prohibition
costs nothing where it does not apply** (three attempts with it and without it). L74's capacity was met again on a
tuning seed: with the three links of L89 in one store the rule could no longer be read, and two of them went to the
token's other store.

What is arranged: the order in which things are seen, a card or a magnet put in the agent's hand by the world, one
connective an episode. Each kind of failure leads to its connective by a wired path, in a fixed order, and no case here
needs the network to choose: whether it could tell what a failure means is not shown.

### A world nobody shows (L90 to L92)

Until L89 the places, the doors and the things were shown before the first question. In L90 the things are not: when a
call is not answered the network goes to a place it has not stood on, and what it meets there is a token like any other.
In L91 the places and the doors are not shown either: the agent starts on the only place it has seen, explores by
curiosity behind walls (L67), and the doors are opened on the map it wrote. In L92 nothing is explored beforehand: a
place stays one to finish until every open move from it is made, and when something is lacking (the door named is not
known, or a call is not answered) the network goes back to the first such place and explores from there until it is met.
A door opens to a KEY or a CARD (L87); four episodes, the thing that opened the first door gone in the second and third.

| 12 report seeds, GPU | places found | doors opened | attempts, episodes 1 to 4 |
|---|---|---|---|
| L90: things to find, the map shown | (shown) | 48 of 48 | 6.75 ± 0.59, 8.83 ± 0.42, 4.17 ± 0.17, 3.00 ± 0.00 |
| the things shown too | (shown) | 48 of 48 | 3.33 ± 0.22, 10.17 ± 0.27, 4.00 ± 0.00, 3.00 ± 0.00 |
| no new place gone to (lesion) | (shown) | 0 of 48 | none |
| L91: 14 moves by curiosity, then the doors | 1.00 ± 0.00 | 46 of 48 | 3.18 ± 0.18, 5.25 ± 0.33, 4.00 ± 0.00, 3.00 ± 0.00 |
| 14 moves drawn at random | 0.70 ± 0.05 | 22 of 48 | 3.67 ± 0.42, 4.33 ± 0.56, 3.75 ± 0.25, 3.00 ± 0.00 |
| L92: exploring by need | 1.00 ± 0.00 | 47 of 48 | 4.08 ± 0.50, 9.82 ± 0.63, 4.33 ± 0.33, 3.00 ± 0.00 |
| exploring first, the same circuit | 1.00 ± 0.00 | 47 of 48 | 3.17 ± 0.17, 5.33 ± 0.28, 4.00 ± 0.00, 3.00 ± 0.00 |
| no return to a place to finish (lesion) | 0.86 ± 0.05 | 22 of 48 | 3.00 ± 0.00, 3.67 ± 0.67, none, 3.00 ± 0.00 |

(Attempts over the doors opened. Exploring by need counts its moves among them; the two that explore first do not.)

Predictions, as measured: **a world not shown is paid for at the first door** (6.75 ± 0.59 attempts against 3.33 ±
0.22 with the things shown; the last two doors cost the same within an error); **giving a kind up costs every place
left, once** (before it looks for another way than its rule the network goes everywhere it has not been: 3.17 ± 0.30
places in L90, 4.83 ± 0.11 when the things were shown and nothing had been walked, 2.00 ± 0.28 places to finish in
L92), which should make that failure grow with the world; **exploring by need costs the same moves, paid later** (nine
either way: 21.2 attempts over the four doors, its moves included, against 15.5 and nine moves beforehand), so the
first door is opened with part of the map unknown; **without the return the agent is stuck once every move from where
it stands is made** (the third door is never opened).

What is still given: the walls and what is at a place are inputs from the world while the agent stands there, a place is
recognised by its content (two that look alike would be merged), and the protocol decides when a door not known is to be
looked for and when what was lacking is met. One loss has a known form, seen on tuning seeds in the three experiments: on
a place that holds three links, a walled move can be read as a link, which is L74's capacity once more.

### Rules over things never seen, a variable, a contrast (L93 to L97)

On twelve held-out seeds, GPU only, on `lib/kinds/kind_rules`:

- **Two rules found by trying, then chained** (L93): a gate opens to a key, the key lies behind a hatch that opens to
  a card. 35 episodes of 36; the first by trying in 7.33 ± 0.28 tries, the next two in 6.00, the least without
  foresight. What joins the rules is the list of what bars the way (L78).
- **A rule applied to what was never seen** (L94): a key and a gate never seen are sorted when first looked at, and
  the rule reaches them: the new key fetched first in 23 of 24, beside a look-alike lacking one trait that is never
  touched; without the rule 5.67 then 7.00 tries.
- **A shut way foreseen** (L95): a door that once shut the way keeps, in synapses, the place the agent was going to,
  and answers before any walk when that place is named again: 4.00 walks with no door found shut, against 6.00.
- **A rule with a variable** (L96): each gate opens to the key of its own colour. At an opening, a trait shared by
  the door and what is in hand writes a tie on the door's kind, which names no colour; at a gate of a colour never
  seen the right key is fetched first on 11 of 12 (0 of 12 without the tie).
- **The variable written only by contrast** (L97): the tie is written only when a key the gate had turned away shares
  no trait with it and the one that opened does. Where any key opens, no tie is written on 12 seeds of 12; with L96's
  tie there, the key of the gate's colour is fetched first every time, **a superstition** nothing in that world can
  correct. Where colours matter the tie waits for the first key turned away, then holds for a colour never seen.

### Time (L98 to L100)

A gate is open under one sign of a cycle of four. A sign keeps in synapses the sign it was watched after, and the plan's
wave steps that chain once per generation, so **the plan is the clock** (L98): the gate open on arrival in 48 episodes
of 48 at one to four moves, against 8 of 48 acting on the sign seen (all at four moves, the cycle's length). When the
world keeps its own pace (L99), a ring of 64 beats that runs by itself learns the period from one interval watched and
foresees the sign unseen for 3 to 11 periods: 48 of 48 at the first push, against 9 of 48 for a clock at its own pace;
it drifts by a part of a beat each period, one way per network, a prediction of when the foresight would fail. With
the walk taking time too (L100), the clock is moved ahead by the length of the walk during the plan, and the agent
leaves when the sign it foresees will open the gate as it arrives: 48 of 48, about 1.2 s into the sign whatever the
distance, against 12 of 48 with the clock not moved on by the plan.

### Agents that communicate (L101 to L109)

The last family puts two whole circuits in one network, each with a world of its own, joined by a channel. Each step
has its lesion: the channel cut. Twelve held-out seeds each on the GPU. L104 to L106 were run again on Brian2 on
report seeds 100 to 107, every condition, and compared seed by seed: L104 and L106 give the same outcome on every round
(2,400 and 960 rounds), L105 on 3,891 rounds of 4,000, no measure two standard errors apart. Their noise is drawn by the
protocol, so this shows the two simulators compute the same thing, not that the games survive neural noise. L101 to
L103 (whole circuits of about 325,000 neurons, days of CPU) are on the GPU only.

| | what passes between them | with the channel | channel cut, or the lesion named |
|---|---|---|---|
| L101 | a rule told in three words (HATCH, `opened by`, CARD) writes the link an opening writes | six walks, the fewest, no useless thing fetched, 12 of 12 | eight walks and a useless thing, 12 of 12 |
| L102 | one agent says the two rules it found by trying; the other was told nothing else | listener's first episode in 6.00 ± 0.00 walks, no coin | 8.00 ± 0.00 and a coin, as the speaker before it |
| L103 | knowledge split: B has the goal and the rules, A has seen the things; B names the kind it lacks, A answers with a place | solved 10 of 12, six walks each | 0 of 12; 0 of 12 with the same words under other meanings |
| L104 | eight signs with no meaning, five objects; a shared success writes object onto sign (speaker) and sign onto object (listener) | 0.84 ± 0.06 of the last ten rounds right; 10 seeds of 12 settle, at round 60 ± 7 | 0.15 ± 0.03 cut; 0.20 ± 0.05 when only the listener learns (chance 0.20) |
| L105 | the signs as tones, heard through sixteen filters spaced as on a cochlea, the loudest band alone kept | 0.88 ± 0.06 clean, 0.82 ± 0.05 at 10 dB of white noise | 0.26 ± 0.04 at 0 dB; 0.22 with no sound |
| L106 | a person with a fixed word for each object names it and points at it, twenty rounds, then the word alone | 0.99 ± 0.01 understood alone | 0.67 ± 0.04 named without pointing; 0.24 ± 0.02 pointed without words |

In L101 to L103 the vocabulary is given (a word is what a thing looks like) and the kinds are coded on other tokens in
each agent, so **what is said is understood by a network that codes it elsewhere**: only the look of a thing is shared.
The speaker says what it knows from its own links, at the speed of its own questions (the second word of a rule comes
when the question it asks itself is answered). In L103 a request is made only where the agent's own search fails, and
an answer is not kept: the key's place was asked again each time it was needed. **The same words with no shared
meaning are worth nothing**: with the places learnt under other names, every word passes and the task fails as without
the channel.

From L104 nothing is given. It is a Lewis signalling game in spikes, and the agreement uses no mechanism beyond the
three-factor write of every fact: a success, told to both, makes what fired fire again while the pairs are written.
Predictions: **both must learn** (the listener alone stays at chance and the speaker wanders over more signs); **a sign
taken twice is the slow part** (a new object needs a free sign and a right guess in the same round, so the time to
agree grows with the objects and the signs already taken); **a sign once agreed is never changed**, and the
conventions differ by seed. Through sound (L105) the agreement is unchanged at 10 dB and lost at 0 dB: **a threshold of
signal to noise between 10 and 0 dB**, set by the loudest noise band against the tone's; the first circuit, which let
every band through, wrote noise onto objects at every level, and only a winner-take-all over the bands saved it. With
a gesture (L106) **one round per word is enough** (fast mapping); by trial and error the same twenty rounds teach two
words in three, and pointing without words teaches nothing that lasts.

Three steps followed, on twelve held-out seeds each, on the GPU only:

| | what changes | result | control |
|---|---|---|---|
| L107 | after L104's single signs, scenes of two objects told in two signs one after the other; which role the first word is for is written by the first shared success | 0.98 ± 0.01 of the last twenty sentences understood, no roles exchanged (0 of 240); scenes never shown 0.92 ± 0.04 | the order's synapses cut: 0.47 ± 0.04 understood, 0.45 ± 0.04 exchanged, the two objects still right in 0.92 |
| L108 | L104's game with the turns and the noise in the circuits: the neurons' membrane noise picks a sign or a guess, each agent speaks, points and lets the round go by itself | 0.89 ± 0.04 of the last ten rounds right; a sign agreed answered in 309 ms, a new one in 512 ± 4 ms | 0.84 ± 0.06 paced by the protocol; 0.00 with the channel cut |
| L109 | L105's game, draw for draw, heard through sixteen resonators and twenty spiking fibres a band in place of computed filters | 0.91 ± 0.05 clean and at 10 dB; 0.64 ± 0.09 at 0 dB; chance at -10 dB | L105's filters: 0.88, 0.82 and 0.26 ± 0.04 at 0 dB (+0.38 ± 0.09 seed by seed) |

Predictions: **the order costs one success, the words many** (the order agreed by sentence 1.75 ± 0.33, against
about sixty rounds for five words), and an error of order is an exchange of roles with the right objects; the order
is arbitrary (each convention arises, 5 and 7 seeds of 12). **A guess takes about 200 ms longer than a recall**, the
time the noise takes to break a tie, and a listener of L108's kind does not guess into silence. **The ear's threshold
moves 10 dB lower** with fibres whose rate is capped by their refractory time, and the tones lost first are those
between two bands.

What stays arranged: in L104 to L107 the noise that makes a speaker babble or a listener guess is drawn by the
protocol, and only L108 has moved it and the turns into the circuits (as the neurons' membrane noise, a term of the
model); a word's time in a sentence is the protocol's (L107); a sentence has two words for two roles, every scene of
one form, and no word for the relation; roles are fixed by the world; L109's cochlea is simulated beside the network,
one rate a band crossing over, its phase unused; pointing is perfect; the listener believes what it hears.

## Against the literature

Each brick exists: binding in spiking neurons and action selection by a basal ganglia model (Eliasmith's SPA and
Spaun); a WordNet of 117,659 items in 2.5 million spiking neurons with hierarchies of 13 levels at 98 % (Crawford,
Gingerich and Eliasmith 2015, read in full); wavefront planning (Ponulak and Hopfield 2013); assemblies (Papadimitriou
et al. 2020; Müller et al. 2020); cognitive maps over relations (the Tolman-Eichenbaum Machine). No work in this
field wins on capability, this one included: a dictionary and a breadth-first search answer every question here
exactly and at once. What a program does not give is what each experiment reports beside its rates: times, patterns
of error, capacity, and what a lesion removes and leaves.

Against Crawford et al. 2015, whose own stated future work is online learning and control:

- **Knowledge written online, in one showing**: new individuals, new facts, conclusions the network reached itself
  (L72, L73), facts found by acting (L79), the kind of a thing seen (L81, L84), a rule induced from one or two
  successes (L83) with its alternative and its prohibition (L87 to L89), and the map of the world it walks in (L91,
  L92), all written while it runs by the same three-factor write; there the weights are derived offline. The eye is
  the exception, trained offline by the method Eliasmith's group uses (Hunsberger and Eliasmith 2015).
- **The steps controlled by the network**: which relation to ask next, when to climb, when a question is done, when to
  apply a rule, what to fetch or put down, which place to go back to and explore; there the experimenter sequences
  each step.
- **Individuals that look alike** kept apart by tokens, with a `types` control that fails where it should (L65, L68).
- **Scale is theirs, not ours**: 11 to 18 tokens here against 117,659 items.

The matching of a thing against stored traits is old (adaptive resonance, Carpenter and Grossberg 1987;
feature-comparison models, Smith, Shoben and Rips 1974), as is the induction of a schema from a few cases (Gick and
Holyoak 1983) and its Bayesian accounts (Xu and Tenenbaum 2007; Lake, Salakhutdinov and Tenenbaum 2015). So are
learning rules with connectives (people learn a conjunction more easily than a disjunction: Bruner, Goodnow and Austin
1956; Haygood and Bourne 1965; no comparison is made, since the costs of L85 to L89 follow the order their episodes
are arranged in), a rule kept beside what escapes it (Nosofsky, Palmeri and McKinley 1994), and going back to the edge
of the known map (frontier-based exploration, Yamauchi 1997). What is ours is narrow: the outcome of the match and the
rule induced are links written in the store every fact uses, so the loop of questions and the puzzle use them with no
change. For communication the games are classical: the signalling game (Lewis 1969; Skyrms 2010) and the naming
games of robots that agree on a vocabulary (Steels), fast mapping of a word with its referent in children (Carey and
Bartlett 1978) and the role of joint attention (Baldwin; Tomasello). What is new here is only that a convention is
written by the same spiking write as a fact, and that a word heard enters the same loop of questions as a thing seen. These references are cited from memory, and those on connectives and exploration from abstracts and citations
found by a search; none was read in full.

`docs/positioning.md` keeps the fuller list, searched again on 2026-12-17 through L121 with Dehaene's group (the workspace, C1 and C2, chaining, languages of thought); it found a spiking workspace that chains operations (Chateau-Laurent, Eliasmith and Thill 2020) and instructions followed by Spaun 2.0 (Choo 2018), which narrow the claims on control. A proper reading day is still owed before these claims are made.

## Honest limits

- **Much is built in.** Weights are set by hand, circuit by circuit, and the relations, their permutation keys and
  the assignment of relations to stores are chosen. The results show that the architecture can be made to work and
  which parts it needs, not that the essay's theory is right. Of what the network does, only the binding units'
  recruitment, the facts and the conclusions are learned; the circuits that control it are not.
- **The scale is small**: 11 to 18 tokens, 8 to 10 relations, nine places, two to five kinds, eight to fifteen traits.
  A token costs about 16 to 18 thousand neurons on synapses (38 thousand on latches); Crawford et al. spend about 21
  neurons an item on average. At eighteen tokens the identity code is full: 64 units do not hold more identities that
  stay apart under every pair of relation keys, and L83's two last ones were annealed against the links it stores.
  L89, with five kinds, had to give up two places and a door to fit.
- **The world is small and kind.** Images are synthetic (parts at fixed places in a 3 by 3 grid), a thing gets one
  look, the eye is trained offline, a match is all or none, and in L83 any key opens any door. L85 to L92 take their
  traits as given, not from the eye, and their worlds are arranged so that each connective comes up. A rule is only
  ever added to: a counter-example completes it (L86), nothing weighs it, and no kind is ever taken out of a rule.
- **Some pacing is still the protocol's**: the ticks of an attempt and the generations of the planning wave (13 to 17
  s of a 25 s attempt), the cues that tell a fact, in L79 the tick that follows "not known", and in L92 when to look
  for a door not known and when to stop. The world's part (doors, keys, what bars the way) is written in the protocol.
- **About one question in twenty is still lost** in L75, not traced; in L84, 12 of 598 questions (walks that do not
  stop on a token, a call no thing answers). In L85 to L92 the full circuits lost 6 doors of 360 on the report seeds,
  not traced (the reports kept only their means).
- **Reports to run again.** The runner's defect touched protocols that chain waits on the network (L67, L76 on), and
  L81 to L83 ran with drawn wiring. L81 to L84 are reported with both fixed, and L67's explored map was run again with
  the runner fixed; L67's plan on the tour's map and L76 to L79 are still owed (the tour and L66 chain no waits and
  stand as reported): their numbers above may move a little.
- **Brian2 has checked little from L66 on.** The GPU simulator agreed with Brian2 statistically on L45 to L65 (not
  L65a; within one or two standard errors, on 8 seeds), and the eye of L82 was run on Brian2 on its 40 report seeds
  (the same as the GPU to the second decimal). The sessions from L66 on are on the GPU only. One report seed of
  L75 (421k neurons, 3.2 h) was run on Brian2: 11 outcomes of 12 as on the GPU, times within 50 ms, and one question
  lost on Brian2 only (the loop did not end; not traced). One tuning seed of L84 was run on Brian2 (16 h): the
  same doors opened in the same attempts, the same things picked and the same rule as on the GPU, which is an
  agreement on one seed, not a statistical check. L80's three-factor rule is identical on both simulators without
  noise. L85 to L103 and L107 to L109 have not been run on it. All are owed before a result is shown; they wait until there is more to
  show.
- **Communication on Brian2: the signs, not the sentences.** L104 to L106 agree with the GPU round by round on 8
  report seeds (L105: 3,891 rounds of 4,000), but their noise is the protocol's, so this checks the computation, not
  robustness to the neurons' own variability. L101 to L103 are on the GPU only, left owed by choice (days of CPU).
- **Reports on 12 seeds** for L85 to L109 (one seed lost moves a rate by 0.08), 20 for L77 to L79 (a night's budget), 40
  elsewhere; L80 on tuning seeds only.
- **The human comparisons** come from secondary sources and differ in size everywhere and in form for the fan effect.
- **The rate model's own limits remain** (deliberation as a hand-written loop, C8 not established; senses and
  attention in probes only).

## What a thesis would ask

The project so far is a proof of concept of a method (lesioned controls, held-out seeds, two simulators, circuits
as readable text) and of a result: a spiking network of a few motifs stores knowledge online, reasons over it under
its own control, and acts on the conclusions, with predictions of time, capacity and lesion. The questions it opens,
the first four raised by its latest results:

- **Neuromorphic hardware.** The circuits are discrete spiking signals, and L80's store is a local three-factor rule:
  the kind of rule Loihi 2's programmable learning engine is built for (local rules on pre- and postsynaptic traces,
  with a third factor). Eliasmith's group already runs Nengo models on Loihi. Can the integrated network run on such
  a chip, in real time, and what of the rule (a gate within 20 ms, a clear) survives its constraints? The text
  language would need a back end to an interchange format such as NIR.
- **Neurons per fact.** A token costs thousands of neurons here and an item tens in Crawford et al. Where does the
  cost go (gates per relation, latches, copies of the read path), what is the least a token needs, and does the
  brain's budget for an entity constrain the design? L74's "three links a store" and L80's 2.4-fold saving are the
  first two data points.
- **Faults and scale.** L84's law says that a network built from small populations with drawn wiring holds faults
  that grow with its size. What wiring rule, population size or redundancy keeps a network of millions of neurons
  as reliable as one of thousands, and is there a biological counterpart (a homeostatic count of inputs)?
- **What a failure means.** A door that stays shut can mean a condition the rule lacks, a thing that should not be
  held, or a rule that is wrong. Here each failure leads to its one reading by a wired path, in worlds where only that
  reading fits (L86 to L89). What lets a network choose between readings, keep two until a case decides, and take a
  kind out of a rule? How hard people find each form of rule is known (Haygood and Bourne 1965), and would be the data
  to set it against.
- **Perception learned online.** The eye is trained offline on synthetic parts; kinds are taught from one image and
  matched all or none. A thesis would learn the features while the network runs and grade the match (typicality),
  which would also answer the Rips, Shoben and Smith objection to the hierarchy.
- **A planning wave paced by the network.** The wave is the one long step still paced from outside. Making it the
  network's own would save little time (about a fifth), but would remove the last clock in an attempt; it is a claim
  about control, not speed.
- **Learning the control.** The facts and conclusions are learned; the circuits that sequence a question are wired.
  Can the selection of the next step be learned from reward, as in models of the basal ganglia?
- **Distributed codes and scale.** From eighteen tokens, where the identity code is full, to hundreds: identities,
  stores and the read path as the number of entities grows, against a human capacity limit.
- **Language from agreement.** L104 to L106 agree on single signs, L107 on two signs whose order carries two roles,
  L108 with its own noise and turns. Can words and order be agreed together, with a word for the relation and
  sentences of other lengths, the place in the sentence counted by the listener rather than marked by the protocol,
  and does that shed light on the "language of thought" in Dehaene's sense? The step from a convention for objects to
  one for relations has begun with two roles; the rest is open.
- **Human data.** Typicality, a fan effect by relation (a prediction a program does not make), two modes of
  response time per item, tested on the papers rather than secondary sources.
- **The essay.** Which of its predictions fail (e25 already does), and what that changes in the architecture.
