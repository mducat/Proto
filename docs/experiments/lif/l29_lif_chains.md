# Experiment L29: recalls chained (`l29_lif_chains.py`)

L28 kept facts in two associations and answered questions one fact settles ("whom did A act on?"). Here an
answer is fed back and asked about again, so that the network answers questions no single fact settles: "whom
did the one A acted on act on?". It is a first inference composed from facts learned, with the same
associations at every step.

## Why two phases

The answer exists only while the object asked about is held: A in the agent register fires pa_B, which the
question reads. Copied straight into the agent register, B replaces A, the answer moves on to the patient of
B, which is copied in turn, and so on. The position register met the same problem (L21): a move was taken
twice with one register. The remedy is the same, two registers and a clock given from outside, as a
master-slave flip-flop.

## The circuit (L28's, and)

- **A result register** (`motifs.held_register`, `res_k`): items that hold by themselves and compete (L20's),
  written from the answer only while `take` is on, through gates by disinhibition (L22) that read the answer
  through depressing synapses (use 0.2, recovery 50 ms, 62 mV, as L25's and L26's gates); `clear_res` empties
  it.
- **Two copies**, gates of the same kind from each result item into the agent register (`copy_agent`) and the
  patient register (`copy_patient`), each writing at 32 mV. The register's own competition replaces the
  object held. While copying into one role, the other is cleared (`clear_agent`, `clear_patient`, 15 mV), so
  that the object of the last step can't teach the association read next (L28: an object held in one role
  teaches the association the question about the other reads).

## Trials

The facts are L28's: six facts on objects 0 to 5, a permutation with no object acting on itself, each stored
once. Then, learning off, for each of the six objects, four chains (24 per seed, in a random order):

| Chain | Question | Steps |
|---|---|---|
| forward 2 | whom did the one A acted on act on? | patient of, patient of |
| backward 2 | who acted on the one who acted on A? | agent of, agent of |
| forward 3 | three steps | patient of ×3 |
| there and back | who acted on the one A acted on? | patient of, agent of (gives A back) |

A chain starts with clear (100 ms), rest (50), the object with its role's cue (200), rest (100). A step, on a
clock given from outside: clear the result (100), rest (50), the question (200; `take` on for its last 100),
rest (100), copy into the role the next question gives, the other cleared (200), rest (150). An answer: the
object whose answer population fires most over the last 150 ms of the question, above 5 Hz.

## Conditions

| Condition | What changes |
|---|---|
| chains | as above |
| no result | the copy reads the answer itself, while the question is on (its last 100 ms), with no result register between |
| no competition | the lesion of the role registers' inhibition: an object copied is added to the one held |
| no take | the lesion of `take`: the result register is never written |

## Measures

- **Forward 2, backward 2, forward 3, there and back:** share of the chains whose every step is right.
- **Step 1:** share of first steps right, a question one fact settles, as in L28.
- **Later:** share of the later steps right.
- **Nothing:** share of the later steps that get no answer.
- **Stuck:** share of the later steps that give the previous step's answer again.
- **Skip:** share of the steps that give the answer of the step after.

## Results

20 seeds, with standard errors over seeds.

| Condition | Forward 2 | Backward 2 | Forward 3 | There and back | Step 1 | Later | Nothing | Stuck | Skip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| chains | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no result | 0.11 ± 0.04 | 0.16 ± 0.04 | 0.04 ± 0.03 | 0.07 ± 0.02 | 1.00 ± 0.00 | 0.11 ± 0.02 | 0.83 ± 0.04 | 0.05 ± 0.02 | 0.03 ± 0.01 |
| no competition | 0.01 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.01 ± 0.01 | 0.17 ± 0.01 | 0.16 ± 0.01 | 0.00 ± 0.00 | 0.90 ± 0.03 | 0.16 ± 0.00 |
| no take | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.03 ± 0.01 | 0.20 ± 0.00 | 0.80 ± 0.00 | 0.08 ± 0.02 |

"Nothing" and "stuck" were computed from the traces of the run after it (the first count of "stuck" took two
silences in a row for a repeated answer); the code now computes them so. The run takes 18 minutes (Brian2,
Cython; see `docs/tools.md`).

## What it shows

- **The network answers questions no single fact settles.** Every chain of every seed is right at every step:
  two steps forward, two backward, three forward, and there and back, which gives the object it started from.
  Nothing new is learned for a chain: the same two associations answer each step, and the clock only says
  which question to ask and where to put the answer.
- **The two phases are needed.** Without the result register, the first step is right (it is L28's question),
  but the later ones mostly get no answer (0.83). The copy writes the answer into the agent register while the
  question is on; the answer moves at once to the patient of the object written (traced on seed 0: as o5 is
  written, pa_1 rises), which is written in turn, and none of the objects written one after the other holds:
  the register is left empty. The chain runs on and is lost, as a move was taken twice in L21.
- **The object held must be replaced, not added to.** Without the role registers' competition the first step
  already fails (0.17): items run away without their inhibition, as in L20, and later steps give the same
  answer again (stuck 0.90).
- **Without `take`, nothing is kept and nothing is copied**: the agent register still holds the object the
  chain started from, and the next question gives the first answer again (stuck 0.80), or nothing when the
  next question is about the other role, which was cleared (0.20).
- **What had to be found.** The first composition ran away: the result item, written from an answer at
  166 Hz, fired at over 200 Hz and leaked through the copy gates while they were shut, rewriting the role
  registers, which fired the associations, until everything fired at 400 Hz. Reading the answer and the result
  through depressing synapses, as the gates of L25 and L26 read the places, stopped it (probed on one seed,
  then checked on three).

## Limits

- **The program is given from outside.** Which question to ask at each step, where to put the answer, and the
  clock are written by hand, as the moves and the clock were in L21. The network carries out a composition; it
  doesn't choose one. This is the deliberation the essay leaves to the network (C8, §9.1), not built.
- **One relation**, as in L28; chains over several relations ("the friend of the one A helped") need the
  relation in the binding.
- **No branching.** When an object is the agent of two facts, L28's selector lets one patient through, and a
  chain would follow that branch only; not tested here.
- **No stop or answer check.** A chain runs for as many steps as the clock gives; nothing tells it that it has
  reached what was asked, or that a step got no answer.
- **Small and easy**, as L28: seven objects, six facts, each object in one fact per role.
- **Settings by hand**, on one to three seeds: the depressing gates of the result and the copies (L25's
  values), their holds at 20 mV, the copies' writes at 32 mV, and the clock.
