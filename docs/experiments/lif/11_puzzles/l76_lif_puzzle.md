# Experiment L76: a puzzle solved from what was told (`experiments/lif/11_puzzles/l76_puzzle/`)

The first task that is more than a question: the network has to act in a world, be refused, and work out from a rule
it was told what to do before it tries again. L68's world (nine places on a map the network explored, two doors, two
keys) on `lib/held_question`, 517k neurons.

## The task

- The map is explored and the things placed on it as facts (L67, L68): a place holds a door, a place holds a key,
  a key opens a door.
- A definition is told once, with no object (L73): `new` = `opened by`, `at`: where what opens a thing is.
- A goal is told once: a door, `at` (be where the door is). The network keeps it (`intend`): the relations in a
  state of each slot (`goal`), the object as a state of its token (`subject`).
- The world lets the agent through a door only if it holds the door's key, and a key is held once the agent has
  stood on its place. It answers with two signals: `blocked` at the door without the key, `got` on the key's place.

Then attempts, all alike, until the world lets the agent through (five at most). At each one the protocol gives the
same ticks and names no relation and no object: the goal's object recalled from the network's own trace
(`recall`), the slots filled by the network (`refill`), the question followed to a token (L70, L73), a wave from
that token and the walk there (L67). What is asked is the network's: a flag `need`, set by `blocked` and cleared by
`got`, sends the goal's relations to the slots when it is off and the name `new` when it is on. With nothing lost
there are three attempts: the door (shut), the key (taken), the door again (through). Two puzzles a seed: door A,
then door B, for which the definition was never asked.

Conditions: `whole`; `no goal kept` (the goal's relations are not kept); `no rule` (the definition is not kept).

## Results (40 report seeds, two puzzles a seed, GPU, `results/l76_puzzle_gpu.txt`; mean ± standard error over seeds)

| condition | solved | first (the door) | fetch (the key) | again (the door) | attempts |
|---|---|---|---|---|---|
| whole | 0.81 ± 0.05 | 0.96 ± 0.03 | 0.96 ± 0.03 | 0.96 ± 0.02 | 3.00 ± 0.00 |
| no goal kept | 0.00 ± 0.00 | 0.00 ± 0.00 | | | |
| no rule | 0.00 ± 0.00 | 0.94 ± 0.03 | 0.00 ± 0.00 | | |

65 of the 80 puzzles are solved, each in three attempts. The questions are right 0.96 of the time (8 of 225
wrong); the 15 puzzles lost are mostly lost in a wave or a walk (among the causes: the walk did not stop on a
token 7 times, the wave did not reach the agent 5 times, a loop that did not end 6 times).

Time (ms): the question of each attempt, from the start of the loop to its end; a wave; a walk; a puzzle solved.

| condition | first | fetch | again | wave | walk | puzzle |
|---|---|---|---|---|---|---|
| whole | 1038 ± 26 | 2249 ± 21 | 1021 ± 21 | 13262 ± 559 | 1472 ± 73 | 51256 ± 2252 |

Without the goal kept nothing is asked at the first attempt (the loop ends in 80 ms). Without the rule the first
attempt is as in `whole` and at the wall the name finds nothing (496 ms).

## Predictions

- **A subgoal costs the time of a rule applied**: the question at the wall takes 2249 ms against 1038 ms for the
  goal's, the cost of a name computed from its definition (L73: 2239 ms), and the goal taken up again takes what it
  took the first time (1021 ms): nothing of the detour is left in it.
- **The rule transfers at no cost in accuracy**: door B, for which the definition was never asked, is fetched as
  door A is (the two puzzles are in one mean; `fetch` 0.96).
- **What fails is the acting, not the working out**: a question is right 0.96 of the time, a puzzle solved 0.81,
  which is about what three waves and walks in a row leave (L67's walks, and the two losses traced in L77).
- **Lesions leave what does not depend on them**: without the rule the first attempt is intact (0.94) and nothing
  follows the wall; without the goal kept nothing starts.

## What was traced on the way

- **A second token noted as the goal's object, a relation the goal lacks filled in a slot**: both were gates with a
  fast source (`intend`, `resume`); both are vetoes now.
- **A walk that died after a move**: the token reached fired at 80 Hz when it was copied in and the library's read
  of a store (three stages, 150 ms) came too late; the read is one stage shorter here (`quiet`).
- **Junk links in every token the wave surveyed**: the question's name was held through the wave and a conclusion
  stored at the end of each survey; the question is let go before the wave (`clear_q`).
- **A walk declared without a move left just after a move**: the new current token is chosen weakly at first; the
  end of the loop waits for a token chosen and for the move to settle.
- **The need that came back**: a `got` of 200 ms cleared the flag and it rose again 150 ms later; 400 ms holds.
- **Left as they are, and traced in L77**: a single unit of an address reaching a token (a move asked at a wall of
  a token whose store holds three links), and the current token cleared a second time just after a copy. They are
  most of the puzzles lost here; L77 has both corrected.

## Limits

- The world's part is small and written in the protocol: nine places, the rule of doors and keys, two signals.
- The pace of an attempt is the protocol's (the same ticks at every attempt), and the wave is still paced by it.
- One goal, one need: nothing deeper than a key to fetch (L77 takes the next step).
- Tuned on the twelve tuning seeds (solved 0.88 ± 0.07 there); the report seeds were run once. Not checked on
  Brian2.
