# Experiment S18: the senses its acts need (`experiments/emergent/s18_what_acts_need/`)

**State (2027-01-02, 09:40 UTC): reported on fresh seeds (324 to 335), its seven bars met; on the GPU, half checked on Brian2.** On Brian2 two lives of the four planned are played and meet every criterion (below); the whole check comes before it is shown to a supervisor or written in the essay. On tuning seeds before it: step 1, the rule (eight lives, five bars met); step 2, an act tried to find out, in a circuit where the choice waits for that push (eight more); step 3, two, three and five useless senses, the last at a **second attempt**: in the first no unit was ever found for a situation, since the race that finds one never ends among 160 free units, and it is repaired, with circuits of 64 units or fewer unchanged to the bit; step 4, the pieces in one circuit (eight lives of eight, 514 ± 8 acts, 826 ± 30 without S17's fixed step). Step 5, each value a fifth more or a fifth less: twelve moves of twelve hold. The two lives of the report that fail are read on their spikes, and the first one's fault has a repair. The bars, the forecasts and the stop rules came before any life of each.

**In one paragraph.** With two senses that say nothing of what to do, the network that hears everything holds the order of its acts in no life of 12 by the 48th need, and from need 78 in 10 of 12 by the 96th. With the rule below it finds in three needs that they change nothing, stops hearing them, and holds the order from need 15 in 12 lives of 12, with half the acts. With five such senses it does so from need 17, with none from need 13: the time to learn hardly grows with what there is to leave aside. What the order takes does not grow at all: four units, one a step, where hearing everything takes 24. Nothing tells it which senses matter, and the reward has no part in it: unpaid, it finds them just as well, and learns no order. A coincidence can teach it a superstition (an act done only with the light on the side where it first worked), which stays in 4 lives of 12; when an act is tried where one sense alone has changed, none keeps that one, though one of the 12 keeps another.

In [S13](s13_steady_signal.md)'s world with two useless senses (which of three things is wanted; a side drawn by lot at each arrival) a situation is a full pattern of the senses, and each place is learned six times.
[S16](s16_ended_marks.md) and [S17](s17_one_sense_less.md) worked on what the copies teach each other. The copies themselves come from hearing senses that change nothing. They double with each such sense; in the fitted sketch the order is learned with one side in 82 needs, and with three sides never in 96, whatever is shared.

## The question

Can the network find by itself which senses to hear, from what its acts bring, and then learn the order as if the others were not there?

## The rule

> An act that works again although a sense has changed does not need that sense. A sense that no act needs is not heard.

It is Mill's method of agreement, and the rule by which programs learn an action's preconditions (the intersection of the states where it worked: [Stern and Juba 2017](https://arxiv.org/abs/1705.08961)), here held in synapses, one act apart from the other, while the order is being learned.

- **What "works" means is what the body feels of an act:** it arrived, it holds, the need is met. Not the reward, and not the worth of where it leads.
- **Each act keeps the senses as they were when it worked** (one-shot synapses from the senses, latched as the act was chosen, onto a small pool of its own for each sense). When it works again, for a quarter of a second each sense that is as it never was then is marked `odd`; after which the new senses are kept too.
- **Each act asks for every sense at first** (a synapse of 9 mV from a pool always on, a sense and an act each). `odd` wears that synapse to nothing. A sense is heard while one act at least still asks for it.
- **A sense not heard says so** (a line of its own), so that a situation found while it was heard no longer answers: found again, with fresh wants and a fresh worth. Everything else is S13's circuit; without the rule (`recruited`) it is so to the bit (0d1651721805).

*Given, and not found:* that the senses come as five separate things; the three feelings of success; the rule. *Assumed by the rule:* that a sense which changes nothing of what the acts bring changes nothing of what is worth doing. That is true of this world and not of any: were one order right for one thing wanted and another order for another, the network would make itself deaf to the very sense that tells them apart. Only the reward could say so, and it is not asked here.

46,820 neurons a life (28,740 as written): 64 units for the situations, since those of each hearing are found anew, and some 4,000 cells for the rule.

## The sketch (`sketch.py`: S17's fitted one, wants and worths as numbers, no spikes; 160 lives a line, 96 paid needs; the thing wanted is useless in all)

| | Six in a row by need 48 | first from need | Order at the end | Last 24 in four acts | Needs met | Acts | Units found (most) | Hears the three it needs alone, from need | Lives that go on hearing another (the act that asks) |
|---|---|---|---|---|---|---|---|---|---|
| **As written: 1 side, every sense heard** | 0.00 ± 0.00 | 82 ± 1 | 0.07 ± 0.02 | 7.4 ± 0.3 | 88.5 ± 0.2 | 2103 ± 13 | 36 (36) | - | all |
| the same with the step | 0.00 ± 0.00 | 75 ± 1 | 0.11 ± 0.02 | 8.4 ± 0.3 | 94.4 ± 0.1 | 1294 ± 6 | 36 (36) | - | all |
| **1 side, the senses its acts need** | 0.85 ± 0.03 | 24 ± 1 | 0.65 ± 0.04 | 16.2 ± 0.5 | 93.1 ± 0.1 | 978 ± 13 | 37 (54) | 4.4 ± 0.2 | 0.21 ± 0.03 (use) |
| the same with the step | 0.86 ± 0.03 | 20 ± 1 | 0.70 ± 0.04 | 16.8 ± 0.5 | 95.0 ± 0.1 | 739 ± 10 | 36 (50) | 3.7 ± 0.1 | 0.23 ± 0.03 (use) |
| 4 needs of play first | 0.93 ± 0.02 | 19 ± 1 | 0.74 ± 0.03 | 17.9 ± 0.4 | 94.0 ± 0.1 | 827 ± 10 | 37 (51) | 4.4 ± 0.1 | 0.12 ± 0.03 (use) |
| 8 needs of play first | 0.98 ± 0.01 | 15 ± 0 | 0.86 ± 0.03 | 19.8 ± 0.3 | 94.2 ± 0.1 | 773 ± 9 | 38 (53) | 4.8 ± 0.2 | 0.03 ± 0.01 (use) |
| 12 needs of play first | 0.99 ± 0.01 | 14 ± 0 | 0.92 ± 0.02 | 20.4 ± 0.3 | 94.7 ± 0.1 | 695 ± 8 | 38 (53) | 5.0 ± 0.2 | 0.00 ± 0.00 |
| 8 needs of play first, and the step | 0.99 ± 0.01 | 12 ± 0 | 0.93 ± 0.02 | 20.8 ± 0.2 | 95.8 ± 0.0 | 541 ± 4 | 37 (50) | 4.1 ± 0.1 | 0.01 ± 0.01 (use) |
| 2 sides, the senses its acts need | 0.84 ± 0.03 | 24 ± 1 | 0.61 ± 0.04 | 15.9 ± 0.5 | 92.4 ± 0.2 | 1057 ± 16 | 59 (101) | 5.8 ± 0.2 | 0.26 ± 0.03 (use) |
| 4 sides, the senses its acts need | 0.81 ± 0.03 | 25 ± 1 | 0.54 ± 0.04 | 15.0 ± 0.5 | 92.3 ± 0.2 | 1104 ± 20 | 109 (211) | 6.8 ± 0.2 | 0.27 ± 0.04 (take, use) |
| 8 sides, the senses its acts need | 0.83 ± 0.03 | 26 ± 1 | 0.61 ± 0.04 | 15.6 ± 0.5 | 91.6 ± 0.2 | 1165 ± 18 | 172 (327) | 8.2 ± 0.3 | 0.26 ± 0.03 (use) |
| 16 sides, the senses its acts need | 0.79 ± 0.03 | 29 ± 1 | 0.60 ± 0.04 | 15.4 ± 0.5 | 91.0 ± 0.2 | 1232 ± 19 | 227 (477) | 10.2 ± 0.3 | 0.28 ± 0.04 (use) |
| 32 sides, the senses its acts need | 0.71 ± 0.04 | 30 ± 1 | 0.45 ± 0.04 | 13.4 ± 0.6 | 90.6 ± 0.2 | 1290 ± 20 | 251 (500) | 10.6 ± 0.3 | 0.36 ± 0.04 (use) |
| 3 sides, every sense heard | 0.00 ± 0.00 | - | 0.00 ± 0.00 | 0.2 ± 0.0 | 78.7 ± 0.3 | 3394 ± 14 | 143 (144) | - | all |
| 1 side, situations found before still answer | 0.21 ± 0.03 | 60 ± 1 | 0.56 ± 0.04 | 16.1 ± 0.5 | 90.2 ± 0.3 | 1678 ± 29 | 26 (36) | 5.0 ± 0.3 | 0.29 ± 0.04 (use) |
| 1 side, nothing heard at first | 0.91 ± 0.02 | 20 ± 1 | 0.73 ± 0.04 | 16.7 ± 0.5 | 93.6 ± 0.1 | 932 ± 12 | 26 (70) | 3.8 ± 0.2 | 0.12 ± 0.03 (use) |
| 1 side, 1 act in 100 misjudged | 0.53 ± 0.04 | 22 ± 1 | 0.40 ± 0.04 | 10.1 ± 0.8 | 72.7 ± 2.2 | 2654 ± 160 | 38 (58) | 4.3 ± 0.3 | 0.06 ± 0.02 (use) |

Three things to expect of the lives, then:

1. **The time to learn hardly grows with the number of useless senses.** Each time an act works, half of the sides happen to have changed since it worked first, so the time to sort them grows as the logarithm of their number: the needed three are heard alone from need 4.4 ± 0.2, 5.8, 6.8, 8.2, 10.2 and 10.6 with 1, 2, 4, 8, 16 and 32 sides, some 1.3 needs more each time they double; and the order first holds from need 24 to 30. As written, the patterns themselves double each time: from need 82 with one side, never with three.
2. **A superstition in one life of five** (0.21 ± 0.03 with one side, 0.26 to 0.36 with more), and nearly always the same: `use`, the act the reward pays, goes on asking for the side. It worked once with the light on one side; then the network, back at the store with the light on the other, has already learned to go and come back until the side is right. So `use` never meets the other side, and nothing can show that it does not matter. Such a life keeps its ritual to the end, one `back` too many a need on average (1.00 ± 0.04 over the second half, 0.13 ± 0.07 in the others): the order at need 96 in 0.06 ± 0.04 of them, for 0.80 ± 0.04 of the others.
3. **Play before pay prevents it.** If the first 8 needs bring no reward, the superstition is found in 0.03 ± 0.01 of the lives (0.21 ± 0.03 without), none after 12, and the order is held from the 15th paid need instead of the 24th. What the reward does too early is to stop the trying. (The play has its price: some 370 acts.)

One weakness, for later: a sense is given up for good. A success misjudged once in a hundred acts and a needed one is lost (six in a row by need 48 in 0.53 of the lives for 0.85); here the world says without error what an act brought. And were the world to change, the network would be deaf to what now matters ("The next question", below).

## The checks on spikes, before any life (Brian2)

- *The rule's part alone*, on acts, places and sides drawn by lot (2 seeds of 40 acts, 43 that worked): after each act the twenty demands are as the rule says, 1,600 readings and none wrong. Given up, 0.00 mV is left of 9; kept, 8.96 at the least. The senses are compared for 225 to 258 ms; `odd` sends some 65 spikes a cell for a sense that has changed, none for the others.
- *Step 2's part*, the same way (40 acts drawn, 10 written for tries that fail): pushed 14 times, at 201 to 229 Hz, just where the rule says, 0.0 Hz elsewhere; the three tries that failed are not pushed again.
- *A sense no longer heard* (2 seeds): its lines go out, its "not heard" line comes on (262 to 331 Hz), the unit that stood for the place no longer answers; a new one is found, and it answers whichever side the light is on.
- *The whole circuit, two short lives of 60 s* (one useless sense, short ways; 42 acts without the push, 41 with it; no need met yet in either): in both, `go` and `back` give up the four senses, each the first time it works with that one changed, once two of them together (52 to 76 spikes of `odd` a cell in the comparison, which lasts 174 to 348 ms here; 0.1 or less in all the rest of the life). With the push, one act or more is pushed at 7 choices, and one of them is chosen 7 times of 7. The choices open in 160 to 360 ms, as before, but for one of 83 (880 ms).
  Not seen in so short a life: a sense given up by all four acts.

What the checks changed: the comparison's timer, driven by a latch, ended it 20 ms after it began, and nothing was ever given up; it is paced now, as the act's own waits are.

## The runs, the bars, the forecast

Two useless senses, 96 needs, tuning seeds 0 to 7, the GPU. `heard`: seeds 0 to 3, then 4 to 7 if the stop rule lets. The lesion is S13's circuit as written, whose lives are kept (seeds 0 to 7, the same worlds); S17's step alone stands beside it. Then `heard unpaid`, 2 lives of 48 needs, and `heard play` (8 needs unpaid, then 96), seeds 0 to 3.

| `heard`, 8 lives | As written | The step alone (S17) | Foretold | Bar |
|---|---|---|---|---|
| 1. Six needs in a row, in 4.5 acts or fewer on average, by need 48 | 0 of 8 | 0 of 8 | 7 of 8, from need 18 to 25 | 6 or more |
| 2. The same at need 96 | 1 of 8 | 4 of 8 | 5 or 6 | 5 or more |
| 3. The three senses the acts need, still heard at the end | (all are) | (all are) | 8 of 8 | 8 of 8 |
| 4. The two useless ones no longer heard by need 10 | none | none | 6 of 8 | 5 or more |
| 5. Needs met; acts | 88.4 ± 1.1; 2,007 ± 72 | 95.5 ± 0.3; 1,006 ± 38 | 93; 850 to 1,100 | 92 or more; 1,300 or fewer |
| 6. No reward (`heard unpaid`): wants and worths written by pay; the useless senses | none; heard | | none; no longer heard | none |

**Foretold and with no bar:** in the 1 to 3 lives of 8 where a useless sense goes on being heard, it is the side, and `use` is the act that asks for it; there the ritual is seen, about one `back` a need at the store with the thing in hand, over the second half (0.71 ± 0.07 as written), and little of it in the others.
`heard play`: six in a row by the 48th paid need in 4 lives of 4, no superstition. Four lives against four can't show that play prevents it (one life of five against none): that would take some 24 lives a side.

*Forecast against us:* `use` works once a need at the most, so the last sense to go waits for it. If the useless senses leave later than need 10, look at how many needs were met by then. If a needed sense is lost, look for stray spikes in `odd`.

**Stop rule, after seeds 0 to 3 of `heard`:** six in a row by need 48 in fewer than 2 lives, or a needed sense lost in 2 or more, or a useless one still heard at need 96 in 3 or more: refuted, and written so. After 8 lives, fewer than four of bars 1 to 5: the same. No value changes once a life is read. (Were the lives like the sketch's, four of them would be stopped wrongly in 1 case of 100, eight in 8.)
If it is refuted, the work on the false signal and what it led to (S13, S16 to S18) closes there: limits, status table, and the next question written, without another variant.

## The lives (`heard`, seeds 0 to 7; `results/s18_1_heard_a_gpu.*`, `_b_`; read by `bars.py`, `ritual.py`)

![Acts a need along the life, and the acts that still ask for each sense](s18_what_acts_need.png)

| 8 lives, 96 needs | Bar | Read | |
|---|---|---|---|
| 1. Six in a row by need 48 | 6 or more | **7 of 8**, from need 31, 16, 17, none, 16, 20, 16, 19 | passes |
| 2. The same at need 96 | 5 or more | **6 of 8** | passes |
| 3. The three senses the acts need, still heard at the end | 8 of 8 | **8 of 8** (but see "Two demands lost by mistake") | passes |
| 4. The two useless ones no longer heard by need 10 | 5 or more | **6 of 8**, from need 2 to 7 | passes |
| 5. Needs met; acts | 92 or more; 1,300 or fewer | **94.5 ± 0.6; 868 ± 72** | passes |
| 6. No reward | none | not run yet | |

| Seed by seed (mean of the eight differences) | Against S13's circuit, every sense heard | Against the same with S17's step |
|---|---|---|
| Acts | 1,139 ± 85 fewer (of 2,007) | 139 ± 65 fewer (of 1,006) |
| Needs met | 6.1 ± 0.8 more | 1.0 ± 0.5 fewer |
| The last 24 needs in their four acts | 11.0 ± 3.4 more (20.2 ± 2.6 for 9.2) | 5.1 ± 2.1 more (15.1) |
| Choices at the store with nothing in hand | 528 ± 51 fewer (214 ± 31 for 742) | 122 ± 29 fewer (336) |

**The lives are of two kinds.**

- **Six find both useless senses out** (seeds 1, 2, 4 to 7). They hold the order from need 17.3 ± 0.7 to the end; from the 25th need to the 96th all 432 needs are met in exactly four acts; a life takes 763 ± 25 acts. In a world that has no useless sense, the same circuit holds the order from need 15.2 ± 0.9, in 697 ± 22 acts (S13's report, 12 other lives; its page counts the needs from 0 and says 14.2). So two useless senses cost some two needs, where hearing them costs the order.
- **Two keep a superstition** (seeds 0 and 3): `use` goes on asking for the side, and nothing else does. At the store with the thing in hand they choose `use` 95 and 93 times with the light on one side, never with it on the other, where they go `back`, 93 and 108 times: 1.12 and 1.33 a need over the second half, to the end, for none in the six others. It costs them the order (five acts a need instead of four, and more early on: 1,132 and 1,232 acts).

"Which thing is wanted" is no longer heard from need 2 to 4 in all eight.

*What had been written after the first four lives, before the rows of the other four (7925311):*

| Foretold for seeds 4 to 7 | Read |
|---|---|
| One or two superstitions | **None: missed.** Two of eight in all, where the sketch said 0.21 ± 0.03 |
| The lives without one hold the order from need 13 to 21, in 640 to 820 acts | From need 16, 20, 16, 19; 715, 881, 736, 756 acts (seed 5 is out of the range, by 61: it lost four needs) |
| Those with one keep their ritual | None to read |

### Two demands lost by mistake (seeds 4 and 5)

The rule, replayed on the acts of the lives, foretells every reading of the demands in six lives (two readings in seed 2 come one success late). In seeds 4 and 5 it doesn't: in one need of each (the 21st, the 63rd), a need met in its four right acts, `take` gives up `in hand` and `use` gives up `at the store`, which they do need. Nothing went unheard, since for each sense the other act still asks for it; but from then on each hangs on one act only.

- **What the rows show:** that need's `use` was chosen on the unit that stands for "on the way, the thing in hand", on which one other choice at most is made in the whole life; and between the two readings around that need two of its wants moved that had never moved before, `take` and `use`.
- **What happened, seen on spikes** (that need of seed 4 replayed on the GPU with its spikes recorded: `moment.py`, `results/s18_moment_heard_s4.txt`): `back`'s pause lit 20 ms before the body set off. The act was over while the body walked, and the network chose again on the way: `take`, whose effector fired and which nothing answered. The arrival passed for `take`'s success, and was not felt as the store, since `back` was no longer wanted. `use` then worked "nowhere".
- **Why the pause came first:** the race that S08 had traced ([its page](s08_found_situations.md), "The pause can come before the body sets off"), with another cause for the delay. The world reads what is wanted on the cells that hold it. They light in a burst, fall silent for some 50 ms, then hold at some 65 Hz, hardly over the 50 that the reading asks for. This time the burst was weak, and the world saw the want 200 ms late: the body set off 270 ms after the act, for 50 to 100 ms in the four other walks replayed. With a body that sets off in time there is no race (a small bench of an act's stages alone, Brian2, 3 seeds: 600 walks of a second, none ends on the way).
- **How often:** 3 needs of 768 (seed 4 makes the mistake again at need 94). S13's circuit makes it too (12 of its 3,797 walks back) and loses nothing by it: there it is one choice made in the wrong place. Here what it takes is gone for good.
- **What it can't do:** make a needed sense go unheard by itself. On the way back the hand is full and the thing is far, as when `use` works, and the store is far, as when `take` does: made again, the same mistake takes nothing more, and at need 94 it took nothing.
- *For another reason*, and as the rule says: `take` gives up `at the thing` in seeds 0, 3, 5 and 7, in the need that follows a lost one. The body is left where it was while its senses are cleared, so that `take` works with nothing felt there: a fault of this world, S13's bench's too. No sense is lost by it: `use` never works at the thing, and goes on asking.

**As a law:** what is given up on one success is as safe as the worst of the successes. One need mistaken in some 250, and two lives of eight lose demands their acts need; what keeps the senses heard is that two acts ask for each.

## Step 2: an act tried to find out (`heard curious`; to run only if the lives above pass)

**The question.** A superstition is a belief that nothing tests. Does it go once the network tests it?

**The rule.** Where one sense only, of those an act still asks for, is as it never was when the act worked, trying the act tells something whatever comes of it. It works, and the sense is given up (step 1's rule). Nothing comes of it, and no other sense can be to blame: the act needs that one, and this is kept. There, until it has been tried so once, the act is favoured by 4 mV (twice a fresh want).
It is the control of variables, one thing changed at a time, with no list of what to test: the act's own record says it, and once nothing is left to test the push is silent. 50,800 neurons, 4,000 of them for this.

**The world that provokes it.** One life of five is too rare for eight lives to tell. So a coincidence is played: for the first 12 needs the side at the store is always the same, then drawn by lot as ever. By then `use` has been paid some ten times with the light on the left.

| | Six in a row by need 48 | first from need | Order at the end | Last 24 in four acts | Needs met | Acts | Units found (most) | Hears the three it needs alone, from need | Lives that go on hearing another (the act that asks) | Acts where one sense only told something, those that worked, the last at need |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 side, no push | 0.85 ± 0.03 | 24 ± 1 | 0.65 ± 0.04 | 16.2 ± 0.5 | 93.1 ± 0.1 | 978 ± 13 | 37 (54) | 4.4 ± 0.2 | 0.21 ± 0.03 (use) | 9.9 ± 0.2, 6.9 ± 0.2, 6.5 ± 0.2 |
| 1 side, a push of 2 mV | 1.00 ± 0.00 | 19 ± 0 | 0.84 ± 0.03 | 19.1 ± 0.3 | 94.0 ± 0.1 | 852 ± 7 | 37 (49) | 3.8 ± 0.1 | 0.00 ± 0.00 | 13.3 ± 0.1, 10.3 ± 0.1, 4.5 ± 0.1 |
| **1 side, a push of 4 mV** | 0.99 ± 0.01 | 19 ± 0 | 0.80 ± 0.03 | 18.8 ± 0.3 | 94.1 ± 0.1 | 851 ± 7 | 37 (51) | 3.7 ± 0.1 | 0.00 ± 0.00 | 13.4 ± 0.1, 10.4 ± 0.1, 4.3 ± 0.1 |
| 4 sides, 4 mV | 0.99 ± 0.01 | 21 ± 0 | 0.69 ± 0.04 | 17.4 ± 0.4 | 93.5 ± 0.1 | 944 ± 9 | 100 (170) | 6.1 ± 0.1 | 0.00 ± 0.00 | 15.2 ± 0.2, 12.2 ± 0.2, 6.4 ± 0.1 |
| 32 sides, 4 mV | 0.99 ± 0.01 | 25 ± 0 | 0.67 ± 0.04 | 17.8 ± 0.4 | 92.3 ± 0.2 | 1096 ± 11 | 239 (525) | 10.2 ± 0.2 | 0.00 ± 0.00 | 16.1 ± 0.2, 13.1 ± 0.2, 10.3 ± 0.2 |
| 1 side, 4 mV and the step | 0.99 ± 0.01 | 16 ± 0 | 0.91 ± 0.02 | 20.2 ± 0.3 | 95.5 ± 0.1 | 645 ± 6 | 36 (52) | 3.6 ± 0.1 | 0.00 ± 0.00 | 13.5 ± 0.1, 10.5 ± 0.1, 4.3 ± 0.1 |
| 1 side, 4 mV, 1 act in 100 misjudged | 0.63 ± 0.04 | 20 ± 1 | 0.50 ± 0.04 | 11.6 ± 0.8 | 77.0 ± 2.1 | 2308 ± 156 | 38 (56) | 3.7 ± 0.1 | 0.01 ± 0.01 (use) | 13.9 ± 0.1, 9.9 ± 0.1, 12.2 ± 1.3 |
| **the side at the store the same for 12 needs, no push** | 0.46 ± 0.04 | 40 ± 1 | 0.22 ± 0.03 | 9.2 ± 0.5 | 92.8 ± 0.1 | 1142 ± 9 | 34 (47) | 13.9 ± 0.2 | 0.77 ± 0.03 (use) | 10.1 ± 0.1, 7.1 ± 0.1, 8.2 ± 0.3 |
| **the side at the store the same for 12 needs, 4 mV** | 1.00 ± 0.00 | 29 ± 0 | 0.71 ± 0.04 | 18.7 ± 0.3 | 92.0 ± 0.1 | 1158 ± 8 | 37 (48) | 14.0 ± 0.1 | 0.00 ± 0.00 | 13.2 ± 0.1, 10.2 ± 0.1, 14.0 ± 0.1 |

(160 lives a line, as above. The push hardly matters: 1 to 6 mV give the same but for 0.03 ± 0.01 of superstitions left at 1 mV. After a coincidence of 4 needs the ritual stays in 0.54 ± 0.04 of the lives, after 24 in 0.74 ± 0.03, and with the push in none.)

What it foretells:

1. **The experiments come early, then stop.** Some 13 acts a life, 10 that work and 3 that fail, the same three in every life (`take` with nothing there, `take` with the thing in hand, `use` with nothing in hand); the last at need 4.3 ± 0.1. Chance alone brings most of them too, 9.9 ± 0.2 and the last at need 6.5 ± 0.2: what it leaves out is the one that matters.
2. **A coincidence of 12 needs leaves a ritual in 0.77 ± 0.03 of the lives without the push, in none of 160 with it.** One act ends it, the last of the experiments in every life: when the light is on the other side for the first time with the thing in hand, at need 14.0 ± 0.1, `use` is tried all the same.
3. The number of experiments hardly grows with the number of useless senses (16.1 ± 0.2 with 32 sides): at each act that works, chance tests half of the sides at once.

| 12 needs of coincidence then 48, 8 lives a side (seeds 0 to 7) | Foretold | Bar |
|---|---|---|
| 1. `heard`: a useless sense still asked for at the end | 6 of 8 (3 to 8), by `use`, the side | 3 or more: there is something to cure |
| 2. `heard curious`: the same | 0 of 8 | 1 or fewer |
| 3. `heard curious`: six needs in a row by need 48 | 8 of 8 (`heard`: 2 to 6) | 7 or more |
| 4. `heard curious`: the last act where one sense only tells something | need 13 to 16 | in 7 of 8 |
| 5. `back` at the store with the thing in hand, a need, over the second half | 1.0 in the lives with the ritual, under 0.1 in the others | none |

**Stop rule, after seeds 0 to 3 of each:** a useless sense still asked for in 2 lives or more with the push, or in none without it: stopped, and written so.

### Why one life of the first four keeps its ritual with the push (written before seeds 4 to 7 were read)

Seeds 0 to 3 of each: the ritual stays in 3 lives without the push, in 1 with it (seed 3). The need that should have ended it, its 14th, was replayed on its spikes (`moment.py`, `results/s18_moment_curious_coincidence_s3.txt`).

- **What is seen.** The light is on the right for the first time. The rule does its part: one sense only is as `use` never knew it, and `use` is pushed. But the push comes once the choice has begun: the four wants set off together 100 ms after it opens, and it takes 160 to 170 ms to hold the senses against what each act knows. In between, `back` had got ahead by chance, and it won.
- **Why it stays.** `back` was paid at once for what came of it (the light fell on the left): from 2 to 8 mV, the ceiling, by need 18, where `use` has 6 with its push. It won the 52 other times that `use` could have been tried there.
- **What a late push is worth** (`push_alone/`: the choice and its push alone, statement for statement, Brian2; `use` pushed by 4 mV, `back` paid a little before; choices won by `use`):

| `back` is ahead by | 0 mV | 0.5 mV | 1 mV | 2 mV | 3 mV |
|---|---|---|---|---|---|
| The push as run, 60 ms after the start | 125 of 125 | 46 of 50 | 5 of 25 | | |
| The choice waits for what the push comes from | 30 of 30 | | | 30 of 30 | 30 of 30 |

**As a law:** *a test is made only if it is thought of before the choice begins, and only if it outbids the habit.* Sixty milliseconds late, a push of 4 mV is worth less than 1.

**Foretold from this for seeds 4 to 7** (the sketch, its push winning as often as the bench says): with the push the ritual stays in 0.21 ± 0.03 of the lives, in none if the act just made is not favoured (the sketch has it by 0.8 mV, as fitted on S17's lives); so in none or one of the four. Bar 2 allows no more, and bar 3 would fail with it.

### The lives with the push, all eight (`heard curious coincidence`, seeds 0 to 7; `results/s18_2_curious_coincidence_a_gpu.*`, `_b_`)

| 12 needs of coincidence then 48 | Bar | Read | |
|---|---|---|---|
| 1. Without the push, a useless sense still asked for at the end | 3 or more of 8 | **3 of the first 4** (seeds 0, 2, 3) | passes; four more lives to come |
| 2. With it | 1 or fewer | **1 of 8** (seed 3) | passes, with nothing to spare |
| 3. With it, six needs in a row by need 48 | 7 or more | **7 of 8**, from need 28.9 ± 0.9 | passes, with nothing to spare |
| 4. With it, the last act where one sense only tells something | need 13 to 16 in 7 of 8 | **5 of 8**: 16, 13, 15, 5, 14, 15, 21, 18 | missed |
| 5. `back` at the store with the thing in hand, a need, over the second half | none | 1.47 in the life with the ritual; 0.00 to 0.03 in the seven others | |

- **Seeds 4 to 7 are as foretold:** no ritual in any. The late push won 55 times of 55 there; 107 of 108 over the eight lives, up to seed 3's miss and with it.
- **In the seven lives without it the side goes at need 13 to 16**, by the one act foretold: `use` tried with the light on the right for the first time. All seven end with the order; the last 24 needs in their four acts in 23.9 ± 0.1 (4 in the life with the ritual).
- **Bar 4 misses by this world's fault,** not by the rule. In seeds 6 and 7 a need is given up with the body at the thing, its senses are cleared, and `take` works with nothing felt there. `take` gives up `at the thing`, and the thing is then in hand "nowhere", a place that no other life sees: there something is left to try, and it is tried, the last at needs 21 and 18.
- **The mistake of step 1 comes again in one life** (seed 4, need 42): `use` chosen on the way back, the arrival taken for its success; it gives up `at the store` for good. The order holds.

### The same with the two races taken out (`heard curious patient`; written before its lives)

`patient` changes two things, and nothing in the circuits above (their fingerprints are the same):

1. **The choice waits for the comparison.** It begins once the senses it is made on have been taken in (`looked`, one gate), some 100 ms later than before: the push is there first.
2. **A pause that comes too early is called back.** The body's setting off puts out the pause that ends an act: the race that took demands for good in two lives of step 1.

*Checked before its lives:*

- The pause (`act_alone/`, an act's stages alone, Brian2, one seed, a body that sets off 250 ms late): the act ends on the way in 27 walks of 40 as the circuit was, in none of 40 when the pause is called back.
- The choice (one minute of the life of seed 0 replayed on its spikes, the GPU: `results/s18_moment_patient_s0.txt`): the push is there 40 ms before the four wants set off, for 60 ms after in the old circuit. A pushed act opens as soon as before (210 ms after the choice begins); any other 0.11 s later.
- The wait takes nothing from a plain choice (`push_alone/`, Brian2): `back` 1 or 2 mV ahead of three equal wants is chosen 100 times of 100 with it and without.

50,840 neurons (efa9647250d5). 12 needs of coincidence then 48, the same eight worlds (seeds 0 to 7), the GPU.

| `heard curious patient coincidence` | Foretold | Bar |
|---|---|---|
| 1. A useless sense still asked for at the end | 0 of 8 | 1 or fewer |
| 2. Six needs in a row by need 48 | 8 of 8, from need 25 to 32 | 7 or more |
| 3. The last act where one sense only tells something | need 13 to 16 | in 7 of 8 |
| 4. Choices with an act to try that go to one | 99 of 100 | 95 of 100 |
| 5. Demands other than the rule says | none (without the repair: one life of five or so) | 1 life or fewer |
| 6. Seconds from a choice to the next, the walks left out | 0.1 more than in step 2 | none |

(Bar 3 counts what the world's fault adds, as bar 4 above, which missed by it: kept as written.)

*Added at 00:40 UTC, no life of `patient` read but the minute replayed above.* In that minute the act just made is made again 7 times of 31, where the old circuit's lives do so half of the time ([S07](s07_learned_errand.md)'s habit: 0.50 ± 0.02 over their first four needs). If the wait takes the habit away, a life of 60 needs should take some 180 acts fewer: 700 for the 882 ± 42 of the old circuit (the sketch: 697 ± 9 with no habit, 975 ± 15 with the one fitted on S17's lives, 806 ± 12 with half of it). If it doesn't, as many as before.

**Stop rule, after seeds 0 to 3:** a useless sense still asked for in 2 lives: stopped.

**Which circuit step 3 runs with** (written before any life of `patient` was read): this one, if its first four lives pass the stop rule and learn the order in 3 or more; `heard curious` as it was otherwise.

**Its eight lives** (seeds 0 to 7, 2027-01-01; `results/s18_2_curious_patient_coincidence_a_gpu.*`, `_b_`; seeds 0 to 3 passed the stop rule, and step 3 runs with this circuit). **The five bars pass.**

| | Read | Foretold | Bar |
|---|---|---|---|
| 1. A useless sense still asked for at the end | **0 of 8**; seed 3, whose ritual the late push had left, has none | 0 | 1 or fewer |
| 2. Six needs in a row by need 48 | **8 of 8**, from need 27.9 ± 0.6 (26 to 30); the order at the end in 8 of 8, the last 24 needs in their four acts in all | 8 of 8, from need 25 to 32 | 7 or more |
| 3. The last act where one sense only tells something, at need 13 to 16 | **7 of 8**, no margin (seed 1: need 22, the world's fault again) | 13 to 16 | 7 |
| 4. Choices with an act to try that go to one | **111 of 111** | 99 of 100 | 95 of 100 |
| 5. Demands other than the rule says | **none** of 9,600 read | none | 1 life or fewer |
| 6. Seconds from a choice to the next, the walks left out | 1.365 ± 0.004, for 1.285 ± 0.001 in the old circuit | 0.1 more | none |
| Acts | 803 ± 35: 79 ± 29 fewer than the old circuit, seed by seed | 700 if the habit goes | none |

![How each need of a life ends, by the side of the light at the store, without the acts tried out and with them](s18_superstition.png)

*A line a life, a column a need. Above, without the push (`heard coincidence`, seeds 0 to 3, the circuit before the repair): three lives go back until the light is on the side they know (orange), to the end. Below, with it (`heard curious patient coincidence`, seeds 0 to 7): each opens the store under the other light (blue) as soon as it meets it. `figure_ritual.py` draws it.*

The side is given up at need 13 or 14 in every life: the first or second need after the coincidence ends. After that only one need of the eight lives ends with the ritual (seed 1, need 15).

**The habit has gone.** Over their first four needs the act just made is made again 0.27 ± 0.02 of the time, whatever the body felt of it (783 acts): what chance gives, for 0.50 ± 0.02 in the old circuit. [S07](s07_learned_errand.md) had found this habit and not where it comes from (below).
**It saves few acts:** 42 ± 23 over the first 24 needs, where the sketch gave most of 180. The sketch makes the habit strong (0.8 mV) and the choice soft; in the circuit 1 mV decides every choice, and the habit is worth some 0.1 (in the old lives four or five vain tries, at 0.03 mV each, undo it): it tips a choice between equal wants, and no longer counts once one of them is paid.

### Where the habit comes from (`push_alone/`, conditions `free` and `free patient`; Brian2; `habit.py` reads `results/s18_habit.json`)

[S07](s07_learned_errand.md) saw that with nothing learned the act just made is made again, and not why. Here the choice is run alone: four wants fed alike, nothing pushed, no synapse that learns, a hundred choices in a row; only the time between them changes. The winner of a race goes on firing until its act is over, a walk or a vain try alike: the time is counted from there.

| From the end of an act to the next race | Made again (chance: 0.25) | What a trace that fades gives |
|---|---|---|
| 420 ms | 1.00 (198 of 198) | 1.00 |
| 560 ms, as in the lives before the repair | 0.64 ± 0.03 (297) | 0.65 |
| 660 ms, as in the lives after it: the choice waits 100 ms more | 0.37 ± 0.03 (198) | 0.36 |
| 670 ms | 0.37 ± 0.03 (198) | 0.35 |
| 770 ms, the choice waits | 0.21 ± 0.04 (99) | 0.28 |
| 870 ms | 0.26 ± 0.03 (198) | 0.26 |

In brackets the choices, from one to three seeds a line; the standard errors are over them. The last column has two values for the six lines: what is left at 560 ms, and how fast it fades.

- **What is left is small, and it fades fast.** A want fed 0.1, 0.2 or 0.4 mV more than the three others wins 0.61 ± 0.05, 0.78 ± 0.04 and 0.98 ± 0.01 of the time. On that scale the last race leaves 0.13 mV at 560 ms, which fades in 86 ms (75 to 98): near the 100 ms of the winner's slow excitation of itself, which nothing clears between two choices.
- **With that excitation halved the habit is gone:** at 560 ms 0.30 ± 0.05 (99 choices, one seed), for 0.64, and every choice is still made. With none at all no choice is (0 of 100, each given 2 s): what lets the network decide is what makes it repeat itself.
- **The lives agree.** There a vain try also costs its want 0.03 mV, which leaves 0.10 mV at 560 ms and 0.01 at 660: the bench then gives 0.56 and 0.28. They have 0.50 ± 0.02 before the repair, 0.27 ± 0.02 after it.
- **As a law:** *with nothing learned, an act is made again if the next choice comes soon after it ends: always within 0.4 s, two times in three at 0.6 s, as chance has it from 0.8 s on; and only between wants within some tenths of a millivolt.* A network that takes longer over its choices is less set in its ways, with no synapse changed; and the habit ends by itself once one act is paid.
- People repeat themselves in the same way: in a choice between directions of movement, a model with such a trace (NMDA-like, 100 ms) explains why a hard choice is more often the last one again, and less so after a longer pause (Bonaiuto et al. 2016, [PMC5243027](https://pmc.ncbi.nlm.nih.gov/articles/PMC5243027)).

### The sketch with its choice measured (written at 01:58 UTC on 2027-01-01, before any life of step 3 with 2 or 4 sides, of step 4 or of the report was read)

Four numbers of the sketch came from a fit on S13's lives as written ([S17](s17_one_sense_less.md)). Two of them say how it chooses: how sharply the want ahead wins (2.5 a millivolt) and how much the act just made is favoured (0.8 mV). The bench above measures both: 12.8 a millivolt, and 0.13 mV before the repair, 0.04 after it. Put in place of the fitted ones, with nothing else changed (`life(..., beta=12.8, habit=0.13)` or `0.04`; 80 lives a line), they give the lives already read, most of them better:

| Lives already read | | Read | Choice measured | Choice fitted |
|---|---|---|---|---|
| Every sense heard, 96 needs (S13's circuit as written, 8 lives: those of the fit) | acts | 2,007 ± 72 | 1,932 ± 19 | 2,082 ± 18 |
| | needs met | 88.4 ± 1.1 | 89.8 ± 0.3 | 88.5 ± 0.3 |
| | choices at the store with nothing in hand | 742 | 742 ± 12 | 825 ± 12 |
| The same with S17's step (8 lives) | acts | 1,006 ± 38 | 1,060 ± 5 | 1,330 ± 14 |
| | needs met | 95.5 ± 0.3 | 95.8 ± 0.0 | 94.4 ± 0.2 |
| The senses its acts need, 96 needs (step 1, 8 lives) | acts | 868 ± 72 | 875 ± 12 | 964 ± 17 |
| | six in a row by need 48 | 7 of 8 | 0.94 | 0.88 |
| | choices at the store with nothing in hand | 214 ± 31 | 210 ± 5 | 248 ± 7 |
| The repaired circuit after a coincidence, 60 needs (step 2, 8 lives) | acts | 803 ± 35 | 844 ± 7 | 697 ± 9 |
| | six in a row from need | 27.9 ± 0.6 | 27.2 ± 0.2 | 30.6 ± 1.0 |
| A superstition kept, without the push (4 lives) | | 3 of 4 | 0.68 ± 0.05 | 0.70 ± 0.07 |

![Acts a need along the life, the network against the sketch](s18_sketch_course.png)

*Points: eight lives each, means of six needs with their standard error. Lines: the sketch, 80 lives, its choice measured. Nothing is fitted on the last three. `figure_course.py` draws it.*

So the acts of a life of this network are foretold within two standard errors in three cells that no fit has seen; the fitted choice is off by 11 to 32 % there. Two numbers are still those of the fit, what a walk costs its want (0.3 mV; 0.24 by the measure on S13's bench that [S07](s07_learned_errand.md)'s page gives, with which every life comes out some 10 % shorter) and how much a want gains by a hertz of `better`. Two things the sketch gets wrong: with the step and every sense heard it holds the order at need 96 in 0.10 of the lives, where 4 of 8 did; and it holds it a little early (step 3's first four lives, one side: from need 19.5 ± 0.9, for 16.6 ± 0.2).

**Foretold again from it, for what is not read yet** (the bars stand as written):

| | Six in a row from need | Acts | The rest |
|---|---|---|---|
| Step 3, 2 sides, 48 needs | 17.4 ± 0.2 | 525 ± 7 | useless senses gone from need 4.5 |
| Step 3, 4 sides, 48 needs | 18.3 ± 0.2 | 547 ± 7 | from need 5.3 |
| Step 4, without the step, 96 needs | 16.6 ± 0.2 | 749 ± 6 | the order at need 96 in 0.61 ± 0.05 |
| Step 4, with it | 15.0 ± 0.2 | 544 ± 2 | the order at need 96 in 0.95 ± 0.02 |
| The report: A (as the line above), F, G | 15.0, 16.6, 11.8 ± 0.2 | 544 ± 2, 369 ± 4, 304 ± 2 | the price of the useless senses: 3 needs, and 5 with four sides |
| B, every sense heard, 96 needs | by need 48 in 0.04 ± 0.02 | 1,060 ± 5 | the order at need 96 in 0.10 ± 0.03 (the lives already read: 4 of 8) |
| C, D, after a coincidence, 36 needs | 25.3 ± 0.2 in C | 406 ± 3 in C | a useless sense still asked for: none in C, 0.51 ± 0.06 of the lives in D |
| E, no reward, 24 needs | none | 439 ± 3 | useless senses gone in all, from need 3.4 |

## Step 3: more useless senses (`TOSS=2`, then 4)

**The question.** The sketch's first law says that the time to learn hardly grows with the number of senses that change nothing, while the patterns they make double with each. Does it hold in the circuit?

| 48 needs, `heard curious` (160 sketched lives a line) | Patterns | Six in a row by need 48 | first from need | Hears the three it needs alone, from need | Needs met | Acts | Units found (most) |
|---|---|---|---|---|---|---|---|
| 1 side | 36 | 0.99 ± 0.01 | 19 ± 0 | 3.7 ± 0.1 | 46.1 ± 0.1 | 617 ± 6 | 37 (51) |
| 2 sides | 72 | 1.00 ± 0.00 | 20 ± 0 | 4.8 ± 0.1 | 45.7 ± 0.1 | 664 ± 8 | 56 (85) |
| 4 sides | 288 | 0.99 ± 0.01 | 21 ± 0 | 6.1 ± 0.1 | 45.5 ± 0.1 | 704 ± 8 | 100 (170) |
| 8 sides | 4,608 | 0.99 ± 0.01 | 23 ± 0 | 7.5 ± 0.2 | 45.0 ± 0.2 | 759 ± 10 | 157 (324) |
| *every sense heard: 2 sides* | 72 | 0.00 ± 0.00 (nor by need 96) | - | - | 39.0 ± 0.2 | 1700 ± 10 | 72 (72) |
| *every sense heard: 4 sides* | 288 | 0.00 ± 0.00 | - | - | 37.5 ± 0.2 | 1869 ± 11 | 270 (281) |

**The runs:** `heard curious`, 48 needs, tuning seeds 0 to 3 with 1, 2 and 4 sides (64, 96 and 160 units; 50,800, 70,420 and 109,660 neurons a life; 3cb65f63304c, 2ed2cd7fe215, c1c16514bc98), the GPU. No value changes with the number of senses but the call that writes a unit, scaled to the lines that are on, as in S13. The lesion is not run again: hearing everything, the circuit has not learned by need 48 with one side (0 of 8).

| 4 lives each | Foretold | Bar |
|---|---|---|
| 1. Six in a row by need 48 | 4 of 4 at each | 3 or more at each |
| 2. The need it is first held from, at 4 sides against 1 | 2 later | 6 later at most |
| 3. No useless sense asked for from need 12 on | 4 of 4 at each, from need 4, 5 and 6 | 3 or more at each |
| 4. The three needed senses still heard at the end | 4 of 4 | 4 of 4 |
| 5. A superstition | none | 1 of the 12 lives at most |

**Stop rule:** with 2 sides, six in a row in fewer than 2 lives of 4: refuted, and 4 sides is not run.

*Before its lives (2027-01-01):* they run with the repaired circuit (`heard curious patient`; 50,840, 70,460 and 109,700 neurons; efa9647250d5, c4c1c2684393, b47211d2de97), which has no habit. The sketch without it foretells the same needs (first held from need 18.9, 20.0 and 20.2 ± 0.5 at 1, 2 and 4 sides) and fewer acts: 453, 458 and 472 ± 7 over the 48 needs. The bars stand.

*Checked on spikes before any life* (Brian2, the patterns' part alone with eight senses, 16 patterns shown one after the other, one seed): each new pattern gets a unit of its own; one that comes back finds its own again; two that differ by one sense in eight are told apart. With two senses no longer heard, then five, one new unit answers whatever those say. That check had fewer units than the lives with four sides, and missed what follows. (With four sides the lint flags one weight as out of the libraries' range, the call that writes a unit, 320 mV: it is the one tried here.)

### The lives, first attempt (`heard curious patient`, seeds 0 to 3, 48 needs, 2027-01-01; `results/s18_3_1side_gpu.*`, `_2sides_`, `_4sides_part_`; read by `bars.py`, `ritual.py`, `pushed.py`)

| 4 lives each | 1 side | 2 sides | 4 sides (2 lives, then cut) | Bar |
|---|---|---|---|---|
| Six in a row by need 48 | 4 of 4 | 4 of 4 | **0 of 2** | 3 or more at each |
| first from need, each life | 19, 18, 19, 22 | 17, 24, 18, 23 | never | |
| mean; foretold (the sketch, its choice measured) | 19.5 ± 0.9; 16.6 | 20.5 ± 1.8; 17.4 | -; 18.3 | 4 sides at most 6 later than 1 |
| No useless sense asked for, from need; foretold | 4.2 ± 0.6; 3.7 | 5.0 ± 0.8; 4.5 | 6 and 5; 5.3 | by need 12 in 3 or more |
| The three needed senses heard at the end | 4 of 4 | 4 of 4 | 2 of 2 | 4 of 4 |
| A superstition at the end | none | none | none | 1 of 12 at most |
| Acts; foretold | 558 ± 58; 508 | 548 ± 58; 525 | 1,208 and 1,192; 547 | |
| Needs met, of 48 | 46.0 ± 1.0 | 46.2 ± 0.8 | 44 and 39 | |
| Choices made in a situation with no unit, a life | 4 to 10 | 49 to 61, all in the first 4 to 8 needs | every one | |
| Situations found (most), of the patterns there are | 25 ± 2 (28) of 36 | 17 ± 3 (21) of 72 | 0 of 288 | |
| Pushes that won; demands off the rule | 55 of 55; 0 of 3,840 | 58 of 58; 0 of 4,608 | - | |

- **From one useless side to two the time to learn hardly moves, as foretold:** 1.0 ± 2.0 needs later. Hearing everything, the same network needs 96.5 ± 3.8 needs with the thing and one side (eight lives of S13, 75 to 107).
- **Where the acts go is foretold too**, place by place. Acts that are not the right one, a life, for the sketch's: nowhere 101 ± 7 (the three lives with one side and no fault of the world) and 114 ± 10 for 97 and 97; at the store with nothing in hand 124 ± 15 and 141 ± 35 for 143 and 147. The order itself comes some three needs later than foretold. Until then `go` is right from nowhere only once the three other acts have each lost a little at every vain try (it is paid itself from the 22nd need on), and in the lives those tries are spread over more needs.
- **The world's fault** (a need given up leaves the body by the thing while it feels nowhere) is met in seeds 0 and 3 with one side: `take` then works from nowhere, and in seed 3 is tried there 233 times in vain over needs 17 to 20, three needs lost. Step 4 mends it.

### Four sides: missed, because no situation is ever found

The two lives learn nothing, which put the first bar out of reach, and the run was cut there. This page's rule did its part: the four sides and the thing wanted are given up by needs 6 and 5, and the three needed senses are heard to the end. But no unit ever answers. At every choice of both lives the situation is a new one, and nothing can be learned about it.

**The cause is in the part that finds a unit for a new situation** ([S08](s08_found_situations.md)'s): every free unit races, all of them push one shared brake, and the one left alone is written. The brake settles where it holds the crowd, whatever its number, so each unit fires less the more they are; and a unit gets ahead only if its own slow excitation gives it back more than the brake takes, which it does not at one spike a second. It is that excitation which decides: without it no unit gets ahead even among 16 (0 races of 4), and with twice as much one does among 160, the brake as it was (4 of 4, after 395 ± 52 ms).

| Free units | 16 | 32 | 64 | 96 | 160 |
|---|---|---|---|---|---|
| a unit fires during the race, Hz | 6.0 | 3.2 | 1.9 | 1.3 | 0.9 |
| one is alone within 2.5 s | 12 of 12 | 12 of 12 | 12 of 12 | 2 of 12 | 0 of 6 |
| after, ms | 340 ± 14 | 485 ± 18 | 1,018 ± 88 | - | - |
| *each unit's push on the brake set by their number* | | | | 12 of 12, 948 ± 76 | 12 of 12, 795 ± 48 |

*`race.py`: the race alone, in numpy, with the circuit's cells and weights, 12 races a number (6 at 160). On spikes, with what comes before and after it (`units_alone`, Brian2), a unit is found 575 ± 17 ms after the pattern with 16 units (6 patterns) and 1,175 ± 113 with 64 (6); with 96, for one pattern of 4 in 2.5 s; with 160, for none of 3.*

*As a law:* **with one brake for all, a new situation finds its cells only while fewer than some 80 units are free; past that, never.** An act lasts some 1.3 s here, so 64 units are already near the edge, and the lives with two sides (96 units) had 49 to 61 choices with no unit before all their situations had one, for 4 to 10 with one side. The circuits of S08 to S17 have 16 or 40 units.

**It should have been seen before the lives.** The check written above was made with fewer units than they had. A check has the size of what it stands for, or it says so.
*Known elsewhere:* in networks of binary units that compete through inhibitors the time to one winner grows with the number of competitors, and is bought back with more inhibitors of graded thresholds ([Lynch, Musco and Parter 2016](https://arxiv.org/abs/1610.02084), text): a brake that tells how many race. In models of memory allocation the most excitable cells win the race ([Delamare et al. 2024](https://research-explorer.ista.ac.at/download/17092/17095/2024_JourNeuroscience_Delamare.pdf), text), which would end it too; here all the free units are alike.

### The repair, and a second attempt (written before any life of it)

Each free unit pushes the brake with 4 mV as before up to 64 units, and with 4 × 64 / units past them: 2.67 mV at 96, 1.6 at 160. It is the second value that follows the size, beside the call that writes a unit. With 64 units or fewer nothing changes, to the bit (efa9647250d5, 9f7be4f79d7d): steps 1, 2 and 4 stand, and the report's cells but one.

*On spikes* (`units_alone`, Brian2): with 96 units 5 patterns of 5 get a unit, after 1,110 ± 114 ms; with 160, 8 of 8 on two seeds, after 1,125 ± 33 ms, as with 64. Each has a unit of its own, and the first one, shown again, finds its own.
*The whole circuit with four sides* (160 units, Brian2, seed 2, its first 18 s, run before the lives): each of the six situations it meets gets a unit of its own while the body is there, after 969 ± 53 ms.
*What it bears* (`race.py`): at 160 units a push from 1.6 to 2.0 mV serves (6 races of 6); at 1.3, two units win together in 2 of 6, and at 2.5 one race of 6 is over in time. As units are used and fewer race, it goes faster (330 ± 15 ms with 48 left, 255 ± 7 with 24) and two sometimes win together (1 race of 12 with 24 left, 2 with 8): none is written then, and the situation waits for its next visit.

**The runs:** four sides, the same seeds 0 to 3, 48 needs, 160 units (ff4c90b19be4), and two sides again with the repaired race once the card is free (b214d4241d04). The bars are those above, and the first attempt stays in the table.
*Foretold:* the order from need 21 or so (the sketch says 18.3, and the lives came three needs later than it with one side and with two), some 550 acts, 74 units found (111 at the most; the sketch, 40 lives), nearly all in the first eight needs, and some 25 choices made with no unit (one for three units found with one side: 33 for 99).
**Stop rule:** six in a row in fewer than 3 lives of 4: no third attempt. The report is then run without its cell with four sides, and the limit is written.

### The second attempt: four sides learned (seeds 0 to 3; `results/s18_3_4sides_repaired_gpu.*`)

| 4 lives each, 48 needs | 1 side | 2 sides (the race not repaired) | 4 sides, the race repaired | Foretold, 4 sides | Bar |
|---|---|---|---|---|---|
| Patterns there are | 36 | 72 | 288 | | |
| Six in a row by need 48 | 4 of 4 | 4 of 4 | **4 of 4** | 4 of 4 | 3 or more: **met** |
| first from need, each life | 19, 18, 19, 22 | 17, 24, 18, 23 | 22, 15, 20, 23 | | |
| mean | 19.5 ± 0.9 | 20.5 ± 1.8 | **20.0 ± 1.8** | 21 or so | 4 sides at most 6 later than 1: 0.5 ± 2.0, **met** |
| No useless sense asked for, from need | 4.2 ± 0.6 | 5.0 ± 0.8 | 4.2 ± 0.5 | 5.3 | by need 12 in 3 or more: **met** |
| The three needed senses heard at the end | 4 of 4 | 4 of 4 | 4 of 4 | 4 of 4 | 4 of 4: **met** |
| A superstition at the end | none | none | none | none | 1 of 12 at most: **met** |
| Acts | 558 ± 58 | 548 ± 58 | 577 ± 62 | 550 or so | |
| Needs met, of 48; the last 24 in four acts | 46.0 ± 1.0 | 46.2 ± 0.8 | 46.2 ± 0.9; all | | |
| Units that answered (most) | 25 ± 2 (28) | 17 ± 3 (21) | 44 ± 6 (57) | 74 (111) | |
| Choices with no unit | 8 ± 1 | 56 ± 3 | 18 ± 4, all by need 6 | 25 or so | |
| Pushes that won; demands off the rule | 55 of 55; 0 of 3,840 | 58 of 58; 0 of 4,608 | 54 of 54; 0 of 6,144 | | |

![The need from which the order is held, by the number of senses that change nothing](s18_scaling.png)

*A point a life, larger ones their means with a standard error; lines: the sketch, its choice measured. Every sense heard: S13's circuit, its report's twelve lives with no useless sense and its eight tuning lives with two (192 needs). Found: the lives above, the thing wanted counted with the sides (2, 3 and 5 senses). `figure_scaling.py` draws it.*

- **The law holds in the circuit, as far as four lives a size can tell:** *the time to learn does not grow with the number of senses that change nothing, while the situations they make are eight times as many.* Hearing everything, the same network needs 96.5 ± 3.8 needs with two such senses, and by the sketch some 190 with three and twice that with four; with five it has not been tried.
- **Every life ends with four units in use, one for each step of the order,** whether the world can show 36 patterns or 288 (see below). What grows is the number taken on the way, 44 for 25: with four sides 164 units of 177 are found in the first five needs, while the useless senses are still heard, and 156 of those never answer after the eighth. They are fewer than foretold (74): the sketch finds one at every choice, and the lives count the units that answer at one.
- **Where the acts go** is again the sketch's: 118 ± 12 wrong ones at nowhere for 101, 138 ± 33 at the store with nothing in hand for 156, 85 ± 27 at the thing laden for 55.
- **The world's fault** is there too: in seed 0, after two needs given up, `take` no longer asks to be at the thing. It costs nothing in the end, since `use` still asks for it.

**Two sides again, with the repaired race** (b214d4241d04, the same four seeds, 48 needs, 2027-01-01; `results/s18_3_2sides_repaired_gpu.*`): six in a row in 4 of 4, from need 16, 21, 16 and 20 (18.2 ± 1.3, for 20.5 ± 1.8 before the repair), the useless senses gone from need 4, 8, 3 and 5, no needed one lost, 47.5 ± 0.5 needs met, 491 ± 23 acts. Choices with no unit fall from 56 ± 3 to between 6 and 12.

### What a life ends with: one unit for each step of the order

The units that answer at a choice over the last 24 needs, in the lives played so far (tuning seeds; S13's report for the world with nothing useless; 48 to 192 needs a life, the GPU; counted by `report_bars.py`):

| What the life still hears beyond the three senses it needs | Situations that makes, in the four places of the order | Lives | Units in use |
|---|---|---|---|
| the thing wanted and one side (every sense heard: S13's circuit, without and with S17's step) | 4 × 3 × 2 = 24 | 16 | 24.5 ± 0.3 |
| the side: a superstition kept (step 1's two, step 2's four) | 4 × 2 = 8 | 6 | 7.8 ± 0.2 |
| nothing (the rule, with one, two or four useless sides; step 4's lives counted) | 4 | 50 | 4.1 ± 0.0 (4 in 47 lives, 5 in 3) |
| *there is nothing useless to hear* | 4 | 12 | 4.2 ± 0.2 |

*As a law:* **the network ends with as many units in use as its order has steps, times the values of every useless sense it still believes in.** The same skill is learned once and not six times; and a superstition has a price that can be counted, twice the cells for a sense of two values.

## Step 4: the pieces kept, in one circuit (`heard curious patient fee`; written before any life of it)

**The question.** Three things have been kept on tuning seeds, each in a circuit of its own: [S13](s13_steady_signal.md)'s signal, [S17](s17_one_sense_less.md)'s fixed step for an act with nothing felt, and the senses found here. Do they work together, and is the step still worth having once the useless senses are gone?

`fee` puts S17's step in, its lines and its dose: 53,400 neurons (9f7be4f79d7d; the other circuits unchanged to the bit). The world's fault is mended (`SENT_BACK=1`): after a need given up the body starts again from where the life began, and no longer stands by the thing while it feels nowhere.
One useless side and which thing, no coincidence, 96 needs, tuning seeds 0 to 7, the GPU: with the step and without it, side by side.

| | Without the step, foretold | With it, foretold | Bar, with it |
|---|---|---|---|
| 1. Six needs in a row by need 48 | 8 of 8, from need 15 to 23 | 8 of 8, from need 13 to 20 | 7 or more of 8 |
| 2. The order at need 96 | 8 of 8 | 8 of 8 | 7 or more |
| 3. Acts a life | 680 (the sketch without the habit: 682 ± 5; the six lives of step 1 that kept no superstition, with it: 763 ± 25) | 540 (the sketch: 536 ± 3, a fifth fewer) | 80 fewer or more, seed by seed, and over 2 standard errors |
| 4. Lives where a useless sense is still asked for at the end | 0 of 8 | 0 of 8 | 1 or fewer in each |
| 5. The three needed senses still heard | 8 of 8 | 8 of 8 | 8 of 8 in each |
| 6. The last act where one sense only tells something | by need 6 | by need 6 | none |
| 7. An act with nothing felt made again at once, needs 1 to 4 (`again.py` of S17) | 0.25 of the time (the four lives of `patient` read: 0.25 ± 0.03) | 0.05 to 0.14 | none |

*Lines 3 and 7 written again on 2027-01-01, before any life of this step, once the habit was seen to be gone:* what the step ended in S17's lives was that habit, so it has less to save here. The bars stand.

*Checked on spikes before any life* (Brian2, seeds 0 and 1, three needs cut at 15 s, 34 acts): an act with nothing felt takes 0.175 ± 0.028 mV from its want (4 tries; S17's: 0.18), an act that is felt 0.001 (17, at most 0.017); every choice is made, and after each need given up the next one starts from nowhere.

If bars 1 to 3 pass the step stays in the circuit that a report would use; otherwise it is left out. **Stop rule, after seeds 0 to 3 with the step:** the order at need 96 in fewer than 3: the step is left out, and the last four lives are not run.

### The lives (seeds 0 to 7, 96 needs, 2027-01-01; `results/s18_4_fee_a_gpu.*`, `_fee_b_`, `s18_4_patient_a_gpu.*`, `_patient_b_`)

| 8 lives each | Without the step | With it | Foretold (the sketch, its choice measured) | Bar, with it |
|---|---|---|---|---|
| 1. Six needs in a row by need 48 | 8 of 8 | 8 of 8 | 8 and 8 | 7 or more: **met** |
| first from need, each life | 22, 21, 20, 21, 17, 16, 18, 23 | 14, 20, 15, 16, 15, 14, 15, 15 | | |
| mean | 19.8 ± 0.9 | **15.5 ± 0.7** | 16.6; 15.0 | |
| 2. The order at need 96 | 8 of 8 | 8 of 8 | 0.61; 0.95 of the lives | 7 or more: **met** |
| 3. Acts a life | 826 ± 30 | **514 ± 8** | 749; 544 | 80 fewer, over 2 SE: 312 ± 32 fewer, seed by seed, **met** |
| Needs met, of 96 | 92.6 ± 0.8 | **96 in every life** | | |
| 4. Lives where a useless sense is still asked for at the end | 0 | 0 | 0; 0 | 1 or fewer in each: **met** |
| none asked for, from need | 5.1 ± 1.2 | 3.6 ± 0.5 | | |
| 5. The three needed senses still heard | 8 of 8 | 8 of 8 | 8; 8 | 8 in each: **met** |
| 6. The last act where one sense only tells something, need | 8, 4, 4, 4, 5, 4, 5, 12 | 4, 7, 4, 4, 3, 4, 3, 3 | 6; 6 | |
| 7. An act with nothing felt made again at once, needs 1 to 4 (seeds 0 to 3; 4 to 7) | 0.19 ± 0.03; 0.31 ± 0.03 | 0.07 ± 0.03; 0.03 ± 0.02 | 0.25; 0.05 to 0.14 | |
| Units in use over the last 24 needs | 4 in every life | 4 in every life | | |

- **The pieces work together, and the step stays.** Every life of the sixteen learns the order and keeps it to its end: its last 24 needs in four acts each. No demand is written against the rule (30,720 readings). With the step no need is ever lost.
- **The step saves more than foretold, 312 acts of 826:** with it the lives are a little shorter than the sketch's, without it a little longer (77 acts). Both differences are in the same places, those where the body has nothing to gain at once: at the store with nothing in hand 206 ± 11 wrong acts for 149 foretold without the step, 64 ± 7 for 73 with it.
- **Against the same circuit that hears every sense** (S17's step on S13's circuit, the same seeds, not the mended world): 514 ± 8 acts for 1,006 ± 38, the order from need 15.5 for 74 in the six lives of eight that reach it, and 4 units in use at the end for 25. The report compares the two in the same world.

## Step 5: each value a fifth more or a fifth less (written before any of it)

The circuit that step 4 keeps, its mended world, one useless side and which thing, 36 needs, tuning seeds 0 to 3, the GPU. One value moved at a time; the wants', the worths' and the units' own were moved in [S07](s07_learned_errand.md), S13 and [S08](s08_found_situations.md).

| Value | What it sets | What is known of its room | Foretold, −20 % and +20 % |
|---|---|---|---|
| `GIVE_UP` (0.003) | what one success takes from a demand | a sixth of it still takes four fifths | hold; hold |
| `COMPARE` (0.8) | how long the senses are compared with what the act knows (250 ms) | the rule was whole from 174 to 348 ms | hold; hold |
| `DEMAND` (9 mV) | how firmly an act asks for a sense | under 3 mV nothing is asked for | hold; hold |
| `PUSH_TO_TRY` (4 mV) | the push of an act to be tried | with the wait it wins over a want 3 mV ahead | hold; hold |
| `STRANGE` (0.5) | how long nothing answers before a unit is taken | S08's table: holds | hold; hold |
| `WAIT` (1.0) | the wait for what an act brings | at 0.7 one act in 21 never ended; a shorter wait brings more early pauses, which are now called back | some needs lost; holds |

*Holds:* in 3 lives of 4 or more, six needs in a row by need 36 and the two useless senses gone by need 12; and the three needed ones heard in 4 of 4. **Bar:** 11 of the 12 moves hold.

### Read (2027-01-01; `results/s18_5_*_gpu.json`, `moves.py`; GPU only)

| Value moved | Six in a row, from need | The useless senses gone, from need | Needs met, of 144 | Acts |
|---|---|---|---|---|
| none (step 4's lives, cut at need 36) | 16.2 ± 1.3 | 4.2 ± 0.9 | 144 | 282 ± 16 |
| `GIVE_UP` 0.0024; 0.0036 | 15.0 ± 1.2; 16.8 ± 1.4 | 3.0 ± 0.0; 4.5 ± 1.2 | 143; 144 | 262 ± 19; 273 ± 19 |
| `COMPARE` 0.64; 0.96 | 14.5 ± 0.3; 16.2 ± 1.3 | 4.0 ± 0.4; 4.2 ± 0.9 | 142; 144 | 298 ± 20; 282 ± 16 |
| `DEMAND` 7.2; 10.8 | 14.5 ± 0.9; 14.5 ± 0.3 | 2.8 ± 0.2; 3.2 ± 0.2 | 144; 144 | 266 ± 17; 259 ± 15 |
| `PUSH_TO_TRY` 3.2; 4.8 | 16.2 ± 1.2; 16.5 ± 2.2 | 3.8 ± 0.8; 5.5 ± 1.5 | 142; 143 | 283 ± 17; 309 ± 28 |
| `STRANGE` 0.4; 0.6 | 14.8 ± 0.9; 14.8 ± 1.1 | 3.8 ± 0.2; 4.2 ± 0.9 | 143; 143 | 264 ± 18; 285 ± 37 |
| `WAIT` 0.8; 1.2 | 15.0 ± 0.4; 15.8 ± 0.8 | 3.5 ± 0.5; 5.0 ± 0.4 | 143; 143 | 271 ± 13; 277 ± 26 |

**All twelve hold (bar: 11).** In each of the 48 lives the order holds six needs in a row, from need 12 to 22, the two useless senses are gone by need 12 and the three needed ones heard at the end; 1,718 needs of 1,728 are met.
No move takes the acts, or the need the order holds from, beyond the spread of the lives. What was foretold at a shorter wait, some needs lost, is one need of 144.
One move changes nothing at all: with `COMPARE` a fifth more the four lives are those of step 4, act for act and second for second. What one success writes or takes is whole either way (a memory filled, a demand emptied), and the
rest of the circuit hears of it only through that: the rule is all or nothing, which is why its values have such room.

## The report (written on 2027-01-01 before any life of steps 3 and 4; to run only if both pass their bars)

**The claim.** In a world with senses that change nothing, a network that is told nothing of it finds which senses its acts need, from what the acts bring alone, and then learns from a late reward as if the others were not there; and where a coincidence has taught it a superstition, it undoes it if it tries its acts out.

Twelve seeds never read, 324 to 335, the GPU, the circuit that step 4 keeps (written here with the step: `fee`; without it if the step is left out, in every cell), the mended world (`SENT_BACK=1`), which thing and one useless side.

| Cell | Needs | What for | Foretold |
|---|---|---|---|
| A. `heard curious patient fee` | 96 | the result | six in a row from need 16 (13 to 19), 540 acts |
| B. `recruited fee` | 96 | the lesion of all that S18 adds: S13's circuit with S17's step, statement for statement (b353f9c20cf9 there; cfd28d46bc5d here, where the same part stands at another place under another name) | as its eight tuning lives: six in a row by need 48 in none (from need 62 to 91), the order at need 96 in half, 1,006 ± 38 acts |
| C. `heard curious patient fee coincidence` | 36 | the side at the store always the same for the first 12 needs | the superstition undone in all, six in a row from need 27 (24 to 31) |
| D. `heard patient fee coincidence` | 36 | the same without the push: its lesion | a useless sense still asked for at the end in 0.36 ± 0.04 of the lives (the sketch, 160): 4 of 12 |
| E. `heard curious patient fee unpaid` | 24 | the reward withheld | no order; the two useless senses gone all the same, from need 3 to 5 (the sketch, 80 lives, in all): what an act needs is learned from what it brings, not from the reward |
| F. A with four sides (`TOSS=4`), 6 seeds (324 to 329) | 48 | the law: the time to learn does not grow with the senses that change nothing | six in a row from need 17 (14 to 20) |
| G. A with no useless sense (`THING=0 TOSS=0`), the same 6 seeds | 48 | what the useless senses cost | six in a row from need 13 (10 to 16) |

| | Bar |
|---|---|
| 1. Six needs in a row by need 48 | A in 10 lives or more of 12, B in 3 or fewer |
| 2. Acts over the 96 needs, seed by seed | A fewer than B by more than 2 standard errors |
| 3. The senses at the end of A | the two useless ones gone in 11 or more, the three needed heard in 12 |
| 4. A useless sense still asked for after the coincidence | C in 1 life at most; D in 2 or more |
| 5. Without reward (E) | six in a row in none, no want over 2.5 mV (S13's report: 2.00 at the most); the useless senses gone in 10 or more |
| 6. Four sides (F) | six in a row by need 48 in 5 or more of 6, held first at most 6 needs later than in the same seeds of A |
| 7. Units in use over the last 24 needs (added at 06:00 UTC on 2027-01-01, once the tuning lives had shown it, before any life of the report) | exactly 4 in 11 or more of A and in 5 or more of F; 20 or more on average in B |

*The price of the useless senses*, without a bar: the need from which the order is held in A and in F, less that of the same seeds in G (foretold 3 and 5: the sketch, 160 lives a line, 12.8, 15.9 and 17.4 ± 0.2 with 0, 2 and 5 useless senses).

*The reports on the way:* the order at need 96 in A and B; the need from which no useless sense is heard, against the number of senses (A, F); `back` at the store laden, a need, in the lives that keep a superstition and in the others (`ritual.py`); pushes that win.

*Forecast against us.* D may keep fewer superstitions than the sketch says, for the habit that fed them is gone: with 4 foretold, 2 or more is met in 0.97 of reports, and the difference between C and D would then rest on few lives. It is said as it comes.

Before it, two tuning lives of E and four of D (seeds 0 to 3, 36 needs), which no step above has run. `report.py` plays the seven cells, on a rented RTX 3090 if the day's money allows (the twelve lives of a cell in one batch: some 3 hours and 0.5 $, for about 8 hours four at a time on the RTX 4070); it first checks every circuit's fingerprint and plays two short tuning lives, and reads no report seed if they are not the kept ones. `report_bars.py` reads them. The Brian2 check (before the result is shown or written in the essay): four lives of A over 16 needs, where the senses are found and the order begins, some 3.5 hours at night.

### Read (2027-01-01; `results/s18_r_A_gpu.json` to `_G_`, `report_bars.py`; A, B, C and F on a rented RTX 3090, D, E and G on the RTX 4070, 0.73 $; GPU only)

| Cell | Lives | Six in a row, from need | Foretold | The order at the end | Acts | Needs met |
|---|---|---|---|---|---|---|
| **A. The circuit, two useless senses** | 12 | **12 of 12, 14.9 ± 0.5** (12 to 17) | 16 | 12 | **520 ± 11** | 95.7 ± 0.2 of 96 |
| B. Every sense heard | 12 | **0 by need 48**; 10 by need 96, 77.7 ± 3.4 | 62 to 91 | 4 | 1,041 ± 23 | 95.5 ± 0.2 of 96 |
| C. The side always the same for 12 needs | 12 | 11, 25.6 ± 0.3 | 27 | 11 | 390 ± 15 | 35.4 ± 0.2 of 36 |
| D. The same without the push | 12 | 8, 26.4 ± 0.8 | | 7 | 411 ± 25 | 35.5 ± 0.3 of 36 |
| E. No reward | 12 | none | none | 0 | 375 ± 4 | 23.7 ± 0.2 of 24 |
| **F. Five useless senses** | 6 | **6 of 6, 17.2 ± 0.8** | 17 | 6 | 355 ± 12 | 47.7 ± 0.2 of 48 |
| G. No useless sense | 6 | 5 of 6, 12.6 ± 0.5 | 13 | 5 | 455 ± 148 | 47.2 ± 0.8 of 48 |

| Bar | Read | |
|---|---|---|
| 1. Six in a row by need 48 | A 12 of 12 (10), B 0 of 12 (3 at most) | **met** |
| 2. Acts of A less B's, seed by seed | −520 ± 17: half of them | **met** |
| 3. The senses at the end of A | the two useless ones gone in 12, from need 3.2 ± 0.3; the three needed heard in 12 | **met** |
| 4. A useless sense still asked for after the coincidence | C 1 of 12 (1 at most), D 4 of 12 (2 or more) | **met**, with no margin in C |
| 5. Without reward | six in a row in none; no want over 2.00 mV; the useless senses gone in 12 of 12, from need 3.1 ± 0.2 | **met** |
| 6. Five useless senses | 6 of 6, held 3.0 ± 0.6 needs later than in A on the same seeds | **met** |
| 7. Units in use over the last 24 needs | exactly 4 in 12 of 12 of A and 6 of 6 of F; 24.5 ± 0.5 in B | **met** |

![Acts a need along the life, the need from which the order is held, and the units in use at the end](s18_report.png)

*Left, acts a need with two useless senses, means of six needs with their standard error over the twelve lives. Middle, the need from which the order is held, a small point a life. Right, the units that answer at a choice over the last 24 needs; the line is four steps times the values of the useless senses still heard. Lines of the first two: the sketch, its choice measured; nothing in them comes from these lives. `figure_report.py` draws it.*

- **The claim holds on fresh seeds.** Told nothing of it, the network finds which senses its acts can do without in 30 lives of 30 (A, E and F), with reward or without, in some three needs for two useless senses and five for five. It then learns the order in each of the 18 lives that are paid, with half the acts of the same circuit hearing everything, which has it in no life by need 48 and keeps it to the end in 4 of 12.
- **The time to learn hardly grows with the senses that change nothing:** held 1.8 ± 0.9 needs later than with none when there are two, 4.8 ± 1.2 when there are five (the same five seeds; foretold 3 and 5), while the situations the senses can make go from 6 to 36 and 288. What the order takes at the end does not grow at all: four units, one a step.
- **The superstition.** Without the push, 4 lives of 12 still do `use` only with the light on the side where it first worked, as many as foretold, and pay for it: the way back from the store laden 0.81 ± 0.14 times a need, for 0.11 ± 0.02 in the eight others. With the push no life of 12 keeps that one. But one (seed 330) keeps another: `go` asks for the side to the end of its life, through 50 successes with the light on the left and 54 with it on the right. That is no belief left untried: the rule itself failed there, in the only life of the 54 of A, C, D, E and F where a demand is not as it says. The cause is the end of one act, undone (below). *By themselves the two cells don't settle that the push prevents superstitions* (1 of 12 against 4 of 12, Fisher's p 0.32; for the one that `use` keeps, 0 against 4, 0.09); with the tuning lives counted it is 0 of 20 against 9 of 20 for `use`.
- **The life that fails in the easiest world.** In G, where nothing is useless, seed 325 never holds the order (1,193 acts). One unit of its five answers both nowhere and at the thing, from the first two needs on; what it learns in one place it does in the other, and `go` at the thing is a felt act that pays. It is a fault of how situations are found ([S08](s08_found_situations.md)), not of the senses, and it is read below.

### The two lives that fail, seen on their spikes (2027-01-01; `moment.py`, `results/s18_moment_C_330.*`, `_G_325.*`; `pause_alone/`, `undone.py`)

**Seed 330: the end of an act undone.** Each stage of an act's end lights the next and is put out by it: the pause (`lull`) lights `renewed` through a slow relay, and the first spikes of `renewed` put the pause out. At the 64th second, at the fourth success of `go`, these came while the relay was still weak: two or three spikes put out what was driving them, and neither stage held. What the act had kept was wiped in part and came back, a choice opened over it, and the act was kept a second time with two sides at once, the one it was chosen on and the one drawn at the arrival. A side that is never strange is never given up.

How often, the chain of stages alone on Brian2, 24 copies side by side (`renewed` under 20 Hz from 50 to 250 ms after its first spikes is an undone pause):

| The slow relay | Undone, as it is | Undone, repaired | The next stage holds at (the lowest), as it is | repaired |
|---|---|---|---|---|
| at its value | 0 of 768 | 0 of 768 | 138 ± 63 Hz (24) | 329 ± 58 Hz (55) |
| a tenth weaker | 14 of 779 | 0 of 768 | 100 ± 48 Hz (0) | 268 ± 72 Hz (54) |
| a fifth weaker | 6 of 85 | 0 of 80 | 81 ± 51 Hz (0) | 192 ± 62 Hz (58) |

(± is the spread over the pauses.) In the lives kept on spikes it is 2 of 238, but those were kept because something failed in them. **The repair is one relay:** `ended = tonic & renewed` puts the pause out, which takes the next stage to hold, not to begin. An act lasts some 60 ms longer. This bench stays as reported; the repair is for the circuits that use the rule (`lib/emergent/needed_senses`, its head) and is tried on lives in [S19](s19_listening_again.md).

*A law to expect, then:* a chain of stages that put each other out by their first spikes fails by chance, more often the slower the relay that lights the next; one that waits for the next to hold does not.

**Seed 325: a situation written while the body was leaving it.** With 64 units free the race that finds a unit takes some 1.0 to 1.15 s, and the choice does not wait for it. Here the unit was found 50 ms before the body set off, and was written with the senses of both places. Not repaired: it belongs to how situations are found, one life of the report's 66 has it, and it gets rarer as units are used and the race is quicker. To try, if it matters: a unit is written only while the senses stay as they are.

### The check on Brian2 (written on 2027-01-01, 13:30 UTC, before it is run)

Four lives of A on the reference simulator, the worlds of seeds 324 to 327 (the noise is another), their first 16 needs: some 360 to 450 s of the circuit each, 3.5 hours in four processes, at night. It is timed on a short piece first, and not started if it comes out over 5 hours. (Started at 01:51 local on 2027-01-02, stopped at 03:16 for its memory, nothing read: Brian2 kept every spike of the lives. It now keeps those the protocol reads, and the lives are played again, two at a time, the criteria unchanged.) What the GPU's twelve lives give over the same 16 needs, and what the four have to give to be called the same:

| | GPU, 12 lives | Brian2, 4 lives: the same if |
|---|---|---|
| The two useless senses gone, from need | 2 to 5 (3.2 ± 0.3) | by need 7 in 4 of 4 |
| The three needed senses heard at need 16 | 12 of 12 | 4 of 4 |
| Demands not as the rule says | 0 of 3,840 | 0 of 1,280, or a slip that is traced |
| Acts over the 16 needs | 200 ± 11 | the two means within 2 standard errors of their difference |
| Needs met | 14 to 16 (15.7) | 14 or more in each |
| Pushes that win | all | nine in ten or more |

**Half done: two lives of the four, every criterion met by both** (2027-01-02; seeds 324 and 325, `results/s18_r_A_brian_a.*`; 9f7be4f79d7d, the circuit reported). The useless senses are gone from need 4 and 3, the three needed ones are heard at need 16 in both, 0 demands of 640 are off the rule, 14 and 16 needs are met, and 27 pushes of 27 win. The acts are 272 and 215, 244 ± 28 for 200 ± 11 on the GPU: 44 more where two standard errors of the difference are 61. That line says little with two lives, and both are over the GPU's mean: it is the one to look at in the other two.
The pair took 7 h 03 where 3.8 had been reckoned from a timed piece: a simulated second took 0.72 min for 0.50, and the lives lasted 582 and 474 s. The other pair (326, 327) is not played: it is expected around 5 hours or more, which asks for Mathias's word.

## The next question: what brings a sense back (sketch only, not to be run here)

If from some day on `use` works only with the light on the left, the network that gave up the side can't tell the two cases apart. An animal in that case is slowed, not deaf (learned irrelevance: Mackintosh 1973, from the abstract of [Baker, Murphy and Mehta](https://www.psy.ox.ac.uk/publications/379136)).
Mill's other method says what should bring a sense back: *an act that fails where, by all it still asks for, it has worked, needs something it no longer hears*; it asks again for the senses that are not as when it last worked.

| 144 needs, the side matters from the 49th (160 lives) | Needs met, of 25 to 48 | of the last 24 | Acts a need there (5 at the best) | Lives where the side is heard at the end |
|---|---|---|---|---|
| Every sense heard | 21.5 ± 0.1 | 24.0 ± 0.0 | 6.7 ± 0.1 | all |
| The senses its acts need | 24.0 ± 0.0 | 22.2 ± 0.2 | 24.4 ± 0.6 | 0.09 |
| **The same, asked for again when an act fails where it should work** | 24.0 ± 0.0 | 24.0 ± 0.0 | 6.2 ± 0.1 | 1.00 |

It is no cure for a world that errs by chance: there each error asks for everything again, and the lives are worse than with no such rule (one act in 100 misjudged: six in a row by need 48 in 0.22 ± 0.03 of them for 0.53 ± 0.04). There a failure would have to be met twice.

*Tried since (2027-01-01; `sketch.py`, `again=2`: at the second such failure since the act last worked; the choice as measured, the push and S17's step in all; 40 lives a line):*

| | After the 48th need the side matters: needs met of the next 24 | the side heard again, needs after | six in a row in five acts again, needs after | 1 act in 100 misjudged, nothing else changing: six in a row from need |
|---|---|---|---|---|
| Every sense heard | 16.4 ± 1.0 | always heard | 32 ± 3 | |
| The senses its acts need (S18) | 21.1 ± 0.3 | never | 33 lives of 40 never (50 acts a need at the end) | 14.7 ± 0.3 |
| The same, asked for again at the first failure | 23.8 ± 0.1 | 2.6 ± 0.2 | 26 ± 1 | 26.8 ± 2.5 |
| **at the second** | 23.9 ± 0.1 | 2.7 ± 0.2 | 24 ± 1 | 18.9 ± 1.6 |

Listening again when an act fails unforeseen for the second time costs nothing when the world changes, and little when it errs. And in the sketch a network that has learned to ignore loses fewer needs to the change than one that has heard everything all along.

In the circuit it would be the demand's own synapses, and no counter: an unforeseen failure would give back some 2 mV of the demand on each sense that is not as when the act last worked, and since under 3 mV a demand drives nothing, it takes two; a success in between takes it away again. What an act keeps would then have to be its last success, where it now keeps every one.

*Taken up in [S19](s19_listening_again.md), in the circuit.* There one failure is enough: a situation found before a sense was given back answers again once it is given up anew, which this table leaves out, so that a mistake costs little.

*What is known of it.* Of attention in conditioning there are two accounts that pull opposite ways: it goes to what predicts well (Mackintosh 1975), or to what still surprises (Pearce and Hall 1980); both effects are seen, and models take two processes or one to have them ([Esber and Haselgrove 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3136838), text). Here they would be the two halves of one rule: an act that works although a sense has changed stops listening to it, an act that fails unforeseen listens again. In spikes, a signal of surprise lets a network learn faster when the rule of its world switches ([Barry and Gerstner 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10906910), text); it does not say which sense to hear again.

## What it stands against

- *Learning what to attend to* is known in people and in models: attention goes to the dimensions that predict reward ([Niv et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4444538), text). There reward is the teacher, over many trials; here it is the bare success of an act, and one trial each way is enough. In reinforcement learning, a state variable is dropped when the best policy does not depend on it, found by statistics over tasks already learned ([Jong and Stone 2005](https://ijcai.org/proceedings/2005/228), abstract).
- *The rule* is that of action models learned from examples ([Stern and Juba 2017](https://arxiv.org/abs/1705.08961), text; version spaces, Mitchell 1982): a program does it exactly, and faster. What a circuit adds is when it goes wrong.
- *The law* (the time grows as the logarithm of the number of senses that change nothing) is that of good algorithms: the mistakes of a supervised learner grow so with the attributes that do not matter ([Littlestone 1988](https://link.springer.com/article/10.1023%2FA%3A1022869011914), abstract), and so do the tries of one that learns from reward ([Efroni et al. 2022](https://arxiv.org/pdf/2206.04282), text, a proof; its computation grows much faster). Here it takes one synapse a sense and an act.
- *The nearest in spikes:* a network that learns laws of its acts online (situation, act, outcome), where a unit that is right again loses its synapses from what is absent this time ([Grimaud, Longin and Herzig 2025](https://arxiv.org/abs/2411.12308), text): the same rule by pruning. There it makes the laws general; here what the acts need decides what the whole network hears while an order is learned from reward, and the rule's own trap comes out of the two together.
- *Experiments:* programs that plan find a missing precondition by trying an act in states built for it, halving what differs between a success and a failure ([Carbonell and Gil 1990](https://knowledgecaptureanddiscovery.github.io/expect_site/link/gil-mlbook3.pdf), text); children of four isolate a variable when there is something to learn from it, and hardly when there is not ([Cook, Goodman and Schulz 2011](https://dspace.mit.edu/handle/1721.1/106813), abstract). Step 2 builds no state: it waits for one that tells something.
- *The superstition* is a learning trap: a false belief that stays because what one does because of it never tests it ([Rich and Gureckis 2018](https://www.gureckislab.org/papers/ref/rich2018limits), abstract: selective attention is what sets it, in people too), the hot stove of [Denrell and March 2001](https://ideas.repec.org/a/inm/ororsc/v12y2001i5p523-538.html). Children fall in such a trap less than adults do, since they try more, at a cost ([Liquin and Gopnik 2022](https://doi.org/10.1016/j.cognition.2021.104940), text): the same bargain as play before pay. People undo it much as this network does: told to hold the act back now and then, to see what comes without it, they lose the illusion that it is the cause ([Matute et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4488611), text). Here nobody tells it.
