# L96: a rule with a variable

`experiments/lif/08_tokens/l96_same_value/` (text form, on `lib/kind_rules`).

**State (2026-12-13): a short report on the first twelve report seeds (GPU, `results/l96_same_value_gpu.txt`,
rows in `results/l96_same_value_gpu.json`); not checked on Brian2.** Before it, eight tuning seeds.

Every rule so far names a kind: GATE `opened by` KEY (L83), with and, or and not (L85 to L89). Here that is not
enough: each gate opens to one key only, the one that has the gate's own colour. What has to be found ties two
roles by a value it does not name: *the key must share a trait with the gate*. The test is the one asked of any
rule with a variable (Marcus et al., 1999: a pattern followed with items never heard): a gate and a key of a
colour no thing had are shown after the rule is found, and the right key is to be fetched at the first try.

## The world

L85's ring of eight places round a centre. Two kinds are shown with their traits, KEY and GATE. Every gate has a
gate's three traits and one more, its colour; every key a key's three and a colour; the colours are traits like
the others, lines of the same input. A gate opens to the key of its colour and to no other. Two gates and two keys
are shown at their places at the start. Three episodes, each with one gate as its goal, the keys back at their
places between them: the first gate, the second, then a third gate shown with a third key just before, of a
colour never seen. Nothing is told of what opens what.

## What the network does

Added to `lib/kind_rules` (with `CHAINED`, `REVISE` and `GONE`), in the experiment's own `circuit.net`:

- *A thing's own traits.* A thing looked at keeps the traits it was seen with, in synapses from a population of its
  own token (`mind`) onto one unit a trait (`its_traits`), as a kind keeps its traits in `lib/kinds`. Whenever the
  thing is brought to mind its traits light again.
- *Agreement.* The door brought to mind puts its traits on a bus (`door_trait`); a thing brought to mind with it
  `agrees` when one of its own traits is on that bus. Nothing says which trait.
- *The tie.* After an opening the door in view and what is in hand are brought to mind together (`compare`). When
  a thing in hand agrees with the door, the kind of the door that opened keeps it (`tied`, a state of the kind's
  token, beside the rule written on it).
- *The kind called under a tie.* At a later gate the question passes by the kind GATE; the tie is read
  (`must_agree`). When the rule's kind is called, the things that answer are brought to mind with the gate the
  question is about, and those that do not agree are no candidates (`unfit`), so long as one agrees.

The first episode is a search by trying (L79). In the second, KEY is called and the key of the gate's colour is the
one fetched; in the third the same happens with a gate and a key seen once, of a colour no rule was learnt on.

## Controls

- `tied`: as written.
- `no tie`: nothing is kept on the kind beside the rule. KEY is called and the first key shown is fetched; when
  the gate stays shut the rule is found to name too little (L86) and the other keys are tried in the order shown.

## Short report (report seeds 100 to 111, GPU)

| condition | episodes solved, 1 to 3 | tries, episodes 1 to 3 | right key fetched first, 2 and 3 | rule read back | questions failed |
|---|---|---|---|---|---|
| tied | 1.00 ± 0.00, 1.00 ± 0.00, 0.75 ± 0.13 | 3.67 ± 0.28, 3.00 ± 0.00, 3.00 ± 0.00 | 1.00 ± 0.00, 0.83 ± 0.11 | 1.00 ± 0.00 | 5 of 207 |
| no tie | 1.00 ± 0.00, 1.00 ± 0.00, 0.67 ± 0.14 | 3.67 ± 0.28, 4.33 ± 0.28, 7.00 ± 0.00 | 0.33 ± 0.14, 0.00 ± 0.00 | 1.00 ± 0.00 | 24 of 262 |

(Mean ± standard error over the twelve seeds; tries over the episodes solved. "Right key first" counts an episode
where no key was fetched as failed.) The predictions, on these seeds:

- *A value never seen costs nothing more*: at the third gate a key is fetched on ten seeds, and on the ten it is
  the key of the gate's colour, first; the nine episodes that end take 3.00 ± 0.00 tries. At the second gate the
  right key is first on twelve seeds of twelve.
- *Without the tie the search grows with the keys*: the right key is first on four seeds of twelve at the second
  gate (4.33 ± 0.28 tries) and on none at the third, 7.00 ± 0.00 tries on the eight episodes solved.
- *One opening writes it*: the tie acts at the second gate on every seed, whether the first episode took three
  tries or five.

No episode is lost to the rule. The three lost with the tie, and the four without, are all third episodes lost
to the map, in a walk:
- seeds 100 and 106, in both conditions: the wave does not leave the place of the third gate (100) or of the
  third key (106). With tuning seed 5 these are the three seeds of twenty where a thing shown after the second
  episode lies on a place whose two moves are N and E, the store of `holds`: three of three lost, and none of the
  things shown at the start on such places (fourteen, over the twenty seeds). L94 passed two cases of the kind
  (report seeds 109 and 110), so the place's three links are not the whole of it; not traced further
  (`docs/tech_debt.md`).
