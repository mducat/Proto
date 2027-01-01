# Experiment S07: the order of an errand learned in the agent's own circuit (`experiments/emergent/s07_learned_errand/`)

**What the signal pays, found after the reports (2026-12-27, `s08_found_situations.md`, last sections):** once the situations are worth much, any act that changes the situation is paid, forward or not, since the old and the new one drive the worth together for some 70 ms. The order is learned before, while they are worth little and that overlap brings little; it is kept because no wrong act is then made, which the burst rule secures. The counts below stand.

**State (2026-12-27): done, reported twice on 12 new seeds (GPU; the agent's life is not checked on Brian2, the bench is). With a learned worth of each situation, the agent learns the order of its errand in 12 lives of 12, none without a reward. With marks that need a burst (second report) it also keeps it: 0 lives of 12 lose the order over 48 needs, against 4 of 12 on the same seeds without that rule.** With the reward alone 6 lives of 12 learn (first report). Chosen by Mathias after S06. S04 learned one choice, S06 a sequence on a small circuit whose situations and
acts the protocol played. Here the sequence is the one the wired agent has written in its circuit: go to the key, take it, come back to the store, use it (L128:
`fetching`, `grasping`, `homing`, `applying`).

## Results (2026-12-26, seeds 100 to 111, 12 lives a condition, 16 needs a life, 8 with `frozen`)

![Acts a need along the life, and seconds a need once learned](s07_learned_errand.png)

*Mean and standard error over 12 lives. Drawn by `experiments/emergent/s07_learned_errand/figure.py`. Right: each life's last six needs (`nothing learned`: of its eight), a point a life.*

The agent's circuit has some 264,000 neurons. Its four acts (go to the key, take it, come back, use it) start with equal weights in every situation, and the one thing it is told is that the need is met. The bar was 10 lives of 12, none with `frozen`, written before.

| | lives learned | needs met | acts a need, last six | right want first, last six | seconds a need beyond the walk, last six |
|---|---|---|---|---|---|
| `value`: learned worth | **12 of 12**, from need 7.8 ± 0.3 on | 15.75 ± 0.13 of 16 | **4.00 ± 0.00** | 1.00 ± 0.00 | 7.53 ± 0.03 |
| `reward`: the reward alone | 6 of 12, from need 3.0 ± 1.2 on | 15.50 ± 0.19 of 16 | 5.4 ± 0.6 | 0.88 ± 0.04 | 9.4 ± 0.8 |
| `wired`: the order by hand | 12 of 12 | 16 of 16 | 4.00 ± 0.00 | 1.00 ± 0.00 | 7.46 ± 0.03 |
| `unpaid`: `value`, reward withheld | 0 of 12 | 14.83 ± 0.21 of 16 | 18.8 ± 0.7 | 0.23 ± 0.02 | 27.8 ± 0.9 |
| `frozen`: nothing learned | 0 of 12 | 4.9 ± 0.5 of 8 | 30.9 ± 1.3 | 0.16 ± 0.02 | 43.8 ± 1.8 |

(Acts and seconds are those of the needs met.) No life was locked.

- **The reward does it.** Beyond the unpaid life of the same seed, `value` has the right want first 0.77 ± 0.02 more often and takes 14.8 ± 0.7 acts fewer a need; `reward` 0.65 ± 0.03 and 13.4 ± 0.7.
- **The learned worth is the surer rule here**: 12 lives against 6, and in the six seeds where they differ it is always the one that learns (p = 0.03, sign test); 8 against 4 at the validation. This holds for `reward` as tuned here (eight settings on the bench, marks of 8 s).
- **The reward alone is the quicker at first**: 13.0 ± 1.9 acts a need over the first five, against 23.1 ± 1.4 (every need counted, met or given up; `value`'s needs met alone take 21.5 ± 1.3). Over the whole life it makes 44 ± 14 acts fewer. One of its lives (seed 100) made four right acts at its first need, by luck, and never left them.

### What the circuit predicts

1. **How long.** Once learned, an errand lasts what the wired agent's does: 0.07 ± 0.05 s more a need, on the same seeds.
2. **What learning costs.** Some eight needs, 114 ± 8 acts more than the wired agent over the life, and the needs given up (3 of 192) are the first ones (needs 1, 2 and 2).
3. **How the reward alone fails.** Half its lives keep one or two useless acts, and it loses needs late (6 of 192, at needs 6 to 16), where after a last choice no want rises any more. `value` loses them early, its time over.
4. **What holds the order.** The lead of the right want over the next, with `value`: 7.2 ± 0.1 mV away from the thing, 6.3 ± 0.1 at it, 5.7 ± 0.1 with it in hand, 3.2 ± 0.5 at the store. The last step, the one paid directly, is the least sure. A noise that grew would break it there first.
5. **What one repeats.** Without a reward, the want just made is made again in the next situation 0.50 ± 0.02 of the time, 0.63 ± 0.02 with nothing learned; 0.12 ± 0.01 with `value`.

### Against what was expected

| Written before | Found |
|---|---|
| `value` learned from need 6 to 9, needs given up among the first five, at most 0.2 s over `wired` | yes, all three |
| `reward`: as many needs met, fewer lives | yes |
| `reward`'s useless acts at the thing or at the store | **no**: from need 11 on, 42 of 93 at the first step, 28 at the thing or on the way back, 23 at the store. At the validation all 39 were at the store: that was those eight seeds |
| `reward` learns later (the plan) | **no**, sooner where it learns |
| the lead least at the store, for both rules | for `value`; for `reward` it is not told apart (3.4 ± 0.7 against 3.8 ± 0.6 at the thing) |
| long walks hurt `reward`, not `value` (the plan) | **not seen**. `reward`: 0.43 ± 0.39 acts a need for each second of mean walk. `value`, if anything, learns later: 0.33 ± 0.16 needs for each second, 0.59 ± 0.28 at the validation |

### What it does not show

- The four situations, the four acts and the moment to choose are given; only which act in which situation, and what each situation is worth, are learned. The facts are shown at the start, and the store and key are found by the wired question.
- **That the signal is sturdy: it is not.** `better` is a threshold on the rise of a worth, and does not cancel the level of that worth. So the circuit predicts two failures close to each other: held a little more, it misses the small rises of the first steps and the order is not learned; held a little less, it pays standing still where a situation is worth much, and a life can lock on an act that changes nothing. For its threshold (`BEFORE`, 12) the window between the two is some 5 % each way (*How far each value can move*, below).
- Four choices, always the same order. Nothing here says what happens if the order that pays changes during a life.
- Not checked on Brian2: a life of the agent there would take over 5 hours. Only the bench can be checked.
- **That the order holds beyond 16 needs: it does not in every life.** On 12 other seeds and 48 needs, all learn it and two lose it again, the bar allowing one. In these 16 needs, with `value`, a wrong want at the store has grown to 4.4 to 5.8 mV in 7 lives of 12 (coming back in five, taking in two), beside 6.6 to 7.5 for the right one: a lead of 1.2 to 2.4 mV in those. With `reward` it is at the ceiling (8.0) in two lives, which keep five acts a need or more. Where it comes from is not known; it does go on growing once the order is learned: see *A longer life*, below.

Files: `results/s07_2_agent_gpu.json`, `.txt`; `python experiments/emergent/s07_learned_errand/lives.py results/s07_2_agent_gpu.json` gives each life.

## The question (written before any run)

Can the agent's own circuit, 266,000 neurons, learn from the need being met alone which act to want next, and does it then do the errand as the wired agent does?

### The circuit and the world

L128's network and world, the smallest of the two agents that act in order. L129's (a map, a plan, a walk step by step) is **not** taken, for two reasons: its wired agent already loses 18
later needs of 60 for reasons that are not the order (a look that does not end, a place not marked, another store pointed at), and a life there would last some 1000 s simulated, about 15 h of GPU a report (an estimate, not measured). What L129 has that matters here is kept in another way: **going takes a time that
depends on the way**, drawn for each pair of places (0.5 to 6 s), in place of L128's instant trip.

| Replaced by learning | Stays the wired agent's |
|---|---|
| the four latches that set one another in order | the question that finds the store and the key of a need, by the network's own loop |
| | where to go, once going to the thing or to the store is wanted (`dest`) |
| | an act: an effector fired, its effect awaited, a pause |
| | which effector brings which effect: given here, where L128 finds it by trying |

**The situations** (4), read from the body and from what the question left: away from the thing with empty hands; at it with empty hands; holding it, away from the store; holding it at the store.

**The channels** (4), the effects wanted: be at the thing; hold it; be at the store; the store opened. Each situation drives each channel with the same weight at the start.

**A wrong choice** costs its time, or undoes: going to the store with empty hands leaves the key, going to the key's place with the key in hand leaves the store. Taking or using where nothing can be taken or
used does nothing.

**The reward** is the need met, given to the learning cells at that moment and at no other. Nothing says that an act was right.

**Cut from L128**, to keep a life short: the search for the effectors, curiosity, suppositions. The facts (which store holds what the need wants, which key opens it) are shown at the start. A need left unmet for 90 s is
withdrawn, unpaid.

### Two rules, neither favoured by S06

S06 did not separate them on its bench: the reward alone, with marks set for the length, learned twelve choices as surely as the learned value, and faster.

- **`reward`**: the reward pays the marks still there; their duration and cost are chosen for this task.
- **`value`**: each choice is paid by the rise of what the situation is worth, with marks set for one act.

In both, a choice stays held, and goes on leaving marks, until its effect comes or is given up: otherwise a mark of 500 ms would be gone at the end of any walk. Each rule gets the same tuning: at most eight settings, on seeds 0 to 3.

**Which one this world should favour, and why.** `value`. An errand lasts some 5 to 15 s once known, 20 to 60 s before, according to the ways. A mark paid by the reward has to outlast the longest, and then it pays the
useless acts of the short ones, which is what broke three settings of four in S06. A mark paid by the next situation has one act to outlast. **But there are four choices only**, which both rules learned on the bench, so they may not come apart here
either, and that would be the result.

### Predictions

1. With `value`, the order is learned within some 8 needs (4.5 ± 0.3 episodes on the bench for four choices) in most lives, and an errand then takes four acts, as the wired agent's.
2. With `reward`, too, but later or in fewer lives, and the failures are useless acts kept, not a first choice never learned.
3. Once learned, an errand lasts as long as the wired agent's, plus the time of four choices (some 0.1 to 0.2 s each).
4. With the weights frozen, errands stay long, and some needs are never met.
5. Lives differ: some learn fully, some keep a useless act (10 of 16 in S06's `3_types`, 13 of 16 in S04.5).

### Added on 2026-12-25, after the first lives and before any tuning

S06's value was found to learn part of its chain with no reward: its signal of a rise fired at each new situation. S07's first life did the same (three situations of four with the right choice, no need met). So:

- **A control more, `unpaid`**: the value's circuit, learning on, needs met but never paid. **No tuning starts while it learns an order.** It runs in the validation and in the report, beside `frozen`.
  **It is judged on what is learned, not on needs met** (the leak had three right choices of four and no need met). In each life: in how many situations of four the heaviest want is the right one, by 1 mV or more over the next (all start
  equal, at 2; the most is 8). *Limit, written before any tuning:* over the lives, 0.5 situations of four or fewer on average, and no life with two or more; the same for `frozen`, where it must be 0. If wrong wants grow instead, that is given beside.
  Beside it, the rate of `better` as an act ends, in the first and the last 20 acts. The first life with the leak: 3 of 4. The two `unpaid` lives run since with the repair (seeds 0 and 1, 6 needs): 0 of 4 and 0 of 4.
- The rule `value` takes S06's repair (nothing is paid while a situation is new) and its value of `LATE`, 0.064. Its validation on S06's bench is under way. If the repaired rule fails there, or `unpaid` learns here, **S07 runs with `reward` alone**: the
  bar is then `reward`'s, 7 lives of 8, against `frozen`, and nothing is said of the value.
- `reward` is paid by the reward and by nothing else. Its own law is asked for: lives learned, and needs before, against the length of the ways, since its mark has to outlast the longest.
- Two faults of the circuit found in development, both corrected: the latches of the last choice stayed on after the need was met; the wait for an act's effect ended while the body was still on its way, so a second act was chosen in between and
  the situation misread.

### The bar

*A life is learned* when its last six needs are all met, in 4.5 acts a need or fewer on average. On seeds 12 to 19, for at least one rule: **7 lives of 8 learned**, and none with the weights frozen. If it holds, the report seeds (100 to 111) are
run once.

*What is reported in each case.* Two rules are two chances to pass, so no rule is ever reported alone:

- **Both pass**: both go to the report seeds, and the result is that the order is learned; the difference between them is given with its error, whichever way it falls.
- **One passes**: both go to the report seeds, the one that failed too, and the claim is made for the one that passed *against* the other, in lives learned. If the other does as well there, no preference is claimed.
- **None passes**: the lives are described, the report seeds are not run and nothing is claimed.

For the claim on the report seeds: at least 10 lives of 12 learned with the rule, none with the weights frozen.

**What would count against the idea.** The frozen circuit does the errand in few acts (then the world decides, not the learning). Or the weights are learned and the errand is not done as the wired agent does it. **Against the value:** `reward` learns
in as many lives and as few needs, on long and varied ways: then it buys nothing in the case that should suit it best.

### Controls and measures

- **`wired`**: L128's order written, each situation opening its own want, in the same circuit, same world, same seeds (L128's latches set one another; here the order is read from the situations, so that a lost act is made
  again). Compared seed by seed: needs met, acts and seconds a need, and how each fails. **`frozen`**: the learned circuit, its weights left at the start. The rule kept is lesioned by the other one, which has the same circuit and another third factor.
- Needs before the order is learned; acts and seconds a need against the wired agent's, against the length of the way; which act is useless when one is kept; how lives differ.

### Cost, before a timed piece

L128's report took 80 min for 36 lives of some 90 s simulated: about 1.5 s of GPU time for a second of one life. A life of 16 needs should last 300 to 450 s, so some 10 min; two rules, frozen and wired on 12 seeds, **6 to 8 h: one night**. To be measured on a first
run, and cut if it is more. Brian2 is owed: at 1.5 to 2 min of a core per simulated second a single life is over 5 h.

## Development (2026-12-25): the value leaks in the agent, and a bench for it

Two folders now: `2_agent` is the experiment above, `1_bench` its learned part alone (6,000 neurons instead of 264,000), with what the agent's network does before it (the question, where to go) played by the protocol. What holds on the bench
is run in the agent before anything is said of it.

First run of the agent with the repaired value (burst masked) and the wait's timer corrected: tuning seeds 0 and 1, 6 needs a life. Two lives a cell, development only: no claim.

| condition | needs met, of 6 (seed 0, seed 1) | acts a need (mean ± s.e. of the two lives) | weights of the first situation at the end (start: 2) |
|---|---|---|---|
| `value` | 0, 0 | none met; about 92 tried a need | 3.4 6.1 3.1 5.4; 3.1 5.8 4.4 5.3 |
| `unpaid` (no reward ever) | 0, 0 | the same lives, act for act | the same |
| `reward` | 6, 5 | 34.5 ± 7.5 over the needs met | 6.6 3.1 3.7 7.9; 2.4 2.2 2.2 2.2 |

- **The value strengthens choices though nothing was ever paid**, here too: it locks on an act that brings nothing (hold the thing, away from it), so no need is met. The control asked before any tuning fails: none was started.
- The suspected cause: the cells of the value and of its rise had for background the agent's `tonic` (47 Hz, made up by a weight 2.1 times larger), where S06's bench has 100 Hz. They now have an input of their own at 100 Hz (`steady`). On the
  bench so changed, two lives without reward keep every weight between 0.9 and 2.0 and every worth at 0.7; with the reward the weights of the situation paid rise (seeds 0 and 1, one need met a life). Still to be shown in the agent.
- `reward` meets needs but not in the order: one useless act is kept (0 then 3, 3 then 2).
- The bench's `wired` condition, as gates, makes 4 acts a need on the 40 lives run. They were seeds 100 to 139 by mistake (the seeds' variable is `S07_SEEDS` for both folders, not `S07A_SEEDS`). Nothing learns there and nothing was tuned on it, but the
  worlds of seeds 100 to 111 were seen once, with the order written.
- Memory: that run held up to 18 GB, one life at a time, because every neuron's spikes were kept (`docs/tech_debt.md`). 8,260 neurons of 264,354 are kept now; the memory of a life is to be measured again before the next run of the agent.
- **The wait for an act's effect lasted 50 ms**, on the bench and in the agent, whose wiring is the same: its timer was driven by a latch, not by `tonic`. It was over before the body set off, the next choice was made on the way, and the arrival was
  not taken in: the situation at the store read as the one before, which was then paid in its place. Paced by `tonic` with `WAIT` 1.0, the bench's wired condition (neurons, seeds 0 and 1) meets 6 needs of 6 in 4 acts each, the situation read right
  24 times of 24. At 0.7 the wait took 0.6 to 1.5 s and one act of 21 never ended. The table above was made before this.

**The bench with both corrections** (2026-12-26, tuning seeds 0 and 1, 16 needs a life; two lives a cell, development only: no claim).

| condition | needs met, of 16 | acts a need, last six (4 is the least) | situations whose right want leads by 1 mV, of 4 | lives learned | lives locked (the last six needs all unmet) |
|---|---|---|---|---|---|
| `value` | 4; 16 | none met; 4.2 | 3; 3 | 1 | 1 |
| `reward` | 14; 9 | 8.4 over the five met; 12.3 over the three met | 3; 2 | 0 | 0 |
| `unpaid` | 16; 16 | 14.2; 7.7 | 0; 0 | 0 | 0 |

- **A rule that learns can do worse than one that does not, by locking**: without reward every need is met in the end, by chance.

- **`value`, one life learns the errand**: in 4 or 5 acts from the fifth need on. **The other learns three situations and locks in the fourth**: at the store it goes to the store again, or leaves it. Cause: `better` fires at some 250 Hz after *any* act made there (323 acts that
  changed nothing), because it does not fall silent in a situation worth much (table in [S06](s06_learned_sequence.md)). Corrected by a stronger hold of `better` by `before` (`BEFORE`, below).
- **`reward`** keeps one useless act in each life, `3 > 1` (take, at the store), as prediction 2 says.
- **`unpaid` favours no want, but its acts fall.** Right choices: 46 of 312 (0.15) in the first five needs, 92 of 231 (0.40) after; chance is 0.25, so the first needs are under it. Not explained: to be
  compared with frozen weights (`s07_bench3`). It is not "no preference and no repeat": late, the right want is the first one tried in 42 visits of 92 (0.46; 0.25 with no preference), and the last want is made again at the next try 0.37 of the time, as early.
  Early it is first in 4 visits of 46, and the wrong wants are repeated away from the thing (1 and 3) and holding it (0, 1 and 3 alike). A cause to test: each mark
  costs a little, a useless act is made again and again and a right one once, so the cost alone wears the useless ones faster (`COST=0`, `s07_bench4`).

**The hold on `better`, chosen on rates** (2026-12-26, `rise.py`: the wired bench, worths frozen, one life a cell, `better` in Hz in the first 100 ms of a situation, then from 0.5 to 1 s).

| `BEFORE` | worth 0.7 to 2 | 2 to 4 | 4 to 6 | 4.5 to 5.5 |
|---|---|---|---|---|
| 9.5 (S06's) | 182, 0 | 330, 112 | 366, 257 | 335, 225 |
| 10.5 | 131, 0 | 292, 12 | 327, 154 | 277, 112 |
| 11 | 106, 0 | 270, 1 | 300, 89 | 237, 45 |
| **12** | 67, 0 | 220, 0 | 239, 0 | 166, 0 |
| 14 | 7, 0 | 139, 0 | 123, 0 | 88, 0 |

- **12 is kept**: silent when nothing changes, and every rise seen. At 14 a small rise is all but missed.
- **What is left**: where situations are worth much, a change is seen for some 100 ms even when it brings no rise (6 to 6: 148 to 187 Hz; 3.5 to 3.5: 80 to 123) or a fall (6 to 4: 97 to 109). The burst of a new situation gets through before it is silenced. An act that goes back is
  then paid a little. At a worth of 0.7, where a life without reward stays, there is none.

## The unpaid life as the comparison (written on 2026-12-26, before the lives that test it were read, and before any tuning)

**What was missed.** The criterion on the weights (a lead of 1 mV) passed, 0 of 4 and 0 of 4, while the acts showed a preference. It is kept as it was set, and a measure that sees the preference is added: `first`, over the last six needs, the share of visits to
a situation where the right want is the first one tried (0.25 with no preference).

**A route by which the cost alone can teach.** Every mark costs a little. The right want is made once a visit, since it ends the visit; one that changes nothing is made again and again, and is worn faster. That is "do what changes something", as S06's burst taught, by
another road. Predicted, if it is so:

1. With `COST=0` (`s07_bench4`) and with the weights frozen (`s07_bench3`), the right want is not first more often late than early.
2. Among the wrong wants, those that undo (at the thing, wanting the store: 1 > 2; at the store, wanting the thing: 3 > 0) are spared like the right ones; those that do nothing are worn.
3. The share levels off well short of four acts a need.

**What it changes in the plan.** Every table gives `unpaid` beside each rule on the same seeds: needs met, acts a need, `first`. A rule is said to learn the order *from the reward* only by what it does beyond `unpaid`: seed by seed, over 2 standard errors, on `first`
and on the acts of the needs met, on top of the bar already set. The cost is in `reward` too, so both rules are held to it. If the cost's teaching is confirmed it is stated as a property, with its limit; it is not removed.

## The unpaid lives in the agent, and the tuning (2026-12-26)

**With no reward, no order is learned in the agent** (`unpaid`, tuning seeds 0 and 1, 16 needs, the corrected circuit). The criterion written before asked for 0.5 situations of four at most on average, and no life with two.

| life | right wants leading by 1 mV, of 4 | needs met, of 16 | acts a need, last six | `first` | worths at the end (start: 0.7) |
|---|---|---|---|---|---|
| seed 0 | 0 | 15 | 32.0 | | 0.7, all four |
| seed 1 | 0 | 16 | 18.8 | | 0.7, all four |
| both | 0 ± 0 | 15.5 ± 0.5 | 25.4 ± 6.6 | 0.28 ± 0.03 (0.25: no preference) | |

A life holds 2.2 GB, and two take 18 min (4.3 GB in all).

**The tuning, written before any of its lives was run.** On the bench, seeds 0 to 3, 16 needs, each setting against the values as written; eight settings a rule, no more.

| | 1 (as written) | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| `value` | steps 0.001, cost 0.0001, marks 500 ms | step 0.0005 | step 0.002 | cost 0.0003 | no cost | marks 1 s | the worth learns twice as fast (0.0012) | falls punish more (0.001 for 0.0003) |
| `reward` | step 0.0001, cost 0.0001, marks 15 s | cost 0.0002 | cost 0.0004 | marks 8 s | marks 8 s, cost 0.0002 | marks 8 s, cost 0.0004 | marks 30 s, cost 0.0002 | step 0.0002, cost 0.0004 |

- *Expected:* for `reward`, a higher cost removes the useless act that is kept (S06: it separated the rows that learned from those that did not).
- *Choice:* the most lives learned (last six needs met, 4.5 acts or fewer); then the fewest locked; then the fewest acts. The values as written are kept unless another setting learns at least two lives more of the four: four lives cannot tell less.
- *Then:* the setting kept runs in the agent on the same four seeds, beside `unpaid` on the same seeds. Validation (12 to 19) only if at least 3 lives of 4 are learned there with one rule.

## The bench with every correction (2026-12-26, tuning seeds 0 to 3, 16 needs, four lives a condition)

| condition | lives learned | locked | needs met | acts a need, last six (4 the least) | right want first, needs 1 to 5 | the same, last six | right wants leading by 1 mV, of 4 |
|---|---|---|---|---|---|---|---|
| **`value`** | **4 of 4**, from needs 8 to 9 on | 0 | 16 of 16 | **4.00 ± 0.00** | 0.39 ± 0.02 | **1.00 ± 0.00** | 4 ± 0 |
| `unpaid` | 0 of 4 | 0 | 15.5 ± 0.3 of 16 | 20.2 ± 2.3 | 0.14 ± 0.02 | 0.25 ± 0.05 | 0 ± 0 |
| `unpaid`, no cost (`COST=0`) | 0 of 4 | 0 | 10.5 ± 1.2 of 16 | 30.8 ± 3.7 | 0.28 ± 0.02 | 0.14 ± 0.03 | 0 ± 0 |
| `frozen` | 0 of 4 | 0 | 5.3 ± 1.0 of 8 | 23.3 ± 1.0 | 0.28 ± 0.02 | 0.26 ± 0.03 | 0 ± 0 |

*Acts: over the needs met. No reward ever in the second and third lines. Development: no claim.*

- **With the stronger hold (`BEFORE` 12), `value` learns the errand in the four lives**, the one that locked before included. Prediction 1 said some 8 needs.
- **No tuning of `value` on the bench**: the rule of choice asks another setting for two lives more than the values as written, which have the four. The eight settings announced were taken off the queue before any had run; nothing is known of how far each value can move. `reward` keeps its eight.
- **What a life without reward owes to the cost.** Without it nothing moves a weight: the lives without cost are the frozen ones, act for act, as long as those last (8 needs). Seed by seed the cost brings 5.0 ± 0.9 needs more of 16.
- **It is not "do what changes something"; the second prediction is wrong, the other way round.** The wants that undo are the ones worn: at the thing, wanting the store is 5 tries of 153 late in life with the cost and 62 of 311 without; at the store, wanting the thing, 4 of 85 and 26 of 204.
  A likely cause, not tested: a want is held until its act ends, a walk lasts up to 6 s where the others end at once, and marks are paid for as long as they are laid. So the cost teaches *not to undo*, which shortens the errands, and not the order. *Measured on 2026-12-31 on S13's bench:* unpaid, a want that moves the body is worn 8 times more a choice than one that leaves it there (0.24 mV against 0.029), so a walk gets 5 to 8 % of the choices where an even draw gives 25 % ([S13](s13_steady_signal.md), "Read afterwards").
- **The first prediction is not settled**: with the cost the right want is first 0.14 then 0.25 of the time, never above chance. The 0.46 read before was on two lives.
- **The measure on the weights sees none of this**, as they stay within 1 mV: hence the comparison with `unpaid`, seed by seed, and not with chance. On these four seeds `value` beats it by 0.75 ± 0.05 on the right want first.

## `value` in the agent (2026-12-26, tuning seeds 0 to 3, 16 needs, values as written)

| condition | lives learned | locked | needs met | acts a need, last six | right want first, needs 1 to 5 | the same, last six |
|---|---|---|---|---|---|---|
| **`value`** | **4 of 4**, from need 8.8 ± 0.8 on | 0 | 15.5 ± 0.3 of 16 | **4.1 ± 0.1** | 0.37 ± 0.05 | **0.99 ± 0.01** |
| `unpaid` (seeds 0 and 1) | 0 of 2 | 0 | 15.5 ± 0.5 of 16 | 25.4 ± 6.6 | 0.14 ± 0.01 | 0.28 ± 0.03 |

- **What the bench said holds in the agent's own circuit** (264,000 neurons), with the same values. The condition for validation (3 lives of 4 with one rule) is met by `value`.
- **One life keeps a rival**: in seed 3, at the store, wanting the store again has 6.6 mV against 6.2 for the right want, and its last need took 7 acts. The act changes nothing there. What pays it is not traced; what the hold on `better` leaves after a change of situation is one candidate.
- **The validation, as fixed before, now queued**: seeds 12 to 19, `value`, `wired`, `frozen`, `unpaid`; `reward` joins with the setting its tuning gives, on the same seeds. *Passed for `value` if:* 7 lives of 8 learned, none with `frozen`, and more than `unpaid`, seed by seed, over 2 standard errors, on the right want first and on the acts of the needs met.

## The tuning of `reward` (2026-12-26, bench, tuning seeds 0 to 3, 16 needs, 32 lives in 46 min)

| marks last | cost | step | lives learned | needs met, of 16 | acts a need, last six (4 the least) | right want first, last six |
|---|---|---|---|---|---|---|
| 15 s (as written) | 0.0001 | 0.0001 | 0 of 4 | 12.5 ± 1.3 | 13.0 ± 2.1 | 0.65 ± 0.10 |
| 15 s | 0.0002 | 0.0001 | 1 | 14.3 ± 1.0 | 7.3 ± 2.1 | 0.77 ± 0.10 |
| 15 s | 0.0004 | 0.0001 | 1 | 15.0 ± 0.4 | 7.1 ± 1.6 | 0.80 ± 0.07 |
| 8 s | 0.0001 | 0.0001 | 0 | 15.0 ± 0.4 | 9.7 ± 2.4 | 0.76 ± 0.01 |
| 8 s | 0.0002 | 0.0001 | 1 | 15.0 ± 0.7 | 9.1 ± 2.5 | 0.76 ± 0.09 |
| **8 s** | **0.0004** | **0.0001** | **3** | **15.8 ± 0.3** | **4.8 ± 0.8** | **0.92 ± 0.08** |
| 30 s | 0.0002 | 0.0001 | 0 | 11.3 ± 0.9 | 15.8 ± 4.9 | 0.46 ± 0.08 |
| 15 s | 0.0004 | 0.0002 | 0 | 15.0 ± 0.4 | 7.6 ± 1.6 | 0.70 ± 0.07 |

- **Kept: 8 s, 0.0004** (three lives more than as written; the rule asked for two). It is now the value written in both folders. It is the best of eight on four lives, so its 3 of 4 is flattered; the validation tells.
- **As expected, a dearer mark removes useless acts, and a longer one keeps them.** When it learns it is quick: six needs in 4.5 acts or fewer start at needs 2, 3 and 3 in the three lives, at 8 to 9 with `value`.
- **The setting kept is at the edge of what was tried** (shortest marks, highest cost). The eight are spent: what lies past it is not known, and is not looked for before the validation.
- **A failure of its own: nothing is chosen.** In the run whose causes are kept (`s07_bench2`, two lives a condition), 5 of the 9 needs `reward` left unmet ended so, and 7 of the 12 of the locked `value` life: no want wins in time; none of `unpaid`'s. Two wants of close weight holding each other is the likely cause; not traced.
- *Next:* four lives in the agent, then the validation seeds, whatever those four give: the plan sends both rules on once one has earned it.

## The validation (2026-12-26, the agent, seeds 12 to 19, 8 lives a condition, 16 needs, 8 with `frozen`)

`results/s07_2_agent_validation_gpu.json`, read by `experiments/emergent/s07_learned_errand/lives.py`.

| condition | lives learned | locked | needs met | acts a need, last six | seconds a need, last six | right want first, needs 1 to 5 | the same, last six | right wants leading by 1 mV, of 4 |
|---|---|---|---|---|---|---|---|---|
| **`value`** | **8 of 8**, from need 7.4 ± 0.4 on | 0 | 15.4 ± 0.3 of 16 | **4.00 ± 0.00** | 14.6 ± 0.5 | 0.38 ± 0.04 | **1.00 ± 0.00** | 3.9 ± 0.1 |
| `wired` (L128's order) | 8 of 8, from the first | 0 | 16 ± 0 of 16 | 4.00 ± 0.00 | 14.5 ± 0.5 | 1.00 | 1.00 | none learned |
| `unpaid` | 0 of 8 | 0 | 14.8 ± 0.3 of 16 | 19.2 ± 1.2 | 38.5 ± 2.2 | 0.15 ± 0.02 | 0.24 ± 0.02 | 0 ± 0 |
| `frozen` | 0 of 8 | 0 | 4.9 ± 0.4 of 8 | 28.7 ± 2.2 | 53.5 ± 3.1 | 0.14 ± 0.02 | 0.15 ± 0.03 | 0 ± 0 |

- **The bar is passed by `value`**: 8 lives of 8 (7 asked), none with `frozen`, and beyond `unpaid` seed by seed: the right want first 0.76 ± 0.02 more often, 15.2 ± 1.2 acts a need fewer.
- **Once learned, the errand is the wired agent's**: four acts, and the same time (14.57 ± 0.48 s against 14.52 ± 0.48, of which some 7 s on the way; the time over the way 7.50 ± 0.04 against 7.45 ± 0.03). Prediction 3 allowed some 0.1 to 0.2 s a choice more.
- **What learning costs**: some seven needs of trying, and 5 needs of 128 not met, all among the first five, given up at 90 s. No life fails; none keeps a useless act in its last six needs.
- **A habit no control had shown: without learning, the want just made is made again in the next situation** (0.62 of the time with `frozen`, 0.48 with `unpaid`, 0.10 with `value`). So "no preference" is not 0.25 here but some 0.15, and the comparison to hold is the one with `unpaid`. *Its cause, found in 2027: what the last race leaves in the choice, which fades within a second ([S18](s18_what_acts_need.md), "Where the habit comes from").*
- **What stays given**: which situation this is, the four wants, where to go, which effector does what. What is learned is 16 weights and four worths.

**Launched after this reading**: `reward` in the agent (seeds 0 to 3, then 12 to 19), then the report, once, on seeds 100 to 111, five conditions, 12 lives each. As the plan says, both rules go to the report since one has passed. Expected from the validation: 4.5 h of GPU, under 5 GB.

**How to read that table's file.** `results/s07_2_agent_validation_gpu.txt` says under every condition, `wired` included, that 128 of 136 questions "failed". It counts the needs with at least one measure in them (the want chosen, the acts, the seconds): these are written `expect None`, which
the tool takes for an answer that should have been none. It says nothing of the needs met. The protocol now names what is judged (`judge "met", "told"`) and gives a need abandoned its cause; the circuit is the same (fingerprint 49424b93cfc6). Files made after 6:52 on 2026-12-26 may have it, the report's will.

**A rival want survives at the store** (`value`, weights at the end of the 8 lives of the validation, mV).

| situation | lead of the right want over the next | least of the 8 lives |
|---|---|---|
| away from the thing, empty hands | 6.9 ± 0.2 | 6.2 |
| at the thing | 6.2 ± 0.1 | 5.8 |
| holding it, away from the store | 5.8 ± 0.1 | 5.4 |
| **holding it, at the store** | **3.5 ± 0.7** | **0.9** |

- In 4 lives of 8 (seeds 12, 13, 14, 18), wanting to take, which does nothing there, ends at 5.0 to 6.1 beside 6.7 to 7.7; in the 4 others the next want is at 2.1 to 2.3, about where all started. The right want is still the first one tried in each of the last six needs.
- Its cause is not traced: the store is not the situation worth most (4.0 to 4.5 at the end, against 4.8 to 6.0 for the one before it). *Predicted from the weights:* the errors a life makes once it has learned are useless acts at the store, not earlier. The one seen on the tuning seeds was (seed 3).
- Whether the rival grows or shrinks along a life is not known: the weights are read once, at the end. Owed, on the bench.

## `reward` in the agent (2026-12-26, tuning seeds 0 to 3, 16 needs, marks of 8 s, cost 0.0004)

| condition | lives learned | needs met | acts a need, last six | right want first, last six | lead at the thing, mV | lead at the store, mV |
|---|---|---|---|---|---|---|
| `reward` | 1 of 4 | 16 ± 0 of 16 | 5.6 ± 0.4 | 0.78 ± 0.03 | 3.2 ± 1.2 | 1.3 ± 1.6 |
| `value`, same seeds | 4 of 4 | 15.5 ± 0.3 of 16 | 4.1 ± 0.1 | 0.99 ± 0.01 | 6.0 ± 0.3 | 2.1 ± 1.1 |

- **It learns, beyond `unpaid`** (17.6 ± 3.4 acts a need fewer, the right want first 0.56 ± 0.04 more often), meets every need, **and keeps one or two useless acts**: prediction 2, as written before any run. In three lives a useless want is within 0.4 mV of the right one, both near the ceiling of 8.
- The bench flattered it (3 of 4 there): the setting was the best of eight on four lives.

## What the report is expected to give (written on 2026-12-26 before it started, seeds 100 to 111)

The bar for the claim is the one of the plan: at least 10 lives of 12 learned with the rule, none with `frozen`, and beyond `unpaid` seed by seed. From the validation and the tuning lives:

1. `value`: the order learned from need 6 to 9 on average; needs given up only among the first five; once learned, no more than 0.2 s a need over `wired`.
2. `reward`: needs met as often or more often, in fewer lives learned; what it keeps is one or two useless acts, at the thing or at the store.
3. The lead of the right want is least at the store, for both rules.
4. **The length of the walks.** The plan says `reward` depends on it (its mark has to outlast the errand) and `value` does not. The validation does not bear the second half out: `value` learned 0.59 ± 0.28 needs later for each second more in the mean walk (8 lives). For `reward`,
   0.61 ± 0.33 acts more a need for each second, on four lives. Both are read again in the report, 12 lives each; a slope within 2 errors of 0 says nothing either way.

## The validation of `reward` (2026-12-26, the agent, seeds 12 to 19, `results/s07_2_agent_reward_validation_gpu.json`)

| rule | lives learned | needs met, of 16 | acts a need, needs 1 to 5 | acts a need, last six | right want first, last six | seconds a need beyond the walk, last six |
|---|---|---|---|---|---|---|
| `reward` | **4 of 8** (7 asked), from need 4.8 ± 1.2 on | 15.9 ± 0.1 | **15.6 ± 1.7** | 4.8 ± 0.4 | 0.88 ± 0.05 | 8.6 ± 0.5 |
| `value` | **8 of 8**, from need 7.4 ± 0.4 on | 15.4 ± 0.3 | 24.3 ± 1.4 | **4.0 ± 0.0** | 1.00 ± 0.00 | 7.5 ± 0.0 |
| `reward` less `value`, seed by seed | -4 lives | +0.5 ± 0.2 | -8.7 ± 2.2 | +0.8 ± 0.4 | -0.13 ± 0.05 | |

- **The bar is not passed by `reward`.** It does learn from the reward: beyond `unpaid`, the right want is first 0.63 ± 0.05 more often and a need takes 14.4 ± 0.9 acts fewer.
- **The two rules fail differently, as prediction 2 said.** `reward` finds the way sooner and keeps useless acts, all of them at the store by the last six needs (39 useless tries of 39; from the sixth need on, 128 of 167): taking or going to the store again, just before the need is met,
  is probably paid nearly as much as using the key (not traced). `value` is slower at first and ends clean.
- **Over a whole life of 16 needs `reward` makes no more acts than `value`** (143 ± 16 against 178 ± 10; difference -35 ± 19): what it saves early it has not lost by then. In a longer life the order would turn: about 0.8 act a need. An estimate, not run.
- One need of 128 was not met, an act of it did not end (seed 12).
- The plan sends both rules to the report, which is running. The claim in lives learned is made there, not on these 8 (4 lives apart, all the same way).

## The check of the bench on Brian2 (written on 2026-12-26, before it runs)

The bench only (`1_bench`, 6,170 neurons, the same rule and situations, the agent's questions played by the protocol): a life of the agent (264,000 neurons) would take over 5 hours. So it says whether the *rule* depends on the simulator, not whether the agent does.

`value` and `unpaid`, 16 needs, 8 lives each on seeds 20 to 27, used nowhere before, on both simulators. *Agreement if:* at least 7 lives of 8 learned with `value` and none with `unpaid` on each; and no measure (need from which the order holds, acts and right want first over the last six needs, acts over the first three, needs met) is
over 3 standard errors apart, one at most over 2. Expected: 7 s of a core for a simulated second, some 3 h on eight processes, after S06's check.

**Read (all 16 lives of Brian2, `results/s07_1_bench_check_brian2_*.json`, against `results/s07_1_bench_check_gpu.json`): the learning agrees; the check is not passed, for one measure.**

| Seeds 20 to 27 | Brian2 | GPU | Apart, SE |
|---|---|---|---|
| `value`: lives that learn | 8 of 8 | 8 of 8 | |
| `value`: need from which the order holds | 8.62 ± 0.32 | 8.38 ± 0.46 | 0.4 |
| `value`: acts a need, last six; right want first | 4.00 ± 0.00; 1.00 | 4.00 ± 0.00; 1.00 | 0 |
| `value`: acts, first three needs | 34.8 ± 2.7 | 30.9 ± 2.2 | 1.1 |
| `value`: needs met | 15.38 ± 0.32 | 15.25 ± 0.16 | 0.3 |
| `unpaid`: lives that learn | 0 of 8 | 0 of 8 | |
| `unpaid`: acts a need, last six | 18.9 ± 1.2 | 19.6 ± 1.4 | 0.4 |
| `unpaid`: right want first | 0.22 ± 0.04 | 0.22 ± 0.03 | 0.1 |
| `unpaid`: acts, first three needs | 42.5 ± 1.0 | 35.0 ± 1.7 | **3.9** |
| `unpaid`: needs met | 15.25 ± 0.41 | 15.00 ± 0.19 | 0.6 |

**A gap on the first need, and a test of it (written on 2026-12-27, before its run).** With 14 of the 16 lives of Brian2 in, all measures agree but one: with `unpaid` the first three needs take 43.2 ± 1.2 acts on Brian2 and 35.0 ± 1.7 on the GPU, 4 standard errors apart, which the bar above does not allow. It sits in the first need, before any reward: 48.5 ± 3.5 acts against 28.9 ± 6.5 (8 lives each; a seed's first need is the same with `value` and `unpaid`, so the two conditions are one draw and not two). From the fourth need on: 20.5 ± 1.2 against 20.7 ± 0.9.
*The test:* the first need alone, `value`, on 24 new seeds (28 to 51), on both simulators. *A chance draw if* the two means are within 2 standard errors; *a real difference if* over 3, and its cause is then looked for before the check is called passed; between the two, undecided and said so. *Expected:* chance, since nothing has been learned yet and the later needs agree; but the eight lives give it 2.6 standard errors, so this is not a safe bet.

*Brian2's half is in (seeds 28 to 51, `results/s07_1_bench_first_need_brian2.json`): 29.0 ± 3.2 acts*, where its eight first lives gave 48.5. So Brian2 disagrees with itself: eight of these 32 lives drawn at random are that far from the others about 1 time in 400. Either the eight were a rare draw, or a life of one need is not the first need of a life of sixteen.
**To close the second reading (written on 2026-12-27, before it runs):** lives of one need on seeds 20 to 27, on both simulators. *Expected:* the numbers of the lives of sixteen, one by one, as a seed fixes its life: 50, 53, 26, 45, 55, 50, 57, 52 acts on Brian2 and 11, 11, 21, 27, 12, 44, 48, 57 on the GPU. If so the eight were a rare draw and the test on seeds 28 to 51 stands. If not, the short life is another life, that test does not speak for the check, and the cause is looked for first (what `NEEDS_MET` changes, or the commits between the two runs).

**Read (`results/s07_1_bench_first_need_*.json`): a chance draw, by the test as written.**

| First need, acts | Brian2 | GPU | Apart, SE |
|---|---|---|---|
| Seeds 28 to 51 (the test) | 29.0 ± 3.2 | 29.3 ± 3.2 | 0.1 |
| Seeds 20 to 27, again | the same eight numbers | the same eight numbers | |
| All 32 | 33.8 ± 2.9 | 29.2 ± 2.8 | 1.1 |

The lives of one need give back, on each simulator, the first needs of the lives of sixteen, so the test speaks for them. The eight of Brian2 were a rare draw, not another circuit. **What may be said:** the learning, the needs it takes and the lives without a reward agree on the two simulators; the one measure past the bar comes from the first need, where 24 new seeds find no difference. *What may not:* that the check met its bar as first written; it did not, on that measure.

## A longer life (written on 2026-12-26, before any run of it)

*Question:* the useless want that grew at the store in 7 lives of 12, does it stop once the order is learned, or does it climb until the life takes a useless act again?

*Why it could stop:* a want no longer chosen leaves no mark, so nothing pays it. *Why it could climb:* chosen now and then by noise just before the need is met, it is paid with the right one; its weight only comes down by the cost of being chosen. *Prediction:* it stops. With `value` the rival's weight moves by less than 0.5 mV in the mean between the
need from which the order holds and need 48; with `reward`, whose marks last 8 s, it goes on growing in the lives that keep a useless act.

1. **On the bench**: `value` and `reward`, tuning seeds 0 to 3, 48 needs, the weights read every 4 needs. It says how the rival moves, and claims nothing.
2. **In the agent**, once: `value` alone, 48 needs, the weights read every 8, seeds 112 to 123, never used by S07 (S06's bench used them; its circuit is another). *Bar:* at least 10 lives of 12 learn the order within 16 needs, and at most one of those takes more than 4.5 acts a need over its last six needs.
   Beside it: how many lives make a useless act after learning, at which need, and the rival's weight along the life. New seeds rather than longer lives of 100 to 111: the first 16 needs then repeat the report on 12 other lives. Expected some 950 s simulated a life, 2 to 2.5 h in all, timed on one life first.

### On the bench (2026-12-26, tuning seeds 0 to 3, 48 needs, `results/s07_1_bench_long_gpu.json`, read with `rival.py`)

| | `value` (4 lives) | `reward` (4 lives) |
|---|---|---|
| Lives learned at need 48 | 4 | 3 |
| Need from which the order holds | 8.5 ± 0.3 | 2.7 ± 0.3 (the 3 that learn) |
| Useless acts from need 9 on | none, in 160 needs | none in the 3 that learn; the fourth never learns |

**The order holds for 40 needs, and the prediction is wrong all the same: the rival does not stop.** In the last situation, holding the thing at the store, the strongest useless want goes from 5.52 ± 0.32 mV at need 12 to 6.03 ± 0.37 at need 48, up in the 4 lives; the three other situations do not move.
From the first reading after the order holds, the rise is 0.54 ± 0.06 mV, over the 0.5 written. Nor does it slow: +0.012 ± 0.001 mV a need between needs 12 and 28, +0.017 ± 0.002 between 32 and 48. No useless act was made meanwhile, so the reason given for its stopping (a want not chosen leaves no mark) does not hold: something marks it
without its being chosen. What does is not traced.

The right want's lead falls with it, from 2.03 ± 0.31 mV to 1.24 ± 0.28. *What it foretells, not tested:* at 0.015 mV a need, the lead at the store is gone some 80 needs later, and useless acts come back there first, in the lives with the smallest lead (seed 3: 0.71 mV at need 48).

With `reward` the prediction (growing in the lives that keep a useless act) cannot be told from four lives: one only is of that kind, and its wants already stand near their ceiling of 8 mV.

### In the agent (2026-12-26, seeds 112 to 123, run once, 48 needs, `results/s07_2_agent_long_gpu.json`)

**Every life learns the order, and two lose it again: the bar is missed.**

| | `value`, 12 lives | Bar |
|---|---|---|
| Lives that learn within 16 needs | **12 of 12**, from need 8.5 ± 0.4 on (7 to 11) | at least 10 |
| Of these, over 4.5 acts a need in the last six | **2** (8.2 and 7.7 acts) | at most 1 |
| Needs met | 567 of 576; the 9 given up are among the first three | |

The first half repeats the report on 12 new lives. The second half says what the report could not see:

- **The lives are of two kinds.** In 5, no other want ever grew at the store: the right one leads by 5.1 to 5.5 mV to the end, and no useless act is made. In 7, one did (taking in 6, coming back in 1), and it climbs in all 7: by 1.07 ± 0.13 mV from need 16 to need 48, some 0.03 mV a need, against 0.01 ± 0.00 in the 5 others. That is twice the bench's pace or more, and it does not stop.
- **The lead goes from 1.89 ± 0.26 mV at need 16 to 0.39 ± 0.23 at need 48** in these 7 lives, the right want losing 0.4 mV as well. Useless acts come back in 3 of them: from need 25 (seed 116, 16 needs of the last 24), from need 43 (117), and one at need 46 (119). At the reading nearest to the first of them the lead was -0.02, +0.21 and +0.04 mV.
- **No need is lost to it**: once the order is learned, all are met, with acts too many.

*What it foretells:* useless acts come back when the lead at the store is under some 0.2 mV; at the pace measured, most of the 7 lives would reach that by need 60. *What the bench had said:* the climb, and that the store is where it would break; it was too slow there to show a useless act.

So S07 learns its order and does not keep it by itself. What marks a want that is not chosen is looked for on the bench next.

### What marks a want that is not chosen (2026-12-26, bench, tuning seeds 0 to 3, 48 needs)

**It is marked in the race that chooses, not while the act lasts.** The four wants compete for some tens of milliseconds before one is open. A rival that has grown heavy fires about two spikes a cell there before it is silenced. At the store the act ends 200 ms after the choice, on the reward, and marks last 500 ms: the rival's are still there and are paid with the right one's.

| Seed | The rival at the store, need 12 to 48 | Its spikes a cell, in the race | Its spikes a cell, from the choice to the act's end | The right want's, race and after |
|---|---|---|---|---|
| 2 | 4.70 to 5.12 mV | 1.68 | 0 | 29 and 73 |
| 0 | 5.30 to 5.74 mV | 1.94 | 0 | 28 and 72 |
| 3 | 5.94 to 6.55 mV | 2.56 | 0 | 31 and 79 |
| 1 | 6.13 to 6.73 mV | 2.61 | 0 | 30 and 83 |

(Means over needs 13 to 48, `results/s07_1_bench_race_gpu.json`, 36 needs a life; the zeros are so at every need.) The heavier the rival, the more it fires and the more it gains: it feeds itself. In the three other situations no want not chosen fires in the race, their weights being under 2 mV.

*How it was found, a wrong cause first.* A first count, over the last 600 ms of the act, saw the rival fire 2.8 to 4.4 Hz and was read as a rival not quite silent while the act lasts (`results/s07_1_bench_creep_gpu.json`; this was written here, and told, as the cause). The window took in the race. The cure drawn from it, the others silenced once a want is open (`QUIET`), was run with its
prediction written before: a rival moving by less than 0.1 mV in each life. **It failed**: +0.39 ± 0.14 mV in the mean, a climb in 3 lives of 4, and in seed 0 the same life with the same rate (`results/s07_1_bench_quiet_gpu.json`; the order learned in 4 lives of 4, by need 10 at the latest, in none of 4 with the reward withheld). So the spikes came before the silence, and the two moments were counted apart.

*What follows.* Any rule where a spike or two of a loser counts as much as the winner's will let such a rival climb wherever the reward comes within the marks' life.

### A mark that needs a burst (written on 2026-12-26, before any run of it)

*The rule:* a spike of a want marks its synapses only when that cell has fired more than 5 times of late, itself counted, each spike counting for 50 ms (`burst`, `docs/netlang.md`; `GO_BURST` on the bench, 0 in all that is reported, where the circuit keeps its fingerprint). It is local: a cell sees its own spikes. The winner fires some 30 a cell in the race, a loser 2.
On Brian2 and the GPU it gives the same weights (`tests/test_gpu.py`). 5 is chosen from those counts, not tuned.

*Bench, `value` and `unpaid`, seeds 0 to 3, 48 needs. Expected:*

1. **The rival stops**: at the store it moves by less than 0.1 mV between needs 12 and 48 in each life.
2. **Where it comes from.** If the race is also where a rival first grows (early on the four wants weigh the same, and each race pays every loser a little), then no rival grows at all: every life is of the clean kind, its lead at the store 5 mV or so by need 16. If one still reaches some 5 mV early and then stops, its growth has another source: a useless act chosen and then paid with the right one.
3. **None learns with the reward withheld.**
4. **The cost**: the order holds at most two needs later than with the rule as it is (8.5 ± 0.3). More would be a price to state.

**Read (`results/s07_1_bench_burst_gpu.json`): the rival no longer moves, at no cost in needs.**

| | Rule as it is (`race` run) | A mark needs a burst |
|---|---|---|
| Lives that learn, `value` | 4 of 4 | 4 of 4 |
| Need the order holds from | 8.5 ± 0.3 (8 lives) | 8.3 ± 0.6 |
| The rival at the store, need 12 to 48 | +0.42 to +0.61 mV, 4 lives of 4 | **0.00 mV, 4 lives of 4** |
| Its spikes a cell in the race | 1.7 to 2.6 | 1.8, 0, 0.05, 1.2 |
| Lives that learn, `unpaid` | (0 of 4, `quiet` run) | 0 of 4, 25.5 ± 0.4 acts a need |

- 1, 3 and 4 hold. The rival fires as before where it is heavy, and is no longer paid for it.
- **2 does not hold as a whole.** In two lives no rival grows (2.0 mV, where it began: a lead of some 5 mV). In the two others one had reached 5.2 and 4.1 mV by need 12, then stops there. So the race makes a rival climb, but does not alone make it: its first growth comes from the needs before the order holds, most likely a useless act chosen, then paid with the right one after it (not traced).
- *What is left:* where a rival grew early, the lead stays at 2 to 3 mV for good, as the right want does not climb above its bound.

*In the agent, written before its run:* `value`, 48 needs, on the validation seeds 12 to 19, `GO_BURST` 5. Expected: 8 lives of 8 learn, none loses the order afterwards (of 12, 2 did with the rule as it is), no useless act once it holds, and the rival at the store moves by less than 0.1 mV from need 16 to 48 in each life (+1.07 ± 0.13 in 7 lives of 12).
*Held if* at least 7 of 8 learn and none loses it. `unpaid` beside it, 16 needs, on the same seeds: none learns. Only then is a report on new seeds asked for.

**Read, `value` (`results/s07_2_agent_burst_gpu.json`): every point expected holds.**

| Seeds 12 to 19, 48 needs | |
|---|---|
| Lives that learn | 8 of 8, from need 8.25 ± 0.56 |
| Acts a need, last six | 4.00 ± 0.00 |
| Needs met | 47.38 ± 0.26 of 48; the 5 given up are all among the first two of a life |
| Lives that lose the order afterwards | 0 of 8 |
| Useless acts once needs are met in 4 acts | 0 |
| Move of the rival at the store, need 16 to 48 | 0.00 mV in each life |

**`unpaid`, 16 needs, same seeds (`results/s07_2_agent_burst_unpaid_gpu.json`): 0 lives of 8 learn**, 19.02 ± 0.98 acts a need over the last six, the right want first 0.26 ± 0.02 of the time (chance is 0.25). Its lives are three times shorter than the rewarded ones, but these had learned by need 6 to 10. So the bar is met: 8 of 8 learn, none loses it, none learns unpaid.

- **What is left is as on the bench:** in 5 lives of 8 a rival at the store had already reached 4.0 to 5.4 mV by need 8, and stays there. The lead of the right want is 1.7 to 3.3 mV in those, about 5.5 in the three others. No life pays for it in 48 needs. How a rival grows that early is not traced.
- In one life a rival in situation 0 (nowhere yet, hands empty) goes from 0 to 0.84 mV after need 16, against 7.5 for the right want; the seven others do not move.
- *What this does not say:* these are validation seeds, and the comparison with the earlier rule (2 lives of 12 lost the order) is across other seeds.

## How far each value can move (written on 2026-12-26, before any run of it)

On the bench, tuning seeds, 16 needs: each value of the learned part moved by ±20 %, one at a time, `value` at each move and `unpaid` too for the values of the signal, since S06's leak showed only there. Read as before: lives learned, and the right want first against `unpaid`, seed by seed.

*Prediction:* the hold of `better` (`better.until`, 12) loses both ways: 9.6 is next to 9.5, which fires on standing, and 14.4 next to 14, which misses small rises; so it is also tried at ±10 %. The rates (`eta`), the costs and the traces hold at ±20 %. *What would count as lost:* two lives of four or more not learned, or, with two seeds, both; or `unpaid` learning in any life.

**Read (`GO_BURST` 5, seeds 0 and 1, `results/s07_1_bench_moves_gpu.json`, 58 moves, 192 lives): the part that chooses holds everywhere, the signal does not.** Without a reward the signal stays silent at every move of it, on two seeds: at most 1.8 Hz, in at most 12 acts of a life's 280 to 390, the worths within 0.02 of their start, and no life learns. (74 lives, but 57 of the 72 moved ones are the as-written life of their seed to the last read, since the value moved never comes into play when nothing is paid. The moves of the choice were not run unpaid.)

| Moved | Moves | Lost (both lives) | One life of two |
|---|---|---|---|
| The choice and its marks (`GO_*`, `ETA`, `COST`, `TRACE`, `DIP`, `W_*`), the burst at 4 and 6 included | 22 | none | none |
| The signal and the worths | 36 | `BEFORE` 13.2 and 14.4, `LATE` 0.0768, `LATELY_ON` 3, `BEFORE_ON` 3, `RISE` 16, `PAID` 48, `V_TRACE` 400 | `LATE` 0.0512, `ETA_V` 0.00048 |

- **The losses point one way: a signal that is too weak.** More of what holds `better` back (`BEFORE`, `BEFORE_ON`, `LATELY_ON`) or less of what drives it (`RISE`, `PAID`) loses; the opposite move of each holds. The values as written sit near that edge. For `BEFORE` the window is some 5 % each way: at 11 `better` stands at 89 Hz in a situation worth 4 to 6 (table of the hold), at 13.2 both lives are lost, so it holds from about 11.5 to 12.5 (the ends are read between those points, not measured).
- **They cannot simply be moved away from it.** At `BEFORE` 10.5 `better` goes on at 154 Hz in a situation worth much where nothing changes (table of the hold, above), which 16 needs on the bench do not show. So the window is narrow on both sides: too weak and a small rise is missed, too strong and standing still is paid.
- *How it fails:* most lost lives are met every time and stay at 8 to 20 acts, as a life half learned. `V_TRACE` 400 and `ETA_V` 0.00048 are late: their last four or five needs take 4 acts. One life locks (`LATE` 0.0512, seed 0: some 70 acts a need, 12 needs given up in a row).
- **What that control cannot show:** a situation is worth much only in a life that is rewarded, so standing still can be paid only there. One life shows it. At `LATE` 0.0512, seed 0, the agent at the thing with empty hands wants `go` again and again, which changes nothing, and `better` pays it 297 Hz each time (780 of its last 791 acts): its want climbs to 7.4 mV, over the right one's 6.6. Too strong, the signal teaches to stay.
- **What a loss looks like in the signal** (`margin.py`: `better` over the 300 ms after an act, once a first need has been met, two lives a cell):

| | after `go`, `take`, `back` when they are the step forward, Hz | after an act that changes nothing |
|---|---|---|
| As written, bench | 3 ± 1, 20 ± 2, 19 ± 2 | 0 (138 acts) |
| The seven moves lost with a weak signal, `V_TRACE` apart | 0, 0, 0 to 8 | 0 |
| `V_TRACE` 400, `ETA_V` 0.00048 (late) | 0, 5 to 10, 16 to 19 | 0 |
| `BEFORE` 10.8 | 53 ± 4, 71 ± 0, 48 ± 8 | 0 (107 acts) |
| `LATE` 0.0512 | 228, 145, 196 | up to 315, 91 % of 920 acts over 50 |
| As written, in the agent (8 lives of 48 needs, seeds 12 to 19) | 38 ± 0, 47 ± 1, 37 ± 0 | 0 (575 acts) |

  So the step next to the reward is taught at most moves and the first ones are not, once the rise they bring falls under the threshold: the order is lost from its beginning. One life pair does without it (`WORTH_ON` 2.4: 0 Hz after `go`, both learn). On the bench as written `go` has almost no margin; in the agent's lives it has more.
- *Against the prediction:* `BEFORE` up was foreseen, `BEFORE` down (9.6) holds where a loss was foreseen; "the traces hold" is wrong for the worths' trace.

**Owed, after the report (written on 2026-12-27, before any run): the strong side over a longer life.** On the bench, tuning seeds, 48 needs, `value`: `BEFORE` 10.8 and 9.6, `LATE` 0.0512, `LATELY_ON` 2, `BEFORE_ON` 2, `RISE` 24, `PAID` 72. Read: whether an order once learned is kept, and `better` after an act that changes nothing. *Expected:* the learned order is kept at `BEFORE` 10.8, `LATELY_ON` 2, `BEFORE_ON` 2 and `PAID` 72, since a life that makes no useless act gives the fault nothing to pay; at `LATE` 0.0512, and in some lives at `BEFORE` 9.6 and `RISE` 24, a want that changes nothing is paid and the life locks. *Added on 2026-12-28, still before any life:* a life stops once it has made 700 acts in all (`MOST_ACTS`; as written a life of 48 needs makes some 290, an unpaid one 1,100), since the memory a life takes grows with its acts; one that stops there is counted as locked.

*Added on 2026-12-28 with the run started and none of its lives read or saved yet, from S08's seed 17 (its doc, last section):* does a weak signal move a want? The burst rule asks for a burst of the wanting cells, not of `better`. *Expected:* yes. Where a life makes 20 or more acts in a row that change nothing, in a situation worth over 4, with `better` between 1 and 7 Hz on average, the want repeated ends at 4 or more (it starts at 2). If no life makes such a run, the bench does not answer.

**Not run on 2026-12-28** (run since: below). Started at 12:18 and stopped after 8 minutes, its first 8 lives not finished and nothing kept, because the GPU went to the next threads. *Command:* `GO_BURST=5 NEEDS_MET=48 MOST_ACTS=700`, `python experiments/emergent/s07_learned_errand/moves.py run OUT.json --seeds 0:4 --batch 8 --set "BEFORE=10.8,BEFORE=9.6,LATE=0.0512,LATELY_ON=2,BEFORE_ON=2,RISE=24,PAID=72"` (32 lives, each stopped once it has made 700 acts). *Estimate, not measured:* 1 h to 2 h 40 of GPU by how many lives lock, under 5 GB (3.2 GB when stopped).

**Read on 2026-12-30** (`results/s07_1_bench_strong_gpu.*`; the command above in one batch of 32 lives on a rented RTX 3090: 11 minutes, $0.05).

| `value`, 48 needs, 4 lives | order learned and kept to the end | from need | acts that change nothing | `better` after them, Hz (highest) | `better` after an act forward |
|---|---:|---:|---:|---:|---:|
| as written | 4 of 4 | 8.2 ± 0.6 | 397 | 0 (0) | 34 |
| `BEFORE` 10.8 | 4 of 4 | 6.0 ± 0.4 | 350 | 0 (0) | 86 |
| `BEFORE` 9.6 | 4 of 4 | 4.8 ± 0.2 | 248 | 0 (0) | 209 |
| `LATE` 0.0512 | **3 of 4** | 5.0 ± 0.0 | 948 | 196 (346) | 263 |
| `LATELY_ON` 2 | 4 of 4 | 5.5 ± 0.3 | 342 | 0 (0) | 55 |
| `BEFORE_ON` 2 | 4 of 4 | 5.2 ± 0.2 | 306 | 0 (0) | 65 |
| `RISE` 24 | 4 of 4 | 5.2 ± 0.2 | 332 | 0 (0) | 175 |
| `PAID` 72 | 4 of 4 | 6.2 ± 0.2 | 356 | 0 (0) | 40 |

- **An order once learned is kept, on the strong side too:** in the 31 lives that learn it, no need after it takes more than four acts or is lost, up to need 48.
- *Foretold and seen:* kept at `BEFORE` 10.8, `LATELY_ON` 2, `BEFORE_ON` 2 and `PAID` 72 (16 lives of 16). At `LATE` 0.0512 a life locks (seed 0): from need 5, at the thing with empty hands, it wants to be at the thing, some 70 times a need, and `better` fires at some 296 Hz after each, as after a good act. That want ends at 7.3 against 6.6 for the right one. It is stopped after 727 acts, 4 needs met of 13.
- *Foretold and not seen:* `BEFORE` 9.6 and `RISE` 24 lock no life (0 of 8), and pay no useless act, though `better` after a good act is five to six times as strong there as written. So it is not a strong signal that locks a life but one that no longer falls silent when nothing changes.
- *As a law:* the fault is there from the start or not at all. It takes the life before the order holds; no life that had learned was lost to it later.
- *Does a weak signal move a want?* Not answered: no life made 20 such acts in a row with `better` between 1 and 7 Hz. After an act that changes nothing it was either 0 or near 300.

## The report of marks that need a burst (written on 2026-12-26 before it runs, the agent, seeds 124 to 135)

**It runs only if the table above allows it**: with `GO_BURST` 5, no unpaid life learns at any move, and the value of the burst itself holds at 4 and at 6. If one of the two fails it is not started: four report seeds are left for this circuit after it (136 to 139), so the rule reported has to be the one kept.

| Condition | Needs | What it is for |
|---|---|---|
| `value`, `GO_BURST` 5 | 48 | the claim: an order learned and kept |
| `value`, `GO_BURST` 0 | 48 | the lesion of what is added, on the same seeds, so that "kept, where it was lost" is said seed by seed |
| `unpaid`, `GO_BURST` 5 | 16 | the reward withheld |

`wired` and `frozen` are not run again: the burst changes only which spikes mark a plastic synapse, and neither learns. The time once learned is compared with the `wired` value already reported, so across seeds.

*Bar:* at least 10 lives of 12 learn within 16 needs; of those, at most one is over 4.5 acts a need in its last six needs of 48; no `unpaid` life learns, and `value` is beyond it, seed by seed, by more than 2 standard errors on the right want first (needs 11 to 16 of both).

*Expected:* 12 of 12 learn, from need 8 to 9, none loses the order, none learns unpaid.

*The lesion, a measure and not a bar:* the move of the rival at the store from need 16 to 48, with and without the burst rule, seed by seed. Expected: 0.0 mV with it in every life; without it some +0.6 mV on average (7 lives of 12 moved by 1.07 before), and 1 to 3 lives of 12 that make useless acts again. If none does without the rule either, the report shows a rival that stops and not an order kept that would have been lost, and says so.

*A measure and not a bar (added on 2026-12-27, before any of these lives is run or read):* `margin.py` on the three runs, `better` after an act that moves the errand forward against after one that changes nothing, by situation. Expected as in the validation lives: 37 to 47 Hz against 0.

*Cost:* some 1 h 40 for each long run and 1 h 20 for `unpaid`, 5 GB, one after the other on the GPU.

**Read, two runs of three (`results/s07_2_agent_burst_report_{burst,unpaid}_gpu.*`, seeds 124 to 135): every line of the bar is met.** The run without the burst rule, a measure, follows.

| | Bar | `value`, 48 needs | `unpaid`, 16 needs |
|---|---|---|---|
| Lives that learn within 16 needs | at least 10 of 12; none unpaid | 12 of 12, from need 7.42 ± 0.34 (6 to 9) | 0 of 12 |
| Learned, and over 4.5 acts a need in the last six | at most 1 | 0 | |
| Acts a need, the last six | | 4.00 ± 0.00 | 17.29 ± 0.72 |
| Right want first, needs 11 to 16 | apart by more than 2 SE, seed by seed | 1.00 ± 0.00 | 0.26 ± 0.02 |

- **Seed by seed the right want is first 0.74 ± 0.02 more often with the reward**, 0.62 in the closest pair.
- **No life loses the order:** from need 10 on, every need of every life takes four acts. The rival at the store moves by 0.00 mV after the order holds, in 12 lives of 12.
- **The signal** (`margin.py`): 37 ± 1, 48 ± 0 and 36 ± 0 Hz after the act that moves the errand forward (go, take, back), 0 after 934 acts that change nothing.
- **Needs not met:** 4 of 576, all the first or second of a life, before anything is learned; unpaid 10 of 192.
- **Unpaid, the acts still fall**, from some 38 a need over the first three to 17. No want gains by it: at the thing and at the store the four weights wear down together (from 2 mV to 0.5 to 1.4 by need 16), to zero on the way. The first needs do worse than chance, as noted above; the cause was not known then: it is the wear of the walks, measured on S13's bench.

**Read, the lesion (`results/s07_2_agent_burst_report_noburst_gpu.*`, same seeds, 48 needs, `GO_BURST` 0): 12 of 12 learn as soon (need 7.67 ± 0.19), and 4 of 12 lose the order.**

![Acts a need and the rival at the store, along 48 needs, with and without the rule](s07_kept_order.png)

*A thin line a life, the same 12 seeds on each side. Blue: lives that keep the order; orange: the four that lose it. Below: how strongly the most wanted wrong act is wired at the store, read every 8 needs; grey, the right one. Drawn by `figure.py kept`.*

| Same 12 seeds, 48 needs | With the rule | Without |
|---|---|---|
| Lives that learn | 12 | 12 |
| Lives with a need over four acts, or not met, once the order has held six needs | 0 | 4 (seeds 124, 127, 130, 131, from need 37, 36, 37 and 24) |
| Acts a need, needs 17 to 48 | 4.00 ± 0.00 | 5.07 ± 0.80 |
| Needs not met after the order held | 0 | 11, 10 of them in one life |

- **Four losses were more than foretold (1 to 3).** The order is kept by the rule and not only not lost by luck, as far as 12 seeds can say: 4 of 12 against 0 of 12 is p = 0.09 (Fisher, two-sided). With the lives of 48 needs run before (2 lost of 12 without, 0 of 8 with, other seeds), 6 of 24 against 0 of 20, p = 0.02; that sum was not foretold.
- **The measure foretold was a poor one.** The move of the rival at the store from need 16 to 48 is +0.30 ± 0.42 mV without the rule (expected +0.6), 0.00 with it: a rival that wins makes useless acts and is worn down again (−3.8 mV in seed 124), so its end says little. *Chosen after the lives were read,* its climb from need 16 to its highest later reading, which that fall does not spoil: +0.70 ± 0.20 mV more without the rule, seed by seed (7 lives of 12 by some 0.8 mV or more, the others by 0.1 at most, none the other way), and 0.00 with it in 12 lives of 12.
- **What the rival does before that has a law.** It climbs only where it was already high once the order was learned: 4.3 mV or more at need 16 in 7 lives, +0.2 to +0.5 mV every 8 needs; in the 5 where it was at 2.5 or less it does not move. The 4 lives lost are 4 of those 7, once it comes within some 0.5 mV of the right want (about 7 mV). *Foretold by it:* the other three (128, 129, 135; at 6.0, 5.1 and 6.6 mV at need 48) would lose the order in a longer life.
- With the rule a rival can also be high at need 16 (4.2 to 4.8 mV in 6 lives), and stays there. Why it grows before the order holds is not traced.
- `better` is silent there too after an act that changes nothing (10 Hz at most over 1,364 acts): the loss comes from the marks, not from the signal.

## Is the narrow window the bench's or the circuit's? (written on 2026-12-27, before any of these runs)

On the bench the hold of `better` works from about 11.5 to 12.5 only. But the bench has almost no margin after `go` (3 Hz as written) where the agent has 37: the agent as written looks like the bench with `BEFORE` some 1 mV lower. So the ±20 % read on the bench may not be the agent's.

*Run:* the agent, `value`, `GO_BURST` 5, validation seeds 12 to 15. `BEFORE` 13.2 and 14.4 over 16 needs; 10.8 and 9.6 over 48, where standing still has time to be paid. As written (12), the same four seeds are already run over 48 needs: 4 of 4 learn and keep the order. No report seed.

*Expected:*
1. The agent's window is the bench's moved up by some 1 mV, not a wider one. At 13.2, lost on the bench, at least 3 lives of 4 learn, `better` after `go` at 3 to 10 Hz instead of 37. At 14.4 at most 1 of 4 learns.
2. At 10.8 all learn; `better` begins to fire after acts that change nothing in a situation worth much. At 9.6 it does so at over 100 Hz, and at least 1 life of 4 locks on a useless act or loses its order in 48 needs.

*What it would say.* If 13.2 and 10.8 both hold and are kept over 48 needs, the window is ±10 % in the agent and the limit written in `docs/limits.md` is the bench's. If one of them fails, the signal is as narrow in the agent, and a sturdier one is the next thing to build on this line. Four lives a value: a loss seen is a loss, a value that holds is only not seen to fail.

### Read (2026-12-27, validation seeds 12 to 15, GPU): the window is as narrow in the agent

(`results/s07_2_agent_before_{13_2,14_4,10_8,9_6}_gpu.*`, `margin.py`.)

| `BEFORE` | Needs a life | Learn | Order holds from need | Right want first, last six | `better` after `go`, `take`, `back`, Hz | After an act that changes nothing |
|---|---|---|---|---|---|---|
| 14.4 | 16 | 0 of 4 | | 0.59 ± 0.03 | 0, 0, 1 ± 0 | 0 (639 acts) |
| 13.2 | 16 | 0 of 4 | | 0.74 ± 0.04 | 0, 2 ± 1, 11 ± 0 | 0 (497 acts) |
| 12, as written (seeds 12 to 19, already run) | 48 | 8 of 8 | 8.3 ± 0.6 | 1.00 ± 0.00 | 38, 47, 37 | 0 (575 acts) |
| 10.8 | 48 | 4 of 4 | 6.3 ± 0.5 | 1.00 ± 0.00 | 95, 107, 71 | over 50 Hz after 58 % of 551 acts |
| 9.6 | 48 | 1 of 1 (three lives owed) | 17 | | 221, 231, 142 | over 50 Hz after 99 % of 499 acts |

- **Corrected the same evening: the margin grows with the life, and this table sets lives of 16 needs beside lives of 48.** Over the same 16 needs and the same four seeds, `better` after `go`, `take`, `back`:

| `BEFORE` | Hz, needs 1 to 16 | Hz, needs 9 to 16 | Come to the order by need 16 (six needs in a row) |
|---|---|---|---|
| 13.2 | 0 ± 0, 2 ± 1, 11 ± 0 | 0 ± 0, 4 ± 1, 15 ± 0 | 0 of 4 |
| 12 | 9 ± 2, 30 ± 2, 30 ± 1 | 18 ± 5, 51 ± 4, 33 ± 1 | 4 of 4 |
| 10.8 | 59 ± 2, 76 ± 1, 58 ± 3 | 107 ± 7, 120 ± 3, 69 ± 4 | 4 of 4, from need 5 to 7; 2 of 4 by `learned`, the last six of the 16: seeds 12 and 13 lose need 13 |

  The reading does not change: 13.2 fails where 12 learns, on the same seeds and needs. But the margin after `go` at that age is 9 Hz as written, not 38; and the bench's 3 Hz (16 needs) set against the agent's 38 (48 needs) was mostly the length of the lives, which is why the wider margin of the agent foretold wrongly.
- **Weaker by 10 %, the first step is no longer taught.** Foretold at 13.2: 3 lives of 4 and 3 to 10 Hz after `go`. Read: none, and 0 Hz. It may be late rather than lost: three lives of the four end with their last two or three needs in 4 acts, and `learned` asks for six; 16 needs do not say.
- **Stronger by 10 %, all learn as soon as before and end with the order, but standing still is paid.** In three lives of the four, once the order holds, one or two needs are lost whole (5 needs of 192): at the store with the thing in hand, the situation worth most, the agent wants again what changes nothing, 60 to 68 times, and `better` pays it some 110 Hz each time, until the need's time is over. The next need goes right. Foretold: `better` firing there; the needs lost were not foretold at this value.
- **At 9.6 the one life kept** loses eight needs in a row so (needs 9 to 16), then holds the order to need 48. One lock in four lives was the prediction, so it stands. The three other lives were killed by their memory limit (a life that locks makes many times the acts); they are run again over 24 needs, for how often it happens.
- **So the narrow window is the circuit's, not the bench's.** The agent's margin after `go`, over the same 16 needs (9 Hz against 3 on the bench), does not widen it. The two sides are not alike: too weak, the order is not learned in time; too strong, it is learned, and some needs are lost in the most valued situation. *As a law:* the needs lost come where a situation is worth most, and grow with the signal's strength.
- **A sturdier signal is the next thing to build on this line**, by what was written before the run. Nothing in S07's reported circuit is changed.

*An idea for that follow-up, not a plan, nothing run:* `better` after `go` falls about in a line with `BEFORE` (some 220, 95, 38 and 0 Hz at 9.6, 10.8, 12 and 13.2), and standing still is silent only from some value between 10.8 and 12. So the window is what separates the smallest rise the signal has to see from no rise at all: its width is the first step's share of the worth. Two ways out follow. Worths that fall off more steeply from the reward would widen the window, not remove it. A hold that sets itself, learned so that `better` is silent while nothing changes, as S02 learned its tone from inside, would do without a value to place.

### At 13.2, late or lost? (written on 2026-12-27, before the run)

*Run, if the night allows, last in the queue:* `BEFORE` 13.2 over 48 needs, `value`, `GO_BURST` 5, seeds 12 to 15. Read with `stretches.py`, by six needs from where the order holds. As written `go` is almost unpaid when the order comes to hold (0 Hz in the six needs before, 4 ± 1 in the six after, 49 to 56 later), so its silence in 16 needs does not say the order cannot be learned. *Expected:* late, not lost: at least 3 lives of 4 come to hold the order, from need 15 to 25, since the acts next to the reward are learned first and what is left to find is only the first. But `better` after `go` stays under 5 Hz to the end, so the first act is held by its lead alone and at least one life lets it go again. *Lost* if two lives or more never hold six needs in a row.

