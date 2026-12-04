# Experiment L64: the walk on bound links driven by the loop of selection (`experiments/lif/08_tokens/l64_bound_walk/`)

L62 walked a path held as bound links: a token's identity a pattern, each link its target's identity permuted by the
relation. But L62's step ran on L50's clock: the protocol pulsed each ask, clear and copy at fixed times. L58 had
driven a step by L56's loop of selection, with the relation of each step taken from the question, but on wired links.
Here both meet. The question gives an origin and its relations, one a slot, and a `start`; nothing else is timed from
outside. The answer is read when the network says it is done (`found`), not at a time the protocol knows.

This is the first experiment written in the text form from the start (`circuit.net`, `.consts`, `.params`,
`.protocol`). It includes L62's circuit unchanged (`use "../l62"`, its shape pinned).

## The circuit

**L62's tokens, links and step**, as they are (`use "../l62"`). Two additions to its registers:

- *The current token held longer.* A slow self-excitation of 0.3 (L56's) keeps it through the loop's slower copy.
  The token reached gets none: at 0.3 it held the weak decode of a relation leading nowhere, and the walk stopped on
  its own token.
- *The answer held only while a token is reached* (`answer[i] until res_off`, by a level). Cleared by a pulse, the
  answer register came back by itself and passed for the next step's answer.

**L56's loop.** Five channels chosen by a winner-take-all (`sel = wta([...])`), each held until a detector sees its
effect, or until its timer gives up (which sets `dead` and ends the walk):

| Channel | Wins when | Drives | Done when |
|---|---|---|---|
| ask | an agent held (`ag_on`), no token reached, not `fresh`, not `moved` | `ask[r]`, through the relation of the step | an answer read (`ans_on`), which sets `fresh` |
| clear | `fresh`, an agent held, not the last step | `clear_x` | `ag_off` |
| copy | `fresh`, no agent | `copy` (the token reached becomes the current one) | `ag_on`, which sets `moved` |
| clear_res | `moved`, a token still reached | `clear_answer` | `res_off`, which resets `moved` |
| stop | the last slot asked (`end`), `fresh`, an answer held | `found` | none |

**L58's program, rewritten.** A module `slot` copied once per step (four). Each slot holds its relation on a latch per
relation (`rel[r] <- q[k, r]`). A slot is available while it holds one and is not used. The slot asked is noted at
the ask (`now`) and used once the token reached is copied in (`used`). `end` holds when the slot asked is the last
available (`final = now & !any(slot[>k].avail)`).

**The relation of the step, by vetoes.** `pick[r] = rel[r] & !used & !any(slot[<k].avail)`: a slot's relation,
vetoed by its use and by every earlier slot still available; `rel_now[r]` sums the picks and gates the ask. L58
gated each slot's relation by its `first` (`rel[r] & first`). Here the slot's latch (260 Hz) leaked through that
gate's hold, and both relations were asked at once. On wires (L58) that only took either link. On bound links it is
fatal: the two inverse permutations put scrambled units on the address, and the decode's veto rejects every identity.

**The fixes found while tuning**, each a comment in `circuit.params` or `circuit.net`:
- *Gates of `+=` on the motif's defaults.* A role written outside its module (`rel_now.rel` for a line inside
  `in slot:`) was silently ignored, and the gate took the motif's defaults (a hold of 4). The compiler now refuses a
  gated `+=` without gate values.
- *The walk started before `start`.* The agent is a pattern of three units at 340 Hz. At an OR's 8 mV it drove
  `ag_on` to 400 Hz, which leaked through `want_ask` past the idle veto. The agent now drives `ag_on` at 1.5 mV, and
  the current token, a single population, at 8.
- *The answer's rebound* and *the self-excitation of the token reached* (above).
- *Used slots that faded.* At a recurrence of 1.0 a used latch faded within 600 ms; its slot came back and stood
  before the next. It now holds at 1.3, and is reset at 300.