- seed 103 with the tie (the right key in hand), 101 and 110 without: a walk that did not stop on a token, as
  L93's one loss.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | episodes solved, 1 to 3 | tries, episodes 1 to 3 | right key fetched first, 1 to 3 | rule read back | questions failed |
|---|---|---|---|---|---|---|
| tied | 0 to 3 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 4.00 ± 0.58, 3.00 ± 0.00, 3.00 ± 0.00 | 0.50 ± 0.29, 1.00 ± 0.00, 1.00 ± 0.00 | 1.00 ± 0.00 | 0 of 72 |
| tied | 4 to 7 | 1.00 ± 0.00, 1.00 ± 0.00, 0.75 ± 0.25 | 4.50 ± 0.50, 3.00 ± 0.00, 3.00 ± 0.00 | 0.25 ± 0.25, 1.00 ± 0.00, 0.75 ± 0.25 | 1.00 ± 0.00 | 2 of 71 |
| no tie | 0 to 2 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 3.67 ± 0.67, 4.33 ± 0.67, 7.00 ± 0.00 | 0.67 ± 0.33, 0.33 ± 0.33, 0.00 ± 0.00 | 1.00 ± 0.00 | 5 of 69 |

(Mean ± standard error over the seeds. A try is the gate tried or a key fetched; three is the least: the gate
found shut, the key, the gate. In `no tie` the questions counted as failed are the ones the tie would pass: the
right key first.) In the first episode nothing is known and the right key comes first by the order shown. Over
the eight tuning seeds 23 episodes of 24 are solved; at the gate of a colour never seen the right key is fetched
first on the seven seeds where a key is fetched at all, in three tries. The episode lost (seed 5, the third) ends
before any key is called: see below.

The predictions, as first written:
- *A value never seen costs nothing more.* At the third gate, of a colour no thing had when the tie was written,
  the key of that colour is fetched first, in three tries: the tie holds no colour, it holds that the two agree.
- *Without the tie, the kind is not enough and the search grows with the keys.* KEY is called and the first key
  shown is fetched: right on about half the seeds at the second gate, never at the third, where the new key is
  the last shown: seven tries, the least a search in that order can take.
- *One opening writes it.* The tie is written at the first opening, when a key in hand agrees with the gate,
  whether it was the first key tried or the second (the one refused is in hand too, and does not agree).

## What was traced

- The first run wrote no tie: `any(token.door_shows[f])` reads token `f`'s traits, not trait `f` of every token (a
  token's index comes first). Written out over the tokens, the door's traits reach the bus.
- Seed 0, as it runs: the tie is written 250 ms into `compare`; at the second gate the question passes by GATE for
  about 500 ms and `must_agree` rises; 250 ms into the call the key of the other colour is `unfit` and leaves the
  candidates, 150 ms before one is taken. The call is held 700 ms for that (400 in `lib/kind_rules`).
- *The episode lost on seed 5* is the first walk of the third episode, to the gate shown just before: the wave
  seeded on the gate's place lights no other place, so no walk is made. That place holds three links in its first
  store (two moves, N and E, and `holds`, written when the gate was shown): 13 units stand on the layer; asked
  for N the address shows 17 units, for E 13, and no place is reached by either. It is the ceiling of three links
  a store (`docs/tech_debt.md`), met where the wave starts: a place passed through is gone round by the other
  side of the ring, the place the wave starts from is not. The map's, before anything this experiment adds takes
  part. As a law: a goal on a place whose two moves and whose thing share a store is not reached.
- `mine` is a name of the base (`lib/map_plan`): a thing's traits are `its_traits`.

## Limits

- Twelve report seeds, a short report; no Brian2.
- *A quarter of the third episodes are lost to the map* (above): the claim rests on which key is fetched first.
- *Any shared trait counts.* The tie does not say which trait: a key that shared another trait with the gate would
  agree as well. Here the kinds' traits are apart, and the colour is the one trait a gate and a key can share.
- *The relation is sameness, and only that.* "The key of another colour", or of the colour next to the gate's,
  would need another comparison than a trait lit on both sides.
- *The tie is one bit on the kind*, written when a thing in hand agrees with the door at an opening, by chance or
  not. It is a preference: with no key that agrees, the keys are tried as without it; so a tie written by chance
  costs nothing. A world where the colour does not matter was not run.
- *One door and one kind called at a time*: with the rules of L85 (a key and a card), each would be compared with
  the door in turn; not run.
- The ticks are the protocol's (`compare` after an opening; the call's length); the new gate and key are shown
  between episodes (L94).
- Seventeen tokens; ten traits, each a line of the world's input (L82 reads traits from pixels, with losses).
