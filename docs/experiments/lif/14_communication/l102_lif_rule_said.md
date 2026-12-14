# L102: a rule said, by one agent to another

`experiments/lif/14_communication/l102_rule_said/` (text form, on `lib/rule_told`; two agents of eighteen tokens, four kinds).

**State (2026-12-14): a short report on the first twelve report seeds (GPU, `results/l102_rule_said_gpu.txt`, rows in
`results/l102_rule_said_gpu.json`); not checked on Brian2.** Before it, four tuning seeds.

L101 read a sentence: three words write the link an opening writes. Here the sentence is produced. One agent finds two
rules by trying and says them; another, which was told nothing else, uses them in its first episode. It is the first
of five steps toward agents that communicate (`docs/roadmap.md`).

## The two agents

Two copies of one whole circuit in one network (`agents "a", "b"`), their synapses drawn apart, joined by a channel of
words alone (`channel`): a population for each name (what a thing looks like, eighteen of them) and one for `opened by`.
What fires in one's mouth excites the other's ear. Each has a world of its own, L93's: a ring round a centre, a gate on
the ring, a key on the centre behind a hatch, a card and a coin on the ring, laid out apart for each. The kinds are
shown to each in another order, so that a name does not mean the same token in the two: what is shared is what things
look like.

1. A lives one episode, the hatch shut, nothing known of what opens what. It finds both rules by trying.
2. A speaks until it has nothing left to say. B hears.
3. B lives its first episode.

## What the network does

- *What there is to say*: a kind on which a rule was written is marked (`has_rule`), and once told, told (`told_it`).
  At its turn the agent takes the first kind not told yet; when none is left it stays silent, and the conversation is
  over.
- *The words*: the token the network is on is read back as its object's pattern, and the one object that pattern is
  goes out. With the word `opened by` the agent puts itself the same question; the loop that answers it (L83) ends on
  the kind the rule names, and that name goes out.
- *Hearing*: a name drives the ear as its object would the eye, and finds its token by content; then L101's reading,
  unchanged.

The protocol gives the turns and the time of each word, not what is said nor in what order.

## Conditions

- `said`: as written.
- `not heard`: the channel cut. B lives as if alone, whatever A does, so A's life is left out.
- `passed on` (extra): the words alone, a short run: the world tells A both rules, A says them to B, B is asked them.

## Short report (report seeds 100 to 111, GPU)

| condition | episode solved, A, B | walks, A, B | times found shut, A, B | coins fetched, A, B | sentences said | B's answers, gate, hatch | questions failed |
|---|---|---|---|---|---|---|---|
| said | 1.00, 1.00 (± 0.00) | 8.00 ± 0.00, 6.00 ± 0.00 | 3.00 ± 0.00, 2.00 ± 0.00 | 1.00 ± 0.00, 0.00 ± 0.00 | 2.00 ± 0.00 | 1.00, 1.00 (± 0.00) | 0 of 276 |
| not heard | not run, 1.00 ± 0.00 | not run, 8.00 ± 0.00 | not run, 3.00 ± 0.00 | not run, 1.00 ± 0.00 | not run | 1.00, 1.00 (± 0.00) | 0 of 132 |

(Mean ± standard error over the twelve seeds.) On 12 seeds of 12 the listener's first episode takes six walks and no
useless thing, against eight walks and a coin for the speaker before it, and for the listener when it hears nothing.
The standard errors are zero because each seed gave the same counts: the world's order is fixed (the card last), so a
network that makes no error has one course to follow. They say that nothing failed, not that the measure is fine.

## Predictions

- *A message saves the trials it replaces, no more*: two walks, one time the way is found shut, one useless thing: what
  a sentence of the world saved in L101.
- *What is said can be understood by a network that codes it elsewhere*: the kinds stand for other tokens in the two,
  and only the look of a thing is shared.
- *The speaker says what it knows from its own links, at the speed of its own questions*: the second name comes when
  the question it asks itself is answered, so a rule slower to recall would be slower to say (not measured).

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

`passed on`, seeds 0 and 1: two sentences said each time, the eight names the right ones, and both rules answered right
by B, on its own tokens.

The whole episodes, seeds 0 to 3 (mean ± standard error over the seeds):

| condition | episode solved, A, B | walks, A, B | times found shut, A, B | coins fetched, A, B | sentences said | B's answers, gate, hatch | questions failed |
|---|---|---|---|---|---|---|---|
| said | 1.00, 1.00 (± 0.00) | 8.00 ± 0.00, 6.00 ± 0.00 | 3.00 ± 0.00, 2.00 ± 0.00 | 1.00 ± 0.00, 0.00 ± 0.00 | 2.00 ± 0.00 | 1.00, 1.00 (± 0.00) | 0 of 92 |
| not heard | not run, 1.00 ± 0.00 | not run, 8.00 ± 0.00 | not run, 3.00 ± 0.00 | not run, 1.00 ± 0.00 | not run | 1.00, 1.00 (± 0.00) | 0 of 44 |

B, which never saw a door open, lives its first episode in six walks, the fewest the chain can do; A needed eight, and
so does B when it hears nothing. What A paid for by trying, B does not pay again. It ran as first written.

## Limits

- Twelve report seeds, a short report; no Brian2.
- *The vocabulary is given*: a word is a population, the same for both, and a name is what the thing looks like.
- *One form of sentence, one relation*, and a rule of one kind: of a rule that names two (L85) the first would be said.
- *The turns and a word's time are the protocol's*, and the listener's tick for each name with them.
- *The listener believes what it hears* (L101's limit).
- *The agents do not meet*: each has its world, and speaks once. Cooperation is the next step.
