# L111: a rule written only by what was not predicted, and wiped by a prediction that fails

`experiments/lif/15_essay/l111_surprise_writes/` (text form, two steps, `1_blocked` and `2_refuted`, both on
`lib/surprise_write`, itself on `lib/rule_told`; eighteen tokens, four kinds, 322,180 neurons).

**State (2026-12-15): written, and run on two tuning seeds for the main condition of each step (GPU); no report yet;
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

| step, condition | seeds | episodes solved, 1 to 3 | walks, 1 to 3 | rule wiped, 1 to 3 | rule written at the opening, 1 to 3 | cards fetched, 2 and 3 | gate's rule |
|---|---|---|---|---|---|---|---|
| 1, blocked | 0, 1 | 1.00, 1.00, 1.00 (± 0.00) | 4.00 ± 1.00, 3.00 ± 0.00, 3.00 ± 0.00 | | 1.00, 0.00, 0.00 (± 0.00) | 0.00, 0.00 (± 0.00) | 1.00 ± 0.00 |
| 2, told wrong | 0, 1 | 1.00, 1.00, 1.00 (± 0.00) | 6.00 ± 1.00, 3.00 ± 0.00, 3.00 ± 0.00 | 1.00, 0.00, 0.00 (± 0.00) | | 0.00, 0.00 (± 0.00) | 1.00 ± 0.00 |

(Mean ± standard error over the two seeds.) The logic of every condition was first run on the logic simulator
(`--lite`, never a result): the controls do there what is expected of them (the card fetched in the third episode with
the write at every opening and when it came together from the first; the episode lost when the wrong rule is
believed). The runs of the controls in spikes are under way.

## To be stated as predictions once on report seeds

- *Blocking*: the card in hand at a predicted opening is not fetched afterwards; it is when the rule is written at
  every opening, and when it was there at the first, unpredicted, opening.
- *What a wrong rule costs over no rule*: one walk (the thing the rule names is fetched before the gate is tried),
  and nothing afterwards.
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
