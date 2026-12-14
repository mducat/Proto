# Experiment L79: facts found by trying (`experiments/lif/11_puzzles/l79_facts_by_trying/`)

In L76 to L78 every fact was shown: the map, where things are, and which key opens which door. A reader can say
the puzzle is a search in a table written by hand. Here the fact that matters is not shown. The network is told the
goal and the definition as before, sees the map and where things are, and has to find which key opens the door by
trying keys on it; when the door opens it writes the fact itself, and the fact then serves as a fact shown does.
Keys that open nothing are added, one to three, so that the cost of not knowing can be read against their number.
600,670 neurons, on `lib/puzzle` (the parts L76 to L78 shared, put in a library for this experiment).

## The world and what is told

L76's ring of eight places round a centre. One door on the ring; one to four keys that look alike (one object), each
at its own place, of which one opens the door, its rank among them drawn. The tour shows the places, the door at
its place and each key at its place, each key seen as a thing that can be taken (`takeable`, an input of the world
while the key is shown, as `barrier` is). Nothing says what a key opens. The definition (`new` = `opened by`, `at`)
and the goal (the door, `at`) are told once.

The world's rules, in the protocol: at a key's place the key is taken (`gained`); at the door with the right key in
hand the door opens (`opened`); at the door without it the way is shut and the door is seen (`blocked`, `barrier`).
The agent keeps the keys it took.

## What the network does

An attempt is L78's: an object recalled, the slots filled, the loop run, then a wave and a walk to the token the
loop ended on. Four things are added (`circuit.net`):

