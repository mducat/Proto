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
| tied | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 3.67 ± 0.28, 3.00 ± 0.00, 3.33 ± 0.33 | 1.00 ± 0.00, 0.92 ± 0.08 | 1.00 ± 0.00 | 1 of 215 |
| no tie | 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08 | 3.67 ± 0.28, 4.33 ± 0.28, 7.09 ± 0.09 | 0.33 ± 0.14, 0.00 ± 0.00 | 1.00 ± 0.00 | 21 of 276 |

(Mean ± standard error over the twelve seeds; tries over the episodes solved.) This is the second run on these
seeds: the first lost three third episodes of twelve with the tie and four without, to a defect of the protocol
found on tuning seed 5 and corrected ("What was traced"); its table is in the history of this file. The
predictions, on these seeds:

- *A value never seen costs nothing more*: at the third gate the key of the gate's colour is fetched first on
  eleven seeds of twelve, in three tries. At the second gate it is first on twelve of twelve.
- *Without the tie the search grows with the keys*: the right key is first on four seeds of twelve at the second
  gate (4.33 ± 0.28 tries) and on none at the third, 7.09 ± 0.09 tries on the eleven episodes solved.
- *One opening writes it*: the tie acts at the second gate on every seed, whether the first episode took three
  tries or five.

The two losses:
- seed 108 with the tie: the third gate opens after seven tries, the keys fetched in the order shown. The tie is
  held and is not what fails: the third gate was not sorted as a GATE when it was shown. GATE's traits came back
  150 to 200 ms into the look, the kind was resembled for the last 50 ms of `decide`, and the `is a` link was
  written for 150 ms after it, not whole; the question about that gate finds no kind, so no rule and no tie
  apply, and anything that can be taken is tried (L79). `lib/kinds`'s look, not this experiment's parts
  (`docs/tech_debt.md`).
- seed 110 without the tie: a walk that did not stop on a token (the third episode, its seventh walk), as L93's
  one loss; not traced.

## What was traced

- The first run wrote no tie: `any(token.door_shows[f])` reads token `f`'s traits, not trait `f` of every token (a
  token's index comes first). Written out over the tokens, the door's traits reach the bus.
- Seed 0, as it runs: the tie is written 250 ms into `compare`; at the second gate the question passes by GATE for
  about 500 ms and `must_agree` rises; 250 ms into the call the key of the other colour is `unfit` and leaves the
  candidates, 150 ms before one is taken. The call is held 700 ms for that (400 in `lib/kind_rules`).
- *The episode lost on tuning seed 5, and six third episodes of the first report*, were the protocol's. The second
  episode ends with the gate just opened in view (`compare`), and the third gate and key were shown next with that
  gate still the current token, its links lit on the layer every token writes from. The place that stores `holds`
  to the thing shown wrote with it three units of that gate's `is a` link (the read stops 100 ms after the write
  starts). In `lib/kind_rules` `is a` is kept in the first store under the key of the move E: the place then
  holds, read as its move E, four units of GATE's identity beside the place to the east. With N and E both in
  that store the address shows 17 units and the wave seeded there reads no move (seeds 5, 100, 106); with E alone
  a walk through the place does not stop on a token (seeds 101, 103, 110 of the first report). Corrected by
  letting the gate go before anything is shown (`forget_door`, `quiet`), as L94 does: tuning seed 5 then solves
  its three episodes, and the report above loses none of these. As a law: a token read while another writes
  hands it its links (L83 met it with a question left ended); a store's ceiling was not the cause.
- `mine` is a name of the base (`lib/map_plan`): a thing's traits are `its_traits`.

## Limits

- Twelve report seeds, a short report; no Brian2.
- The report seeds were run twice, the protocol corrected between (a defect found on a tuning seed).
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
