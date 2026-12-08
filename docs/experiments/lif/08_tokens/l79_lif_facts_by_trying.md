# Experiment L79: facts found by trying (`experiments/lif/08_tokens/l79_facts_by_trying/`)

In L76 to L78 every fact was shown: the map, where things are, and which key opens which door. A reader can say
the puzzle is a search in a table written by hand. Here the fact that matters is not shown. The network is told the
goal and the definition as before, sees the map and where things are, and has to find which key opens the door by
trying keys on it; when the door opens it writes the fact itself, and the fact then serves as a fact shown does.
Keys that open nothing are added, one to three, so that the cost of not knowing can be read against their number.
600k neurons, on `lib/puzzle` (the parts L76 to L78 shared, put in a library for this experiment).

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

The report (the twenty report seeds L77 and L78 ran, every condition) is running; this section is from the tuning
seeds until it ends, and is not a result.

Tuning seeds 0 to 7, `3 keys`, before the last correction below: the first episode solved on 7 of 8, each in the
attempts of a search with no repeat on its world (3, 5 or 7; the eighth lost in a walk that did not stop on a
token); every one of the 17 questions with no fact answered `not known`, every one of the 17 keys chosen the first
not refused; the second episode in three attempts on 6 of the 7. `told` on seeds 0 to 3: 4 of 4 in three attempts.
One seed of each other condition: `1 key` and `4 keys` solved in the ideal attempts; `no trace` not solved (the
first key taken again each time); `no fact written` solved in seven attempts, its second episode not in three.

Times on those seeds (ms, over the questions answered right): the goal 1040 ± 16, the name computed from the
definition 2313 ± 24 (`told`), not known 1306 ± 33, the place of the key chosen 1019 ± 12.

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
- Not checked on Brian2.
