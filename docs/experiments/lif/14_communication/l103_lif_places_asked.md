# L103: knowledge split in two, a kind asked for and a place told

`experiments/lif/14_communication/l103_places_asked/` (text form, on `lib/spoken_names`; two agents of eighteen tokens).

**State (2026-12-15): a short report on the first twelve report seeds (GPU, `results/l103_places_asked_gpu.txt`,
rows in `results/l103_places_asked_gpu.json`); not checked on Brian2.** Before it, four tuning seeds.

The second of the five steps toward agents that communicate (`docs/roadmap.md`). In L102 one agent passed on what it
knew, all of it, at a turn the protocol set. Here neither can do the task alone, and what passes between them is what
one's own question lacks, when it lacks it.

## The world and the two agents

L93's world, one for both: a ring of eight places round a centre; a gate on the ring, the goal; a key on the centre,
behind a hatch on the only way there; a card and a coin on the ring. Both have been shown its places, and what a KEY, a
CARD, a GATE and a HATCH are like, in another order each, so that a name does not stand for the same token in the two.

- **B** has the goal (be at the gate), has seen the gate and the hatch, and is told what opens each (L101's
  sentences). It has seen no thing. It walks.
- **A** has seen the key, the card and the coin, each at its place. It knows of no door, no rule and no goal, and stays
  where it is: it only answers.

## What the network does

B's question ends where it lacks something (L83): on a kind sought, and no thing it knows answers the call. Until now the
kind was then given up (L87). While someone is there to ask (`company`), it is named aloud instead: the kind is made the
current token, and its name goes out (lib/spoken_names). A hears the name, which finds its own token of that kind, and
takes it as its own kind sought: its things are called, the first that answers is picked, its place asked, and the token
that question ends on is named in turn. B takes the place it hears as the current token, and the wave and the walk take
it there. What it finds it sees and sorts by its traits as any thing shown (L90); its next question finds the thing
known, and it is taken. Without an answer the kind is given up, as by an agent alone.

What is said is each time the token a question ended on. The protocol gives the turns (B asks, A answers) and a word's
time; not what is asked, nor when B asks, nor what A answers.

## Conditions

- `answered`: as written.
- `not heard`: the channel cut. Each agent is as it would be alone.
- `other names`: A has learnt the places under names that are not B's (each place under B's name for the next along the
  tour). The same words, as many spikes, as many exchanges; no shared meaning.

## Short report (report seeds 100 to 111, GPU)

| condition | solved | walks | times found shut | requests | kinds asked right | places told right | ms an exchange |
|---|---|---|---|---|---|---|---|
| answered | 0.83 ± 0.11 | 6.00 ± 0.00 | 2.00 ± 0.00 | 3.83 ± 0.17 | 1.00 ± 0.00 | 1.00 ± 0.00 | 4,423 ± 4 |
| not heard | 0.00 ± 0.00 | | | 1.00 ± 0.00 | 1.00 ± 0.00 | | |
| other names | 0.00 ± 0.00 | | | 2.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 4,419 ± 7 |

(Mean ± standard error over the twelve seeds; walks and times shut over the episodes solved.) Solved on 10 seeds of 12
with the channel, in six walks each time; on none without it, nor with other names. Every request named the kind the
door lacked and every answer the place of a thing of that kind (240 words). Lost, not traced: seed 106, a walk of the
library that did not stop on a token (the loss L93 met); seed 100, sent back to a place where nothing was found, the
hatch still shut (perhaps the look's timing, as seed 3 below).

## First runs (tuning seeds 0 to 3, GPU; `results/scratch`, not a report)

| condition | solved | walks | times found shut | requests | kinds asked right | places told right | ms an exchange |
|---|---|---|---|---|---|---|---|
| answered | 0.75 ± 0.25 | 6.00 ± 0.00 | 2.00 ± 0.00 | 4.50 ± 0.50 | 1.00 ± 0.00 | 1.00 ± 0.00 | 4,417 ± 6 |
| not heard | 0.00 ± 0.00 | | | 1.00 ± 0.00 | 1.00 ± 0.00 | | |
| other names | 0.00 ± 0.00 | | | 2.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 4,419 ± 12 |

(Mean ± standard error over the four seeds; walks and times shut over the episodes solved. "Places told right": the
place of a thing of the kind asked, under A's own name for it.) It ran as first written.

- With the channel, the episode is solved in six walks: to the gate (shut), towards the key (the hatch shut), to the
  card, through the hatch, to the key, to the gate. B asks four times: KEY, CARD, KEY, KEY. It does not keep an answer:
  the place of the key is asked again each time the key is needed and B has not seen it yet.
- Without it B names the kind it lacks, nobody answers, the kind is given up and no place is left to go to.
- With other names every exchange takes place and every word is the one expected, and B goes where it was told, finds
  nothing, and is sent there again.

**The loss, seed 3 (`answered`):** the key was seen at the centre and not sorted as a KEY. Its kind's traits came back
50 ms before the end of the tick that reads the kind (`decide`), too late, so no `is a` was written; the key then never
answered a call, and B was told its place again. A loss of the library's look (L81's timing), not of the exchange.

## Predictions

- *A request is made only for what the agent lacks, and only where its own search fails*: the number of requests is the
  number of times a kind is sought with no thing of it known, here 4 for 3 things needed.
- *An answer not kept is asked for again*: a place told is used once and not stored; a second need asks again (B asked
  for the key twice before it saw it).
- *An exchange takes as long as the two questions it joins*: 4.4 s from a request to a place taken in, about A's call
  and the question of its place, as in an agent alone.
- *The same words with no shared meaning are worth nothing*: every message passes, and the task fails as without them.

## Limits

- *The vocabulary is given* (L102's), and the turns and a word's time are the protocol's.
- *Roles are fixed*: B asks and walks, A answers and stays. A cannot ask.
- *A place told is not stored*, nor who told it.
- *The listener believes what it hears*: with other names B goes, finds nothing, and is sent back to the same place
  until the walks run out.
