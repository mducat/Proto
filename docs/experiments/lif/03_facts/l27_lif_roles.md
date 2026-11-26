# Experiment L27: a fact held as roles (`l27_lif_roles.py`)

Step 3 of the roadmap, and the open point of experiment 21. In the rate model a bound fact such as `A+B` is a
conjunction with no roles, so "A acts on B" and "B acts on A" are one state, and the answer to a question
came from the order of presentation, not from the roles. Here a fact is held as roles in registers built
from the motifs of L20 and L22, and a question reads one role.

## The circuit (`motifs.role_register`)

- **A register per role** (agent, patient): an item per object (40 neurons), held by slow self-excitation
  (0.65 mV) and competing through an inhibitory population of the role's own (4 and 8 mV), as in L20's
  register. Each role holds one object. The two roles don't compete with each other, so the same object can
  fill both.
- **Writes gated by the role's cue.** Object k excites a write per role (`f_{role}_w{k}`, 10 mV), which a hold
  of its own inhibits (L22's gate by disinhibition); the role's cue silences the holds of its writes. A write
  excites its item (32 mV). An object seen without a cue is written nowhere.
- **Reads gated by the question.** Each item excites a read (`f_{role}_r{k}`, 10 mV), held the same way; the
  question for a role ("who?" for the agent, "on whom?" for the patient) releases that role's reads.
- **An answer**: a selector over the objects (`f_ans_{k}`, L20's), excited by the reads of every role
  (6 mV). The object held in the role asked wins.
- `clear` inhibits every item (15 mV) before each fact.

Four objects and every input are populations of 20 neurons driven from outside (25 mV, about 47 Hz).

## Trials

Each trial is one fact:
- clear (100 ms), rest (50);
- the first object with its role's cue (200), rest (100);
- the second with its cue (200), rest (100);
- an object the fact doesn't hold, with no cue (200), rest (100): a write must need its cue;
- the two questions, each 200 ms followed by 200 ms of rest, "who?" first on even trials and "on whom?" first
  on odd ones.

The facts are every ordered pair (agent, patient) of the 4 objects, the same object twice included (16),
each presented agent first and patient first: 32 facts and 64 answers per seed, in a fixed shuffled order.
An answer is the object whose answer population fires most over the last 150 ms of the question, if above
5 Hz.

Nothing is learned. Every fact is held the first time it is presented, so a combination never seen is held
like any other: the criterion of the roadmap that facts never seen be told apart is met by construction, not
tested against training.

## Conditions

| Condition | What changes |
|---|---|
| roles | as above |
| no role gates | each cue also releases the writes of the other role: an object is written into both roles, and the second one presented replaces the first in each |
| no write holds | the lesion of the writes' holds: an object seen is written into both roles, cue or not |
| no read gates | each question also releases the reads of the other role: both roles reach the answer |

## Measures

- **Right:** share of answers that give the object in the role asked.
- **Apart:** share of the 12 pairs of distinct objects A, B whose facts "A acts on B" and "B acts on A" are
  both answered right, to both questions and in both orders.
- **First, second:** right when the role asked was presented first, or second (distinct objects).
- **Same:** right for the facts whose two roles hold the same object.
- **Last:** share of the answers (distinct objects) that give the object presented last; 0.50 is what roles
  give, since each role comes last half the time.
- **Intruder:** share of the answers that give the object seen with no cue.
- **Decided:** share of answers whose winner fires above 5 Hz and at least twice the next.

## Results

20 seeds, with standard errors over seeds.

| Condition | Right | Apart | First | Second | Same | Last | Intruder | Decided |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| roles | 1.00 ± 0.00 | 0.98 ± 0.02 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.50 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 |
| no role gates | 0.63 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 |
| no write holds | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no read gates | 0.60 ± 0.01 | 0.00 ± 0.00 | 0.42 ± 0.01 | 0.52 ± 0.02 | 1.00 ± 0.00 | 0.55 ± 0.01 | 0.00 ± 0.00 | 0.78 ± 0.02 |

The run takes about 9 minutes (Brian2, Cython; see `docs/tools.md`).

## What it shows

- **The roles tell a fact from its reverse.** With the role register, "A acts on B" and "B acts on A" give
  different answers to both questions, whichever role is presented first (right 1.00 either way), and the
  same object can fill both roles. An answer gives the last object presented half the time, as often as each
  role comes last: it comes from the roles, not from the order. The object seen with no cue is never given.
  On one seed or so a few answers were wrong, enough to lose some pairs (apart 0.98 ± 0.02) while "right"
  still rounds to 1.00; which ones wasn't examined.
- **Each gate is needed.**
  - Without the role gates, each object is written into both roles and the second replaces the first: every
    answer is the object presented last (last 1.00). The roles answered right are those presented second; the
    facts with one object twice are still right, since both roles hold it. This is experiment 21's failure
    again: the order of presentation answers.
  - Without the holds on the writes, every object seen is written, the one seen with no cue last of all, and
    it is the answer to every question (intruder 1.00).
  - Without the read gates, both roles reach the answer and the selector breaks the tie by noise: fewer
    answers are decided (0.78), no pair is told apart, and right falls to about chance between the two
    objects held (0.60; the facts with one object twice stay right).
- **What this is and isn't.** It is the smallest test of the roadmap's step 3, passed with motifs tested
  before (registers, gates by disinhibition, a selector). It holds one fact at a time; the cues that say
  which role an object fills are given from outside, as the moves were in L21; and nothing is learned.

## Limits

- **One fact at a time.** A second fact replaces the first. Holding several facts ("A acts on B" and "C acts
  on A") needs each pair of roles bound to its fact, with a fact index or a register per fact, and a question
  that names one role's filler to get the other's ("whom did A act on?"). That is the binding problem proper,
  and it is the next step.
- **The roles come from cues given from outside.** Nothing in the network tells which object is the agent: in
  a sentence, a scene or a sequence, the cue would have to come from word order, from attention, or from what
  moves, and none of that is built.
- **No question by filler.** A question asks for a role; asking which role an object fills ("what did A do?"),
  or completing a fact from one filler, is not tested.
- **Settings by hand.** The writes' and reads' weights (10 mV) were raised from the gates' first setting
  (6 mV), at which the items didn't hold, on one seed; the others are L20's and L22's.