- **It does not know, and says so** (`stuck`). The name asked of the door reaches nothing, its definition is
  loaded, `opened by` reaches nothing either: the loop ends with a relation still to ask. In the library the loop
  could not end there (the end is held off while a definition comes in, until its first step is taken); a relation
  of the definition given up now ends the wait. The protocol reads `doubt` (as it reads the wave's front) and, when
  it holds, gives one more tick, `choose`.
- **A key to try** (`loose`, `spent`, `trying`). Every token of a thing that can be taken and that the door did not
  refuse competes by vetoes, the first one seen winning, as a token is recruited. It becomes the current token, the
  slot takes `at`, and the loop answers with its place. The token is marked as the one tried.
- **A key refused is kept** (`spent`). The way shut again (`blocked`) with a key tried marks that key: it is out
  of the next choice.
- **The fact is written** (`hoped`, `proving`). The token that barred the way and for which something is held
  (`hoped`, set when the key is taken) stores, when the world says `opened`, the identity of the token tried,
  permuted by the key of `opened by`, into its second store: the link a fact shown would have written there, by
  the same write. Nothing else tells the two apart afterwards.

With nothing lost, with the right key the j-th seen:

| attempt | asked by the network | answer | the world |
|---|---|---|---|
| 1 | the door: `at` (the goal) | the door's place | shut |
| 2 | the door: `new`, not known; a key chosen: `at` | key 1's place | key 1 taken |
| 3 | the door: `at` | the door's place | shut again: key 1 refused |
| ... | | | |
| 2j | the door: `new`, not known; key j chosen: `at` | key j's place | key j taken |
| 2j + 1 | the door: `at` | the door's place | opened: the fact written |

A second episode then starts in the same world, the door shut again, the keys back at their places, the agent
elsewhere, the goal told again, the keys refused forgotten (`clear_goal`). Only the link written can save the
search: door (shut), `new` computed from the definition through that link, key taken, door (opened), three attempts.

Conditions: `1 key` to `4 keys` (the number of keys is the protocol's; one circuit); `told` (four keys, the fact
shown as in L76); `no trace` (three keys, the keys refused are not kept); `no fact written` (three keys, the
world's `opened` does not reach the door's token). The second episode is run for `3 keys` and `no fact written`.

Two comparisons are computed, not simulated, on the same worlds: `ideal`, the attempts of a search with no repeat
(1 + 2 x the rank of the right key, n + 2 on average for n keys), and a search with no memory of what it tried,
which draws a key at random each time (2n + 1 on average).

## Results

The twenty report seeds (100 to 119, the worlds L77 and L78 ran), on the GPU, each condition run alone;
`results/l79_facts_by_trying_gpu.txt`. Means with their standard error over the seeds (over the episodes solved for
the attempts, over the questions answered for the times). Not checked on Brian2.

| condition | solved | attempts | search with no repeat | no memory (2n + 1) | says `not known` rightly | key chosen right |
|---|---|---|---|---|---|---|
| 1 key | 0.80 ± 0.09 | 3.00 ± 0.00 | 3.00 ± 0.00 | 3 | 1.00 ± 0.00 | 0.95 ± 0.05 |
| 2 keys | 0.95 ± 0.05 | 4.05 ± 0.24 | 4.10 ± 0.23 | 5 | 1.00 ± 0.00 | 0.95 ± 0.05 |
| 3 keys | 0.95 ± 0.05 | 5.53 ± 0.37 | 5.40 ± 0.37 | 7 | 1.00 ± 0.00 | 0.95 ± 0.05 |
| 4 keys | 0.75 ± 0.10 | 5.67 ± 0.57 | 5.80 ± 0.53 | 9 | 1.00 ± 0.00 | 0.95 ± 0.05 |
| told (4 keys) | 0.85 ± 0.08 | 3.00 ± 0.00 | 5.80 ± 0.53 | | 1.00 ± 0.00 | |
| no trace (3 keys) | 0.20 ± 0.09 | 3.00 ± 0.00 | 5.40 ± 0.37 | | 1.00 ± 0.00 | 0.48 ± 0.07 |

(The attempts are over the episodes solved, the search with no repeat over all twenty worlds: with four keys the
episodes lost are the longer ones, which a longer episode has more chances to be.)

The second episode, in the same world (three keys):

| condition | first solved | second solved | its attempts | in three attempts |
|---|---|---|---|---|
| 3 keys | 0.95 ± 0.05 | 0.84 ± 0.09 | 3.00 ± 0.00 | 0.84 ± 0.09 |
| no fact written | 0.95 ± 0.05 | 0.42 ± 0.12 | 4.25 ± 0.37 | 0.16 ± 0.09 |

Times of a question (ms, `3 keys`): the goal 1014 ± 11; `not known` 1380 ± 57; the place of the key chosen 1007 ±
12; the name computed from the definition through the fact the network wrote 2249 ± 38 (through a fact shown, `told`:
2268 ± 16). An attempt's wave takes 13.5 ± 1.0 s and its walk 1.5 ± 0.1 s; a puzzle with three keys 77 ± 4 s.

What the numbers say:

- **Trying costs what a search with no repeat costs.** The attempts follow that search on the same worlds, key by
  key (3.00, 4.05, 5.53, 5.67 against 3.00, 4.10, 5.40, 5.80), under the 2n + 1 of a search that forgets what it
  tried. Without the mark on the keys refused (`no trace`) the first key is taken again each time: only the worlds
  where the first key opens are solved (0.20, in three attempts), and the key chosen is the one expected half the time.
- **A fact found serves as a fact shown.** Once written, the second episode takes three attempts every time it is
  solved (0.84), as `told` does, and the name is computed through it in the time a fact shown gives (2249 against
  2268 ms). Without the writing the second episode is a search again (0.16 in three attempts: the worlds where the
  first key opens).
- **Not knowing is said, and sooner than an answer.** Every question about what bars the way with no fact held ended
  as `not known` (1.00), in 1380 ms, against 2249 ms for the same question answered: the definition's first relation
  reaches nothing and the loop ends there.

Predictions, as the circuit gives them: the number of attempts grows by one for two keys more on average (n + 2),
and by two per key for the rank of the right one; `not known` comes about 0.9 s sooner than the answer computed and
does not depend on the number of keys; a fact found once is used at the cost of a fact told, with no sign of how it
was got; an agent that loses the mark on what it tried perseverates on the first candidate instead of drawing at
random.

What is lost: of the 225 questions of `3 keys`, 18 failed, 17 with no cause the protocol names (6 goals, 4 fetches,
3 `not known`, 3 second episodes, 1 first); the episodes not solved are walks and waves that end early, as in L76
to L78 (0.81, 0.75), more of them with four keys since an episode is longer (0.75) and, with one key, a sample of
twenty (0.80 ± 0.09). Not traced further here.

## The same on links held in synapses (`synaptic/`, L79.synaptic)

L80's store (a token's links as synapses from its two ports onto layers every token shares, written whole by three
signals) in place of the latches: 240,850 neurons against 600,670, about three times faster to simulate. The
circuit is not L79's with a store swapped: the library under it, `lib/puzzle_synaptic`, is written anew for
reading, in one file on the map and its walk (`lib/map_plan_shared`), where `lib/puzzle` stacks L70 to L78 as they
were written. Conjunctions are the language's `a & b` (no pair of named negations), a population is named by what
it stands for (`obstacle`, `last_met`, `word`, `to_ask`, `asked_from`, `key_tried`, `key_refused`), and the guards
on the walk's timing are one part at the end. The fact found is written as every link is: its pattern on the second
store's layer, the obstacle's port opened by `proven`.

