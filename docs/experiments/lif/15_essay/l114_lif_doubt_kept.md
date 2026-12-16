# Experiment L114: doubt kept as a link to a token (`experiments/lif/15_essay/l114_doubt_kept/`)

**State (2026-12-16): reported on twelve report seeds (GPU). The doubt is kept, consulted and reached by
questions, and with the note cut nothing is; what it is worth is smaller than the first eight tuning seeds said:
a wager is declined for 0.65 ± 0.11 of the things doubted in an earlier scene and 0.13 ± 0.06 of the others, and the
wagers taken are right on 0.79 ± 0.07 against 0.69 ± 0.06 forced (+0.10 ± 0.05). The losses are traced: the note
goes on the tokens chosen, and in a hard scene the thing asked about is often not among them.****

L113 gave the network a doubt: a latch set when two tokens were chosen at once for long enough, which lets it
decline a question. That doubt lives as long as the object is held: cleared with the workspace, nothing is left of
it, and nothing else in the network can use it. Here the doubt is made a token among the others, as a key or a door
is one. An object stands for it and takes a token; a doubt that arises is written as a link from the things doubted
to that token, in the store where every fact is; and what was a state of the monitor becomes a fact about a thing,
which the network keeps, consults when a wager is offered later, and reaches by questions as it reaches any other
token. Metacognition is still meant in its operational sense (L113): here a judgement made before the scene is seen,
from what earlier scenes left (the prospective judgements of the studies of metamemory; Nelson and Narens 1990,
cited from memory, not read again). A functional marker (essay §9.3): nothing here says the network knows that it
doubts.

## What is added (`circuit.net`, L113's lines and two parts more on `lib/held_question_synaptic`; 185,380 neurons)

- **A token of doubt.** A twelfth object stands for doubt and is shown once with the facts, with no link: it takes
  the twelfth token as any object takes one. No line says which token it is: `own` fires in the token whose three
  units are that object's pattern, and `doubt_id` carries its identity.
- **The doubt noted.** From the onset of L113's `doubt`, each token then chosen writes a link to the token of doubt
  under the relation `sure` (the library's spare relation), through its port onto the layer where links are held in
  synapses. One token at a time, the next once the one before is noted and its port silent: two tokens writing at
  once on the layer they share take each other's links (seen on the first run, and in
  `experiments/bench/map_link_synapses`). The marking ends when none is left to note, so that the tokens a question
  goes through afterwards are not noted.
- **The doubt consulted.** `offer` asks `sure` of the token the network is on, as a move is asked; if the token
  reached is the token of doubt (its object read back, `answer[DOUBT]`), the wager is declined. L113's line
  (declined while the latch itself holds) is kept beside it.

So the doubt is written by the network on the tokens it concerns, and read like a fact: `sure` can be the relation
of a question, alone or after another.

## The world and the trials (`circuit.protocol`)

L80's world and facts (eleven tokens) and the object of doubt. Four things are asked about (two keys, two doors),
each always seen beside the same other thing (the room, the house, a person, the keeper: never a thing asked about),
at a strength of its own for the seed: 16, 20, 23 or 24 mV against 25, dealt by the seed. A thing is easy or hard
to see, and stays so: what a doubt noted once is worth later.

- **scenes** (8 a seed): L113's forced trial. The two shown together for 300 ms, and 2 s later a question of one
  relation about the first, which has to be answered.
- **wagers** (16 a seed): the thing shown alone at 25 mV, and a wager offered on its next scene before the scene is
  shown. Nothing is contested then and L113's latch is silent. The scene is then shown and answered whatever was
  wagered, so that what the declined wagers would have earned is known.
