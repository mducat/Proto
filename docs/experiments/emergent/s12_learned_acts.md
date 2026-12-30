# S12: the acts learned by trying

**State (2026-12-30): step 1 (a bench) reported on 40 report seeds (100 to 139, GPU; not checked on Brian2), all bars
passed: which effector brings which effect is learned from the world's answers in 2.8 ± 0.3 wishes (1.00 right at the
first try afterwards), learned again in 5.6 ± 0.5 wishes when two effectors exchange their effects; without the world's
no the old habit stays (0.34 right). Not in the agent yet.**

Folder: `experiments/emergent/s12_learned_acts/1_bench` (id S12A). Results: `results/s12a_*.txt`.

## Question

S07 to S10's agent learns the order of its acts, but which of its effectors brings each effect (go, take, use) is
shown to it at the start (`told_hand`, `told_effect`, kept in a latch an effect). Can that be learned too, from what
the world answers when an effector moves, by the rule the order is learned with?

## The bench and the circuit

Three effects, three effectors; which brings which is drawn for each life and told to nobody. A wish (S10.4's
`wished`, played by the protocol) stays on until the effect comes or eight tries. The effectors compete (`hand =
wta(urge)`, with the values of S10.4's `go`); one moves when it stands alone; the world answers `came` or `failed`,
and the try is cleared. The synapses from the wish to the effectors are learned: `hand += wished rewarded by came`,
`hand += wished punished by failed` (the values of S10.4's choice of an act: 2 mV at the start, eta 0.001, cost
0.0001, dip 0.0003, a mark of 500 ms). After 60 wishes the world changes: two effectors exchange their effects; 60
more wishes.

## Development (tuning seeds 0 to 3; nothing was tuned, the values are S10.4's)

| condition | right at the first try, wishes 31 to 60 | tries, first 9 wishes | five in a row from wish | after the change, last 30 | five in a row from wish |
|---|---:|---:|---:|---:|---:|
| `learned` | 1.00 ± 0.00 | 1.97 ± 0.21 | 3.75 ± 1.25 | 1.00 ± 0.00 | 6.0 ± 1.2 |
| `unpunished` | 1.00 ± 0.00 | 3.33 ± 0.32 | 7.75 ± 3.84 | 0.38 ± 0.04 | 52.5 ± 1.5 |
| `frozen` | 0.37 ± 0.03 | 6.06 ± 0.22 | | 0.38 ± 0.04 | |

## Predictions and bars (written 2026-12-30 after seeds 0 to 3, before any other seed)

Conditions: `learned`; `unpunished` (the world's no takes nothing); `frozen` (nothing learned). Means over seeds with
standard errors.

1. **The acts are learned.** `learned`: right at the first try at least 0.95 over wishes 31 to 60, five in a row from
   wish 15 at the latest on average; `frozen` under 0.5.
2. **And learned again when the world changes.** `learned`: at least 0.90 over the last 30 wishes after the change.
3. **The world's no is what unlearns.** `unpunished` learns the first acts (at least 0.90) and does not learn the
   changed ones: under 0.60 after the change, its first try on a changed effector being the old habit in over 0.8 of
   the cases.
4. **Laws.** (a) While nothing is known a wish takes (K + 1) / 2 = 2 tries with the no, each effector tried once at
   most, and more without it: `unpunished` over `learned` by 2 standard errors over the first 9 wishes. (b) A habit
   costs more than ignorance: after the change five right in a row come later than at the start (paired by seed, 2
   standard errors), and the first wishes take more tries than at the start (2.8 against 2.0 on seeds 0 to 3).

## Seeds 4 to 15 (tuning seeds not read before the bars; `results/s12a_tune.txt`)

All bars pass: `learned` 1.00 before and after the change, five in a row from wish 2.4 ± 0.4, then 6.8 ± 1.3;
`unpunished` 0.97 then 0.33, old habit 0.98; `frozen` 0.33. Nothing was changed.

## Report: seeds 100 to 139 (`results/s12a_report.txt`, 40 lives a condition)

| condition | right at the first try, wishes 31 to 60 | tries, first 9 wishes | an effector tried again, first 9 | five in a row from wish | after the change, last 30 | tries, first 9 after | five in a row from wish | first try is the old habit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `learned` | 1.00 ± 0.00 | 1.88 ± 0.07 | 0.58 ± 0.05 | 2.8 ± 0.3 | 1.00 ± 0.00 | 2.98 ± 0.08 | 5.6 ± 0.5 | 0.26 ± 0.01 |
| `unpunished` | 0.95 ± 0.02 | 3.51 ± 0.23 | 2.51 ± 0.23 | 7.4 ± 1.1 | 0.34 ± 0.02 | 5.36 ± 0.18 | 31.3 ± 5.6 | 0.96 ± 0.02 |
| `frozen` | 0.33 ± 0.01 | 5.59 ± 0.17 | 4.59 ± 0.17 | | 0.32 ± 0.01 | 5.45 ± 0.19 | | 0.29 ± 0.03 |

1. **The acts are learned: passed.** 1.00 right at the first try, five in a row from wish 2.8; frozen 0.33.
2. **Learned again when the world changes: passed.** 1.00 over the last 30 wishes.
3. **The world's no is what unlearns: passed.** Without it 0.95 before the change, 0.34 after, the first try on a
   changed effector being the old habit 0.96 of the time; a tenth of its wishes are given up after eight tries.
4. **Laws.** (a) Passed: 1.88 ± 0.07 tries a wish while nothing is known (2 if each effector were tried once; an
   effector is still tried again 0.58 times a wish), 3.51 ± 0.23 without the no. (b) Passed, on the means and their
   standard errors (not paired by seed): after the change five right in a row come at wish 5.6 ± 0.5 against 2.8 ±
   0.3 at the start, and a wish takes 2.98 ± 0.08 tries against 1.88 ± 0.07: a habit costs about one try more than
   ignorance.

The values are those of S10.4's choice of an act, not searched.
## Not yet

- In the agent (S10.4), in place of `told_hand` and `told_effect`; then with the learned moment to choose (S11).
- A Brian2 check.