The same twenty worlds, `results/l79_facts_by_trying_synaptic_gpu.txt`:

| condition | solved, latches | solved, synapses | attempts, synapses | `not known` rightly | key chosen right |
|---|---|---|---|---|---|
| 1 key | 0.80 ± 0.09 | 0.85 ± 0.08 | 3.00 ± 0.00 | 0.90 ± 0.07 | 0.94 ± 0.06 |
| 2 keys | 0.95 ± 0.05 | 0.90 ± 0.07 | 4.11 ± 0.24 | 0.95 ± 0.05 | 0.95 ± 0.05 |
| 3 keys | 0.95 ± 0.05 | 0.85 ± 0.08 | 5.24 ± 0.42 | 0.97 ± 0.02 | 0.95 ± 0.05 |
| 4 keys | 0.75 ± 0.10 | 0.85 ± 0.08 | 5.94 ± 0.62 | 0.95 ± 0.03 | 0.93 ± 0.05 |
| told (4 keys) | 0.85 ± 0.08 | 0.95 ± 0.05 | 3.00 ± 0.00 | 1.00 ± 0.00 | |
| no trace (3 keys) | 0.20 ± 0.09 | 0.25 ± 0.10 | 3.00 ± 0.00 | 0.97 ± 0.02 | 0.53 ± 0.07 |

| second episode | first solved | second solved | its attempts | in three attempts |
|---|---|---|---|---|
| 3 keys | 0.85 ± 0.08 | 0.94 ± 0.06 | 3.00 ± 0.00 | 0.94 ± 0.06 |
| no fact written | 0.85 ± 0.08 | 0.53 ± 0.12 | 3.89 ± 0.35 | 0.29 ± 0.11 |

The two circuits are level: over the four numbers of keys, 0.86 of the episodes solved on synapses and 0.86 on
latches, each condition within its standard errors. The three claims hold (the cost of a search with no repeat; the
fact found used in three attempts, 0.94 against 0.29 without the writing; `not known` in 1422 ± 76 ms against 2003 ±
54 ms for the name computed). The questions are answered sooner than on latches (the goal in 895 ± 11 ms against
1014, the name computed in 2003 against 2249): a token's links are on the layers as soon as it is chosen, where a
latch store is read once the relation is asked. One thing is worse: `not known` is said on 0.90 to 0.97 of the
questions with no fact, against 1.00 on latches; on the others the loop ends in about 1.1 s as if answered (the name
asked reaches a token). Not traced.

A first run of this circuit on the report seeds solved fewer episodes (0.65 to 0.70; the table is in this file's
history, commit a939a9d), level with the latches on the eight tuning seeds only. Two causes were traced, the first
on a report seed (104: a trace read, no value set on it), then both checked on the twenty tuning seeds (`3 keys`:
0.90 ± 0.07 solved, the second episode 18 of 18 in three attempts, 3 questions of 214 failed) before the report was
run again:

- **A link read too late after a wall.** The read waited for `no ask` to fall silent, about 100 ms after the ask.
  A survey that had just asked a move at a wall still had that move's timer running (slow synapses): the next move
  was given up before its link came, and the wave spread one way round the ring only. The chosen token's links are
  now read as soon as it is chosen, and the ask alone opens the address.
- **A step lost in the base's walk.** `done_copy` in `lib/tour_walk` is a gate whose source is the agent held (350
  Hz): it lets 5 to 10 Hz through with no copy asked, which at times sets `moved` as soon as a token is reached;
  `fresh` is then cut, the token reached is never copied in, and the question ends on the token it was on. The
  library holds `done_copy` off while no copy is asked. `lib/puzzle`, on the same walk, has no such guard: part of
  L76 to L79's losses with no cause named may be this one (not checked).

What the rewriting needed, traced on the tuning seeds:

- **A conjunction took an OR's weight.** `a & b` with no values of its own was given `default any`'s (8, set by
  `lib/tour_walk` for every file on it) and relayed too weakly. Conjunctions are now a kind of their own (`and`).
- **The language's conjunction let a state through.** Its NOT of the right operand fires near 50 Hz (12 mV of tonic
  drive); a state at 200 Hz as the left operand passed at 26 to 57 Hz, and a question answered was read as `not
  known`. A conjunction now takes `tonic=` and `silence=` for its NOT; the library gives the values the pairs written
  by hand had (`default and : w=20, veto=90, tonic=40, silence=120`).
- **Links were read in transients.** `!asking` as a plain NOT is not silenced by a move asked at 40 to 60 Hz: the
  port of the token read fired only as the ask began and ended (so too in `lib/held_question_synaptic`). The read
  no longer waits for the ask (above).
- **A key refused stayed the one tried.** Cleared by a pulse of 200 ms, its latch rose again once in a run, and the
  door stored two keys under `opened by`. A key refused now holds off its own mark (`key_tried until key_refused`).

The guards of `lib/puzzle_synaptic`'s last part, and where each was traced: one unit of an address alone reached a
token, and `fresh` outlasting the copy asked the clearing twice (L77); a wall read as a weak link wrote a pointer
(L73); a token copied in is chosen weakly at first and the loop ended as one with no move left, and one pointer in
two was lost when written from the move still asked (L76); the stop on the wave's seed (L68); every relation to try
again on a new token (L69); no climb for a name (L73); a token surveyed keeps no conclusion (each survey's end wrote
them all together and each port took the others' links: found with the first synaptic variant).

## Tuning seeds, before the report

Tuning seeds 0 to 7, `3 keys`, on latches: the first episode solved on 7 of 8, each in the attempts of a search
with no repeat on its world; every one of the 17 questions with no fact answered `not known`, every one of the 17
keys chosen the first not refused; the second episode in three attempts on 6 of the 7. The same counts on synapses,
before and after the rewriting; on the twenty tuning seeds after the two corrections above, 0.90 ± 0.07.

## What was traced on the way

- **An answer taken as none.** `doubt` as a gate (the probe relayed while `stuck` holds) gave 40 Hz with `stuck`
  silent, and the protocol took a name just computed as not known. By a veto now.
- **Two keys taken as the one tried.** The first key's veto on the second (30) left the second at 21 Hz at
  times; both were marked, the door stored the two identities under `opened by`, and the second episode went to
  the wrong key (one seed in eight). The veto is 120.

## Limits

- The agent is shown where the keys are, and that they can be taken; what it finds by itself is which one opens.
  It does not explore the map here (L67.2 did), and it is not told nor does it infer that keys are what opens doors:
  it tries what can be taken.
- One door. The keys are tried in the order seen, not the nearest first.
- The world's `opened` is trusted: a door that opens for another reason would write a wrong fact.
- Only `opened by` is written, on the door; a fact shown also writes `opens` on the key.
- The pace of an attempt is the protocol's, and it reads `doubt` to give the tick `choose`.
- Not checked on Brian2. Report seeds, each condition once (the synaptic circuit twice, before and after two
  corrections traced in between).