**The language** gained what L64 needed (`proto.lif.lang`): views `x[>k]`; a register's `held` (each item's slow
self-excitation); in the protocol, `read answer at onset of found over WINDOW`, the answer when a population first
holds (L56's reading), and a measure `time(...)`. L62 and L63 keep their fingerprints.

## Conditions

| Condition | What changes |
|---|---|
| selection | as above |
| clock | the same circuit, its loop idle (no `start`); the protocol drives the step at L62's times, as L62 asks its questions. The reference |
| any relation | the ask also drives every relation (L56's walk): the lesion of the choice |
| no competition | the winner-take-all's inhibition cut (`w_ie = 0`) |

## Questions and measures

L62's paths and questions: three paths a seed, X r1 A r2 B r3 A r2 C, and after each six questions from X. They are
one (r1: A), two (r1 r2: B), three (r1 r2 r3: A again) and four (r1 r2 r3 r2: C). Two more have a relation that leads
nowhere (r1' and r1 r2', answered none). Under the loop each question gets 4 s from `start`.

- **one** to **four**: the share answered right: `found` held (above 50 Hz over 100 ms) and the answer at its onset
  the one expected. On the clock, the answer read over the last 100 ms of the last ask.
- **none**: the share of questions leading nowhere that end with no answer.
- **wrong**: the share of reads that gave an answer, not the one expected.
- **time**: ms from `start` to `found`, over the questions answered right.

Settings were tuned on the tuning seeds, eight first, then all twenty. They are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L64T_GPU=8`; `results/l64_lif_bound_walk_gpu.txt`), with standard
errors over seeds:

| Condition | One | Two | Three | Four | None | Wrong | Time (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| selection | 0.92 ± 0.03 | 0.80 ± 0.04 | 0.58 ± 0.06 | 0.51 ± 0.06 | 1.00 ± 0.00 | 0.06 ± 0.01 | 821 ± 38 |
| clock | 0.89 ± 0.03 | 0.81 ± 0.04 | 0.71 ± 0.05 | 0.69 ± 0.05 | 0.99 ± 0.01 | 0.01 ± 0.01 | |
| any relation | 0.03 ± 0.01 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | |
| no competition | 0.93 ± 0.03 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 176 ± 2 |

**Selection against the clock**, the same circuit on the same paths, paired by seed (selection − clock):

| | One | Two | Three | Four | None |
|---|---:|---:|---:|---:|---:|
| gain | +0.025 ± 0.022 | −0.008 ± 0.047 | −0.125 ± 0.058 | −0.183 ± 0.062 | +0.004 ± 0.009 |

**One and two steps:** the loop does as well as the clock, with nothing timed from outside but the question.
**Questions leading nowhere** end with no answer (1.00): the relation chosen at each step is the one asked. L58, on
wires, reached 0.82.

**Three and four steps:** the loop loses 0.13 and 0.18 against the clock. The losses are of two kinds:
- *The same failures as the clock's.* On the paths where the clock also fails, the walk ends with no answer: a step
  that reaches nothing. These are L62's own (0.82 to 0.74 on its clock), which the loop does not add to. Of the 240
  questions of three and four steps, 51 fail under both.
- *A step too few.* 35 wrong answers against the clock's 4. All but two of them are the answer one step earlier (B
  for three steps, A for four). The count of steps, L58's weak point, still loses a slot on some seeds. On the twenty
  tuning seeds it did not (selection 0.78 and 0.65 at three and four, the clock 0.77 and 0.70).

**The lesions.**
- *Any relation:* both inverse permutations on the address at once, so nothing decodes (0.03 at one step). Unlike
  L58 on wires, choosing the relation is what lets the bound links be read at all.
- *No competition:* the first step answered (0.93), and no other.

**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py l64`, `results/l64_lif_bound_walk_brian2_check.txt`,
54 min on Brian2 for 16 runs): the gain of selection over the clock, paired by seed, at three steps −0.125 ± 0.061 on
Brian2 against −0.083 ± 0.137 on the GPU (difference −0.042 ± 0.117), at four −0.208 ± 0.140 against −0.167 ± 0.089
(−0.042 ± 0.147), at two 0.000 ± 0.126 against +0.083 ± 0.083: the same within about one error.

## Limits

- **The count of steps loses a slot on long questions** (above): a wrong answer one step early, 0.06 of the reads.
  The settings against it were found on tuning seeds that did not show it.
- **The fixes are settings against leaks**, as in L56 and L58: four more, and L56's and L58's own.
- **L62's step fails a quarter of its four-step questions on the clock**, and the loop inherits these failures.
- **The program is given at once and held**, as in L58. The question is not read from a structure, and its context
  (L59's freeing) is still given.
- **One loop, one walk.** Writing the path is still timed by the protocol.
- **Functional markers only** (§9.3, §9.4).

## Then

The roadmap's other half of closing the loop: the question's context generated inside the network, so that L59's
freeing needs nothing from outside. After that, item 8: the agent back in a world, writing what it sees as tokens and
walking them to plan.
