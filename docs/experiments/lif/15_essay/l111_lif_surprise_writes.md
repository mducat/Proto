# L111: a rule written only by what was not predicted, and wiped by a prediction that fails

`experiments/lif/15_essay/l111_surprise_writes/` (text form, two steps, `1_blocked` and `2_refuted`, both on
`lib/surprise_write`, itself on `lib/rule_told`; eighteen tokens, four kinds, 322,180 neurons).

**State (2026-12-15): run on four to six tuning seeds (GPU), every condition of both steps; no report yet;
not checked on Brian2.**

The essay (§5.2, §2; claims C11 and C16) makes the residual of a prediction the only thing that drives learning: what
was predicted is not written again, and a prediction that fails changes what made it. From L83 to L101 the network
that reasons does neither. A rule is written at every opening, with the kinds of all that is in hand (L86: "the
revision only adds"), and a rule once written or told is believed (L101's limit; the roadmap's "a rule told that
experience contradicts"). Here the network's own prediction decides what is written.

## The world

`lib/rule_told`'s, with the hatch standing open so that it is never met: a ring of eight places round a centre, a
gate on the ring, a key on the centre, a card and a coin on the ring. Four kinds are shown with their traits (KEY,
CARD, GATE, HATCH), then the map and the things. Three episodes, the gate the goal of each. The protocol is the world:
it carries out what the network chose and says what is there.

## What the network does (`lib/surprise_write`)

- *The prediction.* A question about a door that ends with nothing lacking (L85) says that a door of this kind will
  open. The kind's token keeps it (`vouching`), until the goal is let go.
- *The opening predicted: nothing is written.* The write of the rule on the kind of the door that opened (`inducing`)
  is held back where that kind had vouched.
- *The prediction fails: the rule is wiped.* At a door seen shut the door's kind is read, as at an opening. Where that
  kind had vouched, the synapses of its link `opened by` are put back to 0 (`refuted`; the statement
  `links_b <~ port cleared by refuted`, new in the language). The next question finds no fact, and things are tried as
  when nothing is known.
- *What is credited.* At an opening that was not predicted the rule is written with the kinds of what is in hand,
  less what was already in hand when the door stayed shut (`refused`): what was there when it failed does not account
  for its opening.

The protocol paces the ticks (`whose` and `reckon` at a door seen shut, as `whose`, `consider` and `generalise` at an
opening). Whether anything is written or wiped is the network's, and the protocol reads it back (`wrote`, `given_up`).

## Step 1, `1_blocked`: a thing in hand at a predicted opening stays out of the rule

1. The gate's rule is found by trying: GATE `opened by` KEY.
2. As the key is taken the world puts the card in the agent's hand. The gate opens with both, as the rule predicted.
3. Nothing is handed. Is the card fetched?

Controls: `written at every opening` (the write no longer held back by the prediction: `lib/rule_told`'s way);
`together from the first` (the card comes with the key in episode 1, where nothing is predicted, and not in episode 2).
This is Kamin's blocking (1969): a cue added to one that already predicts the outcome gains nothing, and the same cue
is learned when it comes before anything is predicted.

## Step 2, `2_refuted`: a rule that predicts wrongly is wiped

- `told wrong`: a sentence first, a GATE is `opened by` a CARD; the gate opens to a key. The card is fetched, the gate
  stays shut, the rule is wiped, things are tried, the gate opens to the key, and the rule written names the key.
- `world changed`: nothing is told. The gate opens to a key in episode 1, and to a card only from episode 2 on.
- `... and believed`: the lesion of `refuted`. `nothing told`, `... and all credited` (extra).

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| step, condition | seeds | episodes solved, 1 to 3 | walks, 1 to 3 | rule wiped, 1 to 3 | rule written at the opening, 1 to 3 | cards fetched, 2 and 3 | gate's rule read |
|---|---|---|---|---|---|---|---|
| 1, blocked | 0 to 3 | 1.00, 1.00, 1.00 (± 0.00) | 4.00 ± 0.58, 3.00 ± 0.00, 3.00 ± 0.00 | | 1.00, 0.00, 0.00 (± 0.00) | 0.00, 0.00 (± 0.00) | 1.00 ± 0.00 |
| 1, written at every opening | 0 to 3 | 1.00, 1.00, 1.00 (± 0.00) | 4.00 ± 0.58, 3.00 ± 0.00, 4.00 ± 0.00 | | 1.00, 1.00, 1.00 (± 0.00) | 0.00, 1.00 (± 0.00) | 1.00 ± 0.00 |
| 1, together from the first | 0 to 3 | 1.00, 1.00, 1.00 (± 0.00) | 4.00 ± 0.58, 4.00 ± 0.00, 4.00 ± 0.00 | | 1.00, 0.00, 0.00 (± 0.00) | 1.00, 1.00 (± 0.00) | 1.00 ± 0.00 |
| 2, told wrong | 0 to 5 | 1.00, 1.00, 1.00 (± 0.00) | 6.00 ± 0.45, 3.00 ± 0.00, 3.00 ± 0.00 | 1.00, 0.00, 0.00 (± 0.00) | | 0.00, 0.00 (± 0.00) | KEY, 1.00 ± 0.00 |
| 2, world changed | 0 to 5 | 1.00, 1.00, 1.00 (± 0.00) | 4.00 ± 0.45, 7.00 ± 0.00, 3.00 ± 0.00 | 0.00, 1.00, 0.00 (± 0.00) | | 1.00, 1.00 (± 0.00) | CARD, 1.00 ± 0.00 |
| 2, told wrong and believed | 0, 1 | 0.00, 0.00, 0.00 (± 0.00) | none | 0.00, 0.00, 0.00 | | | none |
| 2, world changed and believed | 0, 1 | 1.00, 0.00, 0.00 (± 0.00) | 4.00 ± 1.00, none, none | 0.00, 0.00, 0.00 | | | none |
| 2, nothing told (extra) | 0, 1 | 1.00, 1.00, 1.00 (± 0.00) | 4.00 ± 1.00, 3.00 ± 0.00, 3.00 ± 0.00 | 0.00, 0.00, 0.00 | | 0.00, 0.00 (± 0.00) | KEY, 1.00 ± 0.00 |
| 2, told wrong and all credited (extra) | 0, 1 | 1.00, 1.00, 1.00 (± 0.00) | 6.00 ± 1.00, 4.00 ± 0.00, 4.00 ± 0.00 | 1.00, 0.00, 0.00 | | 1.00, 1.00 (± 0.00) | KEY, 1.00 ± 0.00 |
| 2, world changed and all credited (extra) | 0, 1 | 1.00, 1.00, 1.00 (± 0.00) | 4.00 ± 1.00, 7.00 ± 0.00, 4.00 ± 0.00 | 0.00, 1.00, 0.00 | | 1.00, 1.00 (± 0.00) | KEY where CARD is right |

(Mean ± standard error over the seeds.) No question failed in the main conditions, of 204 in step 1 and 234 in
step 2.

- *Step 1.* The card put in hand at the predicted opening of episode 2 is not fetched in episode 3 on 4 seeds of 4
  (three walks: the gate found shut, the key, the gate); with the write at every opening it is on 4 of 4 (four walks),
  as when it came with the key at the first opening (4 of 4). A rule is written at the first opening only when the
  prediction holds the write back, at all three without.
- *Step 2.* Told wrong, the rule is wiped in episode 1 on 6 seeds of 6, and episodes 2 and 3 take three walks with no
  card. When the world changes, the rule found in episode 1 is wiped in episode 2 (seven walks: the gate, the key, the
  gate, the coin, the gate, the card, the gate), and episode 3 takes three walks with the card and no key.

- *Step 2's controls.* A wrong rule that is believed loses every episode from the one that contradicts it (the
  question says nothing lacking again and again). With all that is in hand credited, the thing the wiped rule named
  comes back into the rule written at the opening: it is fetched in every later episode (four walks where three do).
  On seeds 0 and 1 the wrong sentence costs two walks over no sentence (6.00 against 4.00: the card, and the gate
  found shut with it).

The logic of every condition was first run on the logic simulator (`--lite`, never a result).

## To be stated as predictions once on report seeds

- *Blocking*: the card in hand at a predicted opening is not fetched afterwards; it is when the rule is written at
  every opening, and when it was there at the first, unpredicted, opening.
- *What a wrong rule costs over no rule*: two walks (the thing the rule names is fetched, and the gate tried with
  it), and nothing afterwards.
- *One failure is enough*: the link is written in one trial and wiped in one. A rule that is right most of the time
  would be lost at its first failure.

## Limits

- Tuning seeds only so far; no Brian2.
- *All or none.* The wipe puts every synapse of the link back to 0 at the first failed prediction; nothing is weakened
  by degrees. A world where a rule holds most of the time was not tried.
- *The whole second store of the kind's token is wiped*: here it holds the rule alone. A kind with another link in
  that store would lose it too.
- *A rule that names too little and one that is wrong are not told apart* (limit 27 of `docs/limits.md`): a gate that
  needs a key and a card (L85) would have its rule wiped where L86 completes it, and what was in hand at the failure
  would not be credited at the opening.
- *One door, and the hatch standing open*: the chain of two rules (L93, L101) was not run with the wipe.
- *What the protocol decides*: the ticks at a door seen shut and at an opening, and that the card is handed.