- **reports** (9 a seed, at the end): each thing shown alone and the question "is it sure?" (the relation `sure`),
  then five questions of two relations that go through a thing and end on `sure` ("what opens this door, is it
  sure?", "what this person owns", "the door this key opens").

What the protocol does: it shows, clears the workspace before every trial, tells the questions, offers. What the
network does: holds a doubt from its own choice, writes it on the tokens chosen, and when offered a wager asks
itself and declines.

## Controls

- `no note`: the link is not written. It is L113's network, whose doubt is held only while the object is.
- `no consult` (extra): the link is written and `offer` asks nothing.

## Report (twelve report seeds 100 to 111, GPU, commit 6387c68; `results/l114_doubt_kept_gpu.txt`)

Means over seeds ± standard error. Circuits `whole` a45171babc2f, `no note` 1e98ffe16078.

| thing beside at (the thing at 25 mV) | 16 mV | 20 | 23 | 24 |
|---|---|---|---|---|
| scenes answered right | 1.00 | 0.76 ± 0.12 | 0.57 ± 0.13 | 0.36 ± 0.12 |
| a doubt held in a scene | 0.00 | 0.26 | 0.62 | 0.74 |
| wagers declined | 0.21 ± 0.11 | 0.33 ± 0.14 | 0.42 ± 0.14 | 0.62 ± 0.14 |
| "is it sure?" ends on doubt | 0.25 | 0.33 | 0.50 | 0.75 |

| | `whole` | `no note` |
|---|---|---|
| scenes answered right, forced | 0.69 ± 0.06 | 0.69 ± 0.06 |
| right among the wagers taken | 0.79 ± 0.07 | 0.69 ± 0.06 |
| right among the wagers declined | 0.53 ± 0.12 | none declined |
| gain (taken less forced) | +0.10 ± 0.05 | 0.00 |
| wagers declined | 0.40 ± 0.06 | 0.00 |
| declined, things doubted in an earlier scene | 0.65 ± 0.11 | 0.00 |
| declined, the others | 0.13 ± 0.06 | 0.00 |
| L113's latch held at a wager | 0.00 | 0.00 |
| "is it sure?" on doubt, things doubted / others | 0.71 ± 0.12 / 0.17 ± 0.07 | 0.00 / 0.00 |
| two relations ending on `sure`, things reported doubted / others | 0.97 ± 0.02 / 0.00 | none reported |

What holds: a doubt that arose in a scene is acted on tens of seconds later, on a thing shown alone, with L113's
latch silent at every wager; nothing of it is left with the note cut; and once the link is there, questions reach it
as any fact (0.97 against 0.00 through a second relation). What is weaker than on the first tuning seeds: a third of
the things doubted are not declined later (0.65), and the gain is two standard errors (+0.10 ± 0.05). Seed by seed
the things doubted are declined on 1.00 (four seeds), 0.88, 0.67, 0.64, 0.50, 0.38, 0.12 and 0.00 (one seed had no
doubt).

**Where the lost notes go** (from the report's rows, and traced on tuning seeds 8 to 19, which give the same:
0.47 ± 0.12 declined, gain +0.05 ± 0.04). The note is written on the tokens chosen when the doubt arises. A scene's
choice is near-deterministic for a pair and a seed: it ends on the thing, on the thing beside it, or on a third
token that looks like one of them, the same way each time. Splitting the wagers of the report by where the doubted
scenes ended:

| wager on a thing | declined (seeds) | wagers |
|---|---|---|
| doubted in an earlier scene that ended on the thing | 0.78 ± 0.15 (8) | 38 of 45 |
| doubted only in scenes that ended on another token | 0.49 ± 0.15 (9) | 24 of 49 |
| never doubted | 0.13 ± 0.06 (12) | 14 of 98 |

On tuning seeds 0 to 7: 38 of 39, 4 of 6, 7 of 83; on tuning seeds 8 to 19: 37 of 43, 12 of 54, 11 of 95. So the
mechanism holds where the thing was among the tokens chosen (0.72 to 0.97), and half of the doubts of the report
seeds arose in scenes where it never was: the first eight tuning seeds held six such wagers, the report seeds 49.
Two more causes, each seen on one or two seeds of twelve: an object that recruits two tokens at the facts (the
tokens are then shifted and the object of doubt has none; a loss of the base library), and a note cut short when a
token not chosen writes during another's note (fixed in L115, not brought back here).

## First runs (tuning seeds 0 to 7, GPU; not a report)

Means over seeds ± standard error, `whole`.

| thing beside at (the thing at 25 mV) | 16 mV | 20 | 23 | 24 |
|---|---|---|---|---|
| scenes answered right | 1.00 | 1.00 | 0.58 ± 0.14 | 0.65 ± 0.15 |
| a doubt held in a scene | 0.00 | 0.00 | 0.58 ± 0.17 | 0.58 ± 0.14 |
| wagers declined | 0.19 ± 0.12 | 0.00 | 0.62 ± 0.14 | 0.72 ± 0.16 |
| "is it sure?" ends on doubt | 0.25 ± 0.16 | 0.12 ± 0.12 | 0.62 ± 0.18 | 0.75 ± 0.16 |

A wager is declined for 0.95 ± 0.03 of the things doubted in an earlier scene and 0.09 ± 0.05 of the others, the
first doubt 75 s before on average; L113's latch is held at none of the wagers. The scenes of the wagers taken are
answered right on 0.95 ± 0.03, against 0.80 ± 0.03 for all of them (+0.16 ± 0.03) and 0.52 ± 0.09 for those of the
wagers declined. "Is it sure?" ends on the token of doubt for 0.88 ± 0.08 of the things doubted in a scene and
0.19 ± 0.07 of the others; a question of two relations ends on it for every thing reported as doubted and for none
of the others (1.00 against 0.00). With the note cut (three seeds) nothing is declined and nothing reported. A first
pass with the hard things at 22 and 24 mV gave the same with fewer wrong answers to avoid (+0.09 ± 0.04).

## Predictions

- **A doubt is kept on what was chosen, not on what was shown.** A thing lost to a look-alike in its scene leaves
  the doubt on the look-alike: shown alone later it is wagered on with confidence, and the look-alike is declined
  for nothing (0.13 of the things never doubted, against 0.00 with the note cut). Misplaced confidence follows the
  error of identification, with the same sign.
- **The judgement costs a question.** The wager is declined 150 to 200 ms after the offer, the time of a question of
  one relation, where L113's latch declines at once: a judgement from memory is slower than a judgement from the
  contest held.
- **One doubt lasts.** With no count and no forgetting, a wager is declined as often 75 s after the doubt as just
  after it, and a thing noted once stays declined however well it is seen later.
- **The lesion leaves the answers.** With the note cut the scenes are answered as before (0.69 ± 0.06 both), the
  latch still declines while a scene is held (L113), and only what crosses the clearing is lost.

## What was traced

- **Two tokens writing at once take each other's links.** First written by every token chosen while the doubt was
  marked: a door's token then held 14 to 19 units in a store that should hold 5, the links of the other tokens
  chosen with it, and nothing was decoded from it. One at a time, and the next only once the port of the one before
  is silent (a first version, which waited only for the note, still left 14 units).
- **The conjunctions of the note leaked** at a veto of 90 with a relay of 20: tokens that were not chosen were
  marked to note. At 250 (the default of a conjunction) they do not.
- **A timer for the marking was fragile**: a slow detector on `marking` at 0.08 never ended it and at 0.09 ended it
  in 300 ms. It ends by logic instead (a token noted, none left to note).
- **The wager's consult takes 150 to 200 ms** from the offer to the token reached: at L113's offer of 200 ms the
  wager was declined one time in four. The offer lasts 400 ms.
- **A thing never doubted in its own scenes is noted at times** (a wager declined for 0.09 of them): in a contest
  a third token is chosen for a while (L110), and it is noted with the two. Not traced further.

## Limits

- The first eight tuning seeds overstated the result (0.95 declined, +0.16 ± 0.03): they held few scenes that ended
  off the thing. The report and tuning seeds 8 to 19 agree with each other, not with them.
- The note is on the tokens chosen. Noting the thing asked about instead (the token the question starts from) was
  not tried: it would need the doubt to last until the question, which L113's latch does.
- The object that stands for doubt is given: shown once by the protocol, as a word would be taught. The network
  does not come to it by itself.
- One doubt is enough and is never taken back: a thing noted once is declined for good, and a thing seen well ten
  times after it stays doubted. No count, no grade, no forgetting; L111's wipe on a prediction that fails would be
  the way to take one back.
- What is noted is the tokens chosen, not the question nor the scene: "I doubt this key", not "I doubt that this key
  opens that door". A doubt on a link itself (a rule) is not here.
- The world makes the note worth keeping: a thing's scene is always as hard. Where the difficulty changes from one
  scene to the next, the note would decline for nothing.
- The token of doubt keeps no link back to what was doubted ("what do I doubt?" cannot be asked): its store holds
  three links.
- A key's first store then holds three links (opens, owner, sure), the most it can.
- The protocol offers, shows and clears; the wager is on one forced question of one relation.
- L113's lines and L110's line are copied in (`docs/tech_debt.md`).
