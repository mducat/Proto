# Experiment L55: a path only tokens can hold, walked from the token reached (`l55_lif_token_path.py`)

In L54 the facts were consistent, so a chain of types did as well as tokens. Here one object comes back in a path,
with the same relation out of it both times, leading somewhere different each time:

    X r1 A r2 B r3 A r2 C

From A, relation r2 leads to B the first time and to C the second. A store of types holds both A r2 B and A r2 C, and
cannot tell which one follows. Neither can L54's step, which finds the agent's tokens by content: both tokens of A
carry an r2 link. A step that goes on from the token it reached can.

## The circuit

**Writing (L54's).** The path is shown as one sequence. The first object comes with no cue, and each next object
with the cue of the relation into it. So each token is linked to the one before it by that relation, as in L53, but
with labels.

**The step (L54's).** It runs on L50's clock: ask (300 ms), clear (250), copy (200), clear (250). One register is
added, `cur`, over the modules: the current token.
- `cur` is written at the copy from the token reached (the copy tick relayed while `res_k`), and cleared with the
  agent.
- `cur_k` drives `match_k`, so the next ask leaves from the current token.

**One setting changed in L54's writing.** A setter drives its `leave` population at 2.0, against L53's 1.0. At 1.0, a
weak setter (65 Hz) left `last` on into the next object. That object then set a link from the token before the last
one: on tuning seed 1, a link r0 from the first A to the second A. L54 was run again with 2.0 (below).

## Conditions

| Condition | What changes |
|---|---|
| token step | the copy of the answer into the agent cut: the first step is found by content (from X, which the path holds once), each later step leaves from the current token only |
| content step | `cur` cut from `match`: each step finds the agent's tokens by content (L54's step) |
| types | L54's chain of types with labels |

## Paths and questions

**The paths.** Three trials a seed, each a new path on four of the six objects, with the relations drawn. The
modules hold five tokens of the eight.

**The questions.** Four per path, from X with the relations of the path:

| Question | Relations | Answer | Ambiguous for types and the content step |
|---|---|---|---|
| one | r1 | A | no |
| two | r1 r2 | B, at the first A | yes |
| three | r1 r2 r3 | A | no, but it passes through "two" |
| four | r1 r2 r3 r2 | C, at the second A | yes |

**The measures.** The share of each kind right, and wrong (a question answered with the wrong object). Settings were
tuned on 8 tuning seeds and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L55_GPU=8`, 5 min 27 s for the three conditions on an RTX 4070), with
standard errors over seeds (`results/l55_lif_token_path_gpu.txt`):

| Condition | One | Two | Three | Four | Wrong |
|---|---:|---:|---:|---:|---:|
| token step | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.97 ± 0.02 | 0.00 ± 0.00 |
| content step | 1.00 ± 0.00 | 0.58 ± 0.04 | 0.48 ± 0.07 | 0.25 ± 0.05 | 0.17 ± 0.01 |
| types | 0.99 ± 0.01 | 0.50 ± 0.05 | 0.49 ± 0.05 | 0.03 ± 0.02 | 0.24 ± 0.01 |

**Run again (L58).** L54's cuts, each ask through its own relation's links only, were declared under L54's condition
"tokens" and not carried into L55's conditions, so an ask also followed the other relation's links. No question here
asks a relation the token does not carry, so nothing changed in kind; the table above is from the run with the cuts
carried over (before: four steps 0.95 ± 0.03, content step 0.49 and 0.27 on three and four steps). The check against
Brian2 below was run before the fix.

**Token step.** Walking from the token reached follows the path through both visits of A: 0.99 at the first and
0.97 at the second.

**Types.** The chain of types answers at chance at the first A (0.50), and almost never at the second (0.03). By
then it has met A twice and B once, and either branch can loop or stop.

**Content step.** L54's step finds both tokens of A, and does about as badly as the types (0.58 and 0.25).

**The contrast.** All three conditions agree where nothing is ambiguous ("one" at 0.99 to 1.00). The gap opens only
where the same object and relation lead to two places. This is the case L54 left out: tokens hold the place in a
structure, and types cannot.

The run was tuned in two rounds (the strength of `leave`) on 8 tuning seeds.

**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l55_lif_token_path_brian2_check.txt`,
19 min on Brian2 for 16 runs). The token step's gain over types is the same on both: at the first A, 0.583 ± 0.122
on Brian2 and 0.583 ± 0.104 on the GPU (difference 0.000 ± 0.063); at the second A, 1.000 against 0.958 ± 0.042.
The token step answers every such question on Brian2.

## Limits

- **The first step is found by content, from an object the path holds once.** Asking from an object that occurs
  twice would need a token to be named, by its place or by a context.
- **The path is one structure, written in one presentation.** Modules are not freed or reused, and two structures
  sharing modules are not tested.
- **The times are given from outside.** The step runs on L50's clock, with the relations asked given from outside.
- **The tokens cost far more neurons.** 34,980 neurons against 13,880 for the types.
- **The setting carries over to L54.** The strength of `leave` was tuned here and is now L54's setting too.
- **Functional markers only** (§9.3, §9.4).

## Then

Run the step on L51's loop instead of the clock, and free and reuse modules, so that the links stop following the order in which the modules fill.
