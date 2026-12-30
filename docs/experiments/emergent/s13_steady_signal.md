# Experiment S13: a signal of progress that a mere change does not set off (`experiments/emergent/s13_steady_signal/`)

**State (2026-12-30): step 1, a bench, being built; nothing reported.** Asked for by Mathias on 2026-12-30 ("oui on peut lancer la correction du faux signal").

In S07 and S08 the order of an errand is learned from `better`, a population that fires when the learned worth of the situation rises. Once the situations are worth much it fires at *any*
change of situation, forward, back or sideways (S08's doc, "What the signal pays"). With senses that do not matter, an act that only draws one of them again is paid for ever: about one
useless act a need, still there after 192 needs.

## The question (written before the runs)

Can the signal be made to say progress and nothing else, and is the order then still learned, and kept?

**What the kept lives already say** (no run; the validation's and the report's lives of S08's agent, 20 a condition, needs 17 to 24):

| After the right act | `go` | `take` | `back` |
|---|---|---|---|
| `better`, situations written, Hz | 56 ± 2 | 57 ± 1 | 39 ± 1 |
| `better`, situations found, Hz | 76 ± 2 | 67 ± 1 | 53 ± 1 |

The four situations are then worth 6.00, 6.00, 5.94 to 6.00 and 4.9 (the cap is 6): no step is a rise, the last one is a fall, and all are paid. An act that is not paid wears its want: over the
20 unpaid lives `go` loses 0.20 mV an act, `back` 0.19, `take` 0.09, `use` 0.07 (the longer the act lasts, the more). So the false pay is what keeps the order in a long life, and taking it away
alone should lose it. That is why the repair has two parts:

- **A signal of change alone** (`SOLO`), four changes, each for a cause found in the spikes (written situations, every worth at the cap, 8 or 9 changes of one life, seed 0):
  1. *Two situations at once.* The one that leaves stays on some 45 ms beside the one that comes, and the worth doubles: `better` 56 Hz over the 300 ms. The one that comes now puts out the other, within 10 ms.
  2. *The burst of arrival.* `sight`'s depressing synapses are rested when a situation comes: 300 Hz for 20 ms, then 140. With the first change alone `better` was still at 34 Hz. They are now back at once (1 ms),
     at a lower weight.
  3. *A veto that was not what was written.* `better until just_changed` ran at 12 mV, the value of `better.until`: the edge's own value in `circuit.params` is ignored without a word (`docs/tech_debt.md`).
     The weight is now written on the line. The same goes for `better.steady` in S07 and S08, written 0.5 and run at 12.
  4. *A comparison that was not even.* `better` set the worth against a copy of a copy of it, which grows more slowly than the worth: no one weight of inhibition is right at every level, and with the three changes
     above a rise of one step was no longer seen. Two copies made alike, one by fast synapses (`now`) and one by slow (`lately`), are equal at every level once nothing changes; their difference is the change.
     Found on a small circuit of the signal alone (not kept; one life of 90 changes a setting): of a detector by depressing synapses, the old one with other weights, and this one, only this one paid a rise of one
     step at the errand's worths, and nothing at equal worths or on the way down.
  5. *A signal closed at rest* (added after the first run below). While no situation has come for some tenths of a second, both signals are held down (`at_rest`, 12 mV; the reward, 60, goes over it): a worth can only change when the situation does.
- **A cost of time** (`WEARS`). A situation's worth wears with the time spent in it, so that worth keeps rising along the errand, each step forward stays a small rise, and a step back a fall.

## The circuit

S08's second bench without its flags (the rule it kept), with S07's burst rule as in the agents (`GO_BURST` 5), and the two parts above in `what a situation is worth`. With both off it is
S08's circuit: the written situations then give S07's fingerprint (9d30f3325f24). What stays given is what S08 gives.

Conditions, on found situations and (`named`) on written ones: `recruited`, both parts; `flat`, the new signal alone, the lesion of the cost of time; `overlap`, the cost of time alone, the
lesion of the new signal; `as S08`, neither; `unpaid` and `flat unpaid`, the reward withheld.

## The bars (written before the runs)

**1. The signal at a change of situation, nothing learned** (`change.py`, Brian2, 12 seeds, 60 s a life; `better` over the 300 ms from the change).
- (Two lives of 60 s with the worths rising, and one at the cap, seeds 0 and 1, were seen while the circuit was put together: 71 and 76 Hz on the first step, 13 on the last, 0 at equal worths.)
- Every worth at the cap: `better` under 5 Hz on average, no change over 20 Hz, `worse` under 5 Hz. `as S08` is over 40 Hz.
- Under 10 ms with two situations driving the worth, under 10 ms with none.
- The written situations worth 1.5, 3, 4.5 and 6 along the errand: a step up paid over 20 Hz on average over the three steps, a step down under 5 Hz with `worse` over 5 Hz.
  `as S08` pays a step down. *Foretold from the small circuit:* the signal follows the ratio of the two worths more than their difference, so the first step is paid most (about 77 Hz), the second less (33) and the
  last hardly (7), and a fall from the top is hardly seen.

**2. Lives of 48 needs** (GPU, seeds 0 to 7). *An order is learned* when six needs in a row are met in 4.5 acts or fewer on average; *it is lost* if the last six of the life are not so.
- `flat`: learns it in 6 lives of 8 or more, and has lost it at the end in 5 of 8 or more. `as S08`: learned and not lost in 7 of 8. *If `flat` keeps it,* the analysis above is wrong, and the cost of time is
  not needed.
- `recruited`: ends with it in 7 lives of 8. `unpaid` and `flat unpaid`: in none, `better` under 1 Hz after an act.
- Late in the life (needs 25 to 48): `better` after each right step, after steps back and sideways, against the seconds the step took; whether the worths end in the errand's order.

**3. Two senses that do not matter** (`THING=1 TOSS=1`, 96 needs, seeds 0 to 7): after an act that changes only the side `better` is under 5 Hz (49 ± 2 in S08), the useless `go` fades, and
6 lives of 8 end with the order (2 of 8 in S08).

**4. The agent,** after the coordinator's go.

## The first run: the signal passes its bars, and five lives of eight never start (2026-12-30)

The circuit of commit 37c6666, without `at_rest` (fingerprints `flat` 5e3129e2e5f2, `named` 8f0440c63177, `as S08` e08ffd626432).

*The staircase, 12 seeds of 60 s, Brian2 (the mean of the lives ± standard error over them):*

| Written situations worth 1.5, 3, 4.5, 6 | The new signal | `as S08` |
|---|---|---|
| Step forward, `better`, Hz | 51 ± 6 | 54 ± 2 |
| the first, the second, the last | 78 ± 1, 32 ± 3, 13 ± 1 | 47 ± 1, 56 ± 1, 64 ± 2 |
| Step back, `better`, Hz | 0.0 ± 0.0 | 21 ± 8 |
| Step back, `worse`, Hz | 17 ± 6 | 0.0 ± 0.0 |
| from the top (11 and 10 falls) | `better` 0, `worse` 0 | `better` 52 ± 1, `worse` 0 |

The bars pass. A step is paid by the ratio of the two worths, as foretold, and a fall from the top is not seen.

*Lives of 48 needs, seeds 0 to 7, on a rented GPU:* `as S08` 8 lives of 8 end with the order, 5 needs of 384 not met; `flat` 3 of 8, 325 not met. **It is not what was foretold (learned, then lost):** the three lives that meet a first need (needs 18, 27
and 40) meet every one after it in 4 acts to the end, and the five others never meet one. Those repeat one act: seed 0 `go to the thing` when it is there already, 45 times in a row at the start. At rest `better` leaked about
1 Hz (1.1 after such an act; 0 in `as S08` at the same worth), more than an unpaid act costs, so that the first want tried paid for itself. `flat` was therefore no test of the analysis, and the bars below are added.

## The bars added before the replay (2026-12-30; the coordinator's four remarks on the first run)

**1 again, on the closed signal,** the bars as they were, and:
- *At rest* (a situation on for more than 600 ms, no reward): `better` under 0.3 Hz on average, every worth at 0.7 (`low`, where a life starts) and every worth at the cap. An unpaid short act costs some 0.08 mV and a Hz of `better`
  after an act is worth about as much (S08, seed 17), so a leak near 1 Hz locks the first want tried. `worse` under 0.3 Hz: with a cost of time a worth will melt during a stay, and that must punish nothing.
- *A reward goes through the closed gate:* `better` over 60 Hz in the 200 ms from it.
- *The start of a need,* a situation that comes from nothing, is read apart. No bar: it is paid in S08 at the cap (19 and 68 Hz), and it follows no act that could be wrongly paid within the need.

**2 again, `flat` and `as S08`, seeds 0 to 7,** the wants read every 4 needs (`WEIGH=4`).
- Each life meets a first need within its first 3 needs, or the repair of the leak has failed and nothing below is read.
- *What tests the analysis is the slope of the right wants,* in mV a need, from the need the order holds to the last, walks (`go`, `back`) apart from short acts (`take`, `use`), with `better` after each right step. Foretold: in `flat` the walks lose 0.2 mV a
  need (0.1 or more), and the short acts less; in `as S08` none loses 0.02. 48 needs may be too few to lose the order itself (5 mV to fall), so its loss is no longer the test.
- **Refuted if** in `flat` the walks' slope is under 0.05 mV a need of loss, or not told from 0 (2 standard errors over the lives). Then what holds the wants with nothing paid is to be found before any cost of time is tuned.
- `flat unpaid` is played apart and shorter (12 needs: a life without reward is many times longer).
