# L101: a rule told, with a rule found by trying

`experiments/lif/08_tokens/l101_rule_told/` (text form, on `lib/kind_rules`; eighteen tokens, four kinds).

**State (2026-12-14): a short report on the first twelve report seeds (GPU, `results/l101_rule_told_gpu.txt`, rows
in `results/l101_rule_told_gpu.json`); not checked on Brian2.** Before it, eight tuning seeds.

From L83 to L97 every rule is found by trying: a door opens, and what was in hand is written on its kind. Facts and
definitions have been told since L70, a rule on kinds never. Here one rule is found by trying and another is told in
three words, and an episode then needs both, one after the other, though they were never used together. An instruction
and an experience write the same link, in the same synapses, under the same key.

## The world

L93's: a ring of eight places round a centre; a gate on the ring, the goal of every episode; a key on the centre,
whose only way is shut by a hatch; a card and a coin on the ring. The gate opens to who holds a key; the hatch opens
to who holds a card, and keeps it. Four kinds are shown with their traits (KEY, CARD, GATE, HATCH), then the map, the
doors and the things. Three episodes:

1. The hatch stands open. The gate is found shut, things are tried, the gate opens to the key: its rule is written.
   The hatch is not met.
2. A sentence is said first: HATCH, `opened by`, CARD. The hatch is now shut.
3. The same again, nothing said.

The card is shown last: trying meets the coin first, so a rule not known costs its full price (see Limits).

## What the network does

Added to `lib/kind_rules` (a few lines of circuit):

- *The order of the words gives the roles.* A name heard finds its kind's token by content. Heard before the relation
  it is what the sentence is about; heard after (`relation_heard`) it is what it says.
- *The names are held where an opening's kinds are*: the first in the state that holds the kind of a door seen opening
  (`opening_kind`), the second in the one that holds the kinds in hand (`opened_with`). The tick that writes a rule
  after an opening (`generalise`) writes this one.

Nothing marks a rule as told. The question, the search for a thing of the kind, what is in hand and the chain (L93)
are unchanged.

## Controls

- `told`: as written.
- `not kept`: the sentence is said and its names find no role (`name_heard` cut): the hatch's rule is found by trying.
- `all told` (extra): the gate's rule is told too, before the first episode.
- `told first` (extra): the sentence about the hatch comes before the first episode and the hatch is shut from then on,
  so that the gate's rule is to be found by trying behind a hatch whose rule is known.
- `any kind in hand` (extra): the same, with L93's reading of `nothing lacking` (see What was traced).
- `no relation word` (extra): `opened by` is not heard in the sentence, so both names are what it is about.

## Short report (report seeds 100 to 111, GPU)

| condition | episodes solved, 1 to 3 | walks, episodes 1 to 3 | times found shut, 1 to 3 | coins fetched, 1 to 3 | gate's rule, hatch's rule | questions failed |
|---|---|---|---|---|---|---|
| told | 0.92 ± 0.08, 0.92 ± 0.08, 0.92 ± 0.08 | 3.55 ± 0.28, 6.00 ± 0.00, 6.00 ± 0.00 | 1.27 ± 0.14, 2.00 ± 0.00, 2.00 ± 0.00 | 0.27 ± 0.14, 0.00 ± 0.00, 0.00 ± 0.00 | 0.92 ± 0.08, 1.00 ± 0.00 | 4 of 337 |
| not kept | 0.92 ± 0.08, 1.00 ± 0.00, 1.00 ± 0.00 | 3.55 ± 0.28, 8.00 ± 0.00, 6.00 ± 0.00 | 1.27 ± 0.14, 3.00 ± 0.00, 2.00 ± 0.00 | 0.27 ± 0.14, 1.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 1 of 304 |

(Mean ± standard error over the twelve seeds; walks, times shut and coins over the episodes solved.) On these seeds:

- *A rule told serves at once, chained with one found by trying*: six walks and no coin in the episode after the
  sentence, on the 11 seeds of 12 where the gate's rule had been found, against eight walks and a coin on 12 of 12
  when the sentence is not kept. From the third episode on, six and six.
- *Being told leaves no trace in the answer*: the gate's kind (rule found) answers in 988 ± 13 ms, the hatch's (rule
  told) in 1,004 ± 7.
