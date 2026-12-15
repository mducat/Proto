# L106: words taught by pointing

`experiments/lif/14_communication/l106_words_taught/` (text form, on `lib/signs` with `GESTURE = 1`).

**State (2026-12-15): a short report on the first twelve report seeds (GPU, `results/l106_words_taught_gpu.txt`, rows
in `.json`); checked on Brian2 on report seeds 100 to 107, every condition: the same rows to the round. Before it, one
tuning seed on Brian2 and four on the GPU.**

The fifth of the five steps (`docs/roadmap.md`): a gesture as a medium, and a bridge to human words. The speaker is a
person with a fixed word for each of five objects (`key`, `card`, `gate`, `hatch`, `coin`; one sign of the channel
each, drawn per seed). The listener is L104's, which can also see what the person points at (`look`): what is seen
wins over its pointers and its noise. Agent "a" plays the person: it is never told of a success, so its words stay
as given.

Twenty rounds of teaching, then twenty of test with the word alone.

## Conditions

- `pointed and named`: in teaching the person names the object and points at it.
- `named only`: in teaching the word alone; the agent guesses, as in L104, and is told of its successes.
- `pointed only`: the person points, and its words do not reach the agent.

## Short report (report seeds 100 to 111, GPU)

| condition | teaching | test | first five test rounds |
|---|---|---|---|
| pointed and named | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.98 ± 0.02 |
| named only | 0.40 ± 0.04 | 0.67 ± 0.04 | 0.55 ± 0.08 |
| pointed only | 1.00 ± 0.00 | 0.24 ± 0.02 | 0.18 ± 0.05 |

(Mean ± standard error over the twelve seeds; chance 0.20.) Named and shown, every word is understood alone from the
first test round, on every seed but one round. By trial and error, the same twenty rounds teach about two words in
three. With pointing and no words, the test is at chance. The four tuning seeds gave the same (1.00, 0.65 ± 0.10,
0.24 ± 0.04).

## Checked on Brian2 (report seeds 100 to 107, 2026-12-15)

`run L106 --full` without `--gpu`, `L106_N=8` (18 min; `results/l106_words_taught_brian2.txt`, rows in `.json`),
compared seed by seed with the GPU report's rows (`crosscheck_rows.py`, `results/l106_words_taught_crosscheck.txt`):
all 960 rounds of the three conditions give the same outcome on both (on these seeds, test 0.99 ± 0.01 pointed and
named, 0.64 ± 0.06 named only, 0.26 ± 0.02 pointed only). As in L104, the noise is the protocol's, so this checks
the circuit's computation, not its behaviour under neural noise.

## First run (tuning seed 0, Brian2; not a report)

| condition | teaching | test | first five test rounds |
|---|---|---|---|
| pointed and named | 1.00 | 1.00 | 1.00 |
| named only | 0.10 | 0.40 | 0.20 |
| pointed only | 1.00 | 0.15 | 0.00 |

(Share of rounds the agent pointed to the object named.) It ran as first written.

- *Pointing needs no agreement*: in teaching it succeeds every round.
- *A word heard while its object is pointed at is learnt at once*: the success writes the word onto the object, the
  synapses of L104's agreement, so the word alone is understood from the first test round.
- *Without the gesture the same twenty rounds teach little*: the agent has to guess, and a guess is right one time in
  five.
- *Without the words the gesture teaches nothing that lasts*: the test is at chance.

## Predictions

- *One round per word is enough* when the word comes with its gesture (fast mapping); by trial and error, about as many
  rounds per word as objects.
- *A word never pointed at is not known*, however long the teaching (not measured: every word was pointed at).

## Limits

- *The person's words are signs of the channel*, one population each; the English word is a label in the protocol.
  Words as sounds would join L105.
- *Pointing is perfect*: the object seen is the one meant.
