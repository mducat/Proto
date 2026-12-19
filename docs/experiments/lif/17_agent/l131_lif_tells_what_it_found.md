# Experiment L131: one agent tells another what it found (`experiments/lif/17_agent/l131_tells_what_it_found/`)

**State (2026-12-19): done, reported once on the first 12 report seeds (GPU). Not checked on Brian2.**

Step 6 of the one-agent family: communication. Two agents, each L129's network (`agents "a", "b"`), on L129's world
(three stores and two keys on five squares joined by moves, six effectors nobody names), both led along the map and
shown the same things. They are joined by a channel of names (L115's parts: a name said is the token's object
pattern, decoded; heard, it drives the input a seen thing comes by).

- A has a need with nothing known and meets it by supposing a key and trying it (L123 to L129); what stood is
  written as a belief: the store's token `opened by` the key's.
- A tells: it looks at the store and says its name (the token chosen), asks its own question `opened by` on it, and
  says the name of the token the question ends on (`say_answer`, new: the current token, not the chosen one).
- B hears the first name (held as `told_subj` on the token it finds) and the second (`told_obj`); `told_ink` writes
  the link from the first to the second under `opened by`, on the believed layers, by the same synapses as a
  success's `inscribing` (lib/needs_suppose). Nothing marks the link as told.
- B then has the same need, from the same place.

The turns of the exchange (who speaks, when B listens, when B writes) are the protocol's, as in L115 and G07. If A
has not met its need within 480 s, it is given the same need once more (300 s).

Control: "not heard" (the channel cut, HEARD 0): B finds the key as A did.

## Results (the first 12 report seeds, GPU, `results/l131_tells_what_it_found_gpu.txt`; mean ± standard error over seeds)

| condition | A met its need | A named the key | B's token of the key held | B's need met | met with nothing supposed | suppositions B met it under | seconds to B's need met | effectors fired for nothing (B) |
|---|---|---|---|---|---|---|---|---|
| whole | 0.92 ± 0.08 | 0.83 ± 0.11 | 0.83 ± 0.11 | 0.75 ± 0.13 | 0.75 ± 0.13 | 0.00 ± 0.00 | 63.1 ± 7.1 | 5.9 ± 1.1 |
| not heard | 0.92 ± 0.08 | 0.83 ± 0.11 | 0.00 ± 0.00 | 0.83 ± 0.11 | 0.00 ± 0.00 | 1.92 ± 0.26 | 175.4 ± 6.9 | 6.9 ± 1.0 |

A named the store right on 12 of 12. On the 11 seeds where A met its need, B met it with nothing supposed on 9
(0.82 ± 0.12). On the 8 seeds where B met it in both conditions, told saves 113 ± 7 s (paired). The two conditions
are the same run up to the exchange (A's numbers are identical).

Losses:

- Seed 102: A never met its need (two episodes); nothing to tell; B's need, told nothing, not met either.
- Seeds 104 and 106: told right and heard right, B's need not met: the triage finds a look that did not end (L125's
  look of the eye; already a loss of L125 to L130).
- Seed 103: the read of A's key name failed (the decoded name under threshold over its window), yet B held the right
  token and met its need in 59 s with nothing supposed: the read's window, not the word, is what failed there.
- "not heard", seed 110: four suppositions and the need not met in 300 s.

Developed on tuning seed 0, then 6 tuning seeds (A met 4 of 6 within 300 s; the longer first episode and the second
try were the one change: 4 of 6 with B's need met by belief 3 of 4, 69 s against 181 s).

## What it predicts

- Being told replaces the trials: B's suppositions fall from 1.92 ± 0.26 to 0, and its time from 175 s to 63 s,
  which is about the time of a walk to the key and back (the plans and the moves, L129); what is saved is the
  walks to the wrong key and their refusals.
- What passes is two names, not a link: the link is written in B by B's own synapses, between B's own tokens,
  found by content. A name heard is treated like a thing seen.
- A told link and a link found by trying are the same thing to B's later questions and plans; nothing records that
  it was told (so B cannot doubt it differently: L115's doubt is not carried here).

## Limits

- The turns are the protocol's: who speaks, when B listens and when B writes (`hear_first`, `hear_second`,
  `told_ink`); the roles come from the order of the turns, not from the network (L101's statement does that in the
  network).
- B never checks what it is told against its own experience; a wrong word would be written as true (not tested).
- Both agents see the same map in the same order; B's map is not one it found itself (L130 is not combined here).
- Twelve seeds; losses of the look (104, 106) untraced beyond the triage.