- *The loss, seed 106.* A walk of the first episode did not stop on a token, in both conditions, so the gate's rule was
  not found. With the sentence not kept the network then finds both rules by trying, in the second episode. With the
  hatch's rule told it does not: in the second and third episodes it fetches the card, then its sixteen walks run out
  with the card in hand. A rule told for one door while nothing is known of the other stops the search (below).

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | episodes solved, 1 to 3 | walks, episodes 1 to 3 | times found shut, 1 to 3 | coins fetched, 1 to 3 | gate's rule, hatch's rule | questions failed |
|---|---|---|---|---|---|---|---|
| told | 0 to 7 | 1.00, 1.00, 1.00 (± 0.00) | 3.75 ± 0.37, 6.00 ± 0.00, 6.00 ± 0.00 | 1.38 ± 0.18, 2.00 ± 0.00, 2.00 ± 0.00 | 0.38 ± 0.18, 0.00 ± 0.00, 0.00 ± 0.00 | 1.00, 1.00 (± 0.00) | 0 of 198 |
| not kept | 0 to 2 | 1.00, 1.00, 1.00 (± 0.00) | 4.33 ± 0.67, 8.00 ± 0.00, 6.33 ± 0.33 | 1.67 ± 0.33, 3.00 ± 0.00, 2.00 ± 0.00 | 0.67 ± 0.33, 1.00 ± 0.00, 0.00 ± 0.00 | 1.00, 1.00 (± 0.00) | 0 of 80 |
| all told | 0 to 1 | 1.00 ± 0.00, 1.00 ± 0.00, 0.50 ± 0.50 | 3.00 ± 0.00, 6.00 ± 0.00, 6.00 (one seed) | 1.00 ± 0.00, 2.00 ± 0.00, 2.00 (one seed) | 0.00, 0.00, 0.00 | 1.00, 1.00 (± 0.00) | 1 of 47 |
| no relation word | 0 to 1 | 1.00, 1.00, 1.00 (± 0.00) | 5.00 ± 0.00, 8.00 ± 0.00, 6.50 ± 0.50 | 2.00 ± 0.00, 3.00 ± 0.00, 2.00 ± 0.00 | 1.00, 1.00, 0.00 (± 0.00) | 1.00, 1.00 (± 0.00) | 0 of 55 |

(Mean ± standard error over the seeds; walks, times shut and coins over the episodes solved.) Asked at the end what
opens it, the gate (rule found) answers in 1,006 ± 11 ms and the hatch (rule told) in 1,000 ± 0 (`told`, read on a grid
of 50 ms).

## Predictions

- *A rule told serves at once, chained with one found by trying*: the second episode takes six walks, the fewest
  L93's chain can do, and no coin is fetched, though the hatch was never met.
- *A sentence is worth the trials it replaces, no more*: two walks and one time the way is found shut. From the third
  episode on nothing tells the network that was told from the one that tried.
- *Being told leaves no trace in the answer*: both kinds of rule are read by the same question in the same time. A
  network with a store of its own for instructions would show two.
- *A rule told does not save the walk to the shut door*: the gate and the hatch are each still found shut once an
  episode (L93's limit; L95's foresight is not here).
- *Without the relation word a sentence says nothing*: the names alone have no role, and the episode costs what it
  costs untold.

## What was traced

The circuit ran as first written. The first report (seed 106) then showed two faults of the library, corrected after
it (`OWN_RULE` and `STRAY_STEP` in `lib/kind_rules`, off for the experiments before this one):

- *A rule known for one door stopped the search for the other.* `Nothing lacking` fired when the question about a door
  reached no kind still to fetch while any kind was in hand for any door. With a card in hand for the hatch, the
  question about the gate, of which nothing was known, ended the same way: the agent went to the gate, found it shut,
  asked again. It now fires only where the link just read names a kind in hand. Reproduced on purpose by `told first`:
  before, 0 episodes of 6 (seeds 0 and 1); after, 23 of 24 (seeds 0 to 7), 6.75 ± 0.37 walks in the first.
- *A move made twice.* Where the map turns after several moves the same way, a few spikes left in the hold of the last
  move lit it again at the next ask: two moves were carried out and the walk was lost (seed 0, `told first`). In a
  guided walk a move the current token does not point to is now let go.

Walks lost since, 2 episodes of 48 on tuning seeds (`told` and `told first`), each traced to another cause of the
library: a link of the map that read as two tokens (seed 7), a token reached let go before it was copied (seed 5).
Not corrected. Not traced:

- `all told`, seed 0, third episode: a walk that did not stop on a token, holding the card (the loss L93 met on seed
  108; the library's walk, not the rule).
- `not kept` and `no relation word`, seed 1: seven walks in the third episode where six are enough.

## Limits

- Twelve report seeds, a short report; no Brian2.
- *The sentence is three words of one form*: a name, `opened by`, a name. The names are the kinds' objects, known
  beforehand; no other relation, no `and`, no negation, though the link can hold two kinds (L85) and a ban (L88).
- *The order things are shown in is chosen* (the card last): with the card before the coin, trying would find the
  hatch's rule at no extra cost, and the sentence would save nothing.
- *The hatch standing open in the first episode keeps the card out of the gate's rule*: a rule is written with all
  that is in hand (L86 corrects that, not used here).
- *What is told is believed*: a sentence that is wrong, or goes against a rule already found, was not tried. The write
  adds to the link; L86's revision should apply to a told rule as to another, which is to be shown.
- *What the protocol decides*: that a sentence is being told, the tick of each name, and the write at its end.
