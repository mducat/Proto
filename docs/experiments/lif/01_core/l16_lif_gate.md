# Experiment L16: a gate in the network starts deliberation (`l16_lif_gate.py`)

The first hand-written rule of `LIFAgent.live` to move into the network. Until now the agent decided when
a need reached `DECIDE_AT = 0.6`, a threshold in Python. Here each need drives a noise-free population of
its own (`need_units`, 20 neurons, `need_bias + need_gain * need` mV of drive), and a gate population
excited by them through `need_gate` starts a deliberation: with `initiation="gate"` the agent deliberates
when the gate fired at 20 Hz or more during its last move. Needs and gate draw nothing from the random
generator, so the network's other spikes are the same as without them (checked by test).

Two forms of gate (`gate` in `LIFConfig`):

- **summed**: one group of 20 neurons excited by every need. Two moderate needs add up and open it.
- **per need** (the default): a group of 20 per need, excited by that need alone. Each need crosses a
  threshold before anything is added, so the gate opens when one need is high, as `DECIDE_AT` does.

The weight `w_need_gate = 0.85` was set on the gate alone, without an agent, and is the same for both; a group
of the per-need gate receives exactly what the summed gate received from one need. Gate rate in Hz, needs
held 300 ms:

| Needs | Summed | Per need |
|---|---:|---:|
| 0.55 and 0 | 11 | 11 |
| 0.6 and 0 | 25 | 25 |
| 0.3 and 0.3 | 20 | 0 |
| 0.4 and 0.4 | 46 | 0 |
| 0.5 and 0.5 | 84 | 2 |

Twenty agents (seeds 1600 to 1619) explore the hub world for 600 moves, then live 120 s with needs fatal
after 30 s or 20 s, under the rules of L13 (peak evaluation, branch blame, 6 plans) with routes read
against true paths. Conditions:

- **hand**: the threshold in the agent (the reference);
- **summed**: the same explored agent with the summed gate;
- **per need**: an agent with the per-need gate, explored again (identically, since needs and gate draw nothing);
- **lesioned**: the per-need gate without `need_gate` (the control);
- **wanders**: never decides.

| Fatal | Condition | Life | Life less hand's | Alive at the end | Decisions | Strongest need at start | Started before 0.6 |
|---|---|---:|---:|---:|---:|---:|---:|
| 30 s | hand | 0.74 | | 0.40 | 2.1 | 0.65 | 0.00 |
| 30 s | summed | 0.70 | -0.04 ± 0.07 | 0.30 | 5.0 | 0.53 | 0.77 |
| 30 s | per need | 0.78 | +0.04 ± 0.08 | 0.55 | 3.6 | 0.57 | 0.75 |
| 30 s | lesioned | 0.79 | +0.05 ± 0.07 | 0.55 | 0.0 | | |
| 30 s | wanders | 0.79 | +0.05 ± 0.07 | 0.55 | 0.0 | | |
| 20 s | hand | 0.42 | | 0.10 | 2.6 | 0.65 | 0.00 |
| 20 s | summed | 0.33 | -0.09 ± 0.07 | 0.00 | 3.3 | 0.54 | 0.71 |
| 20 s | per need | 0.37 | -0.04 ± 0.08 | 0.00 | 2.8 | 0.59 | 0.76 |
| 20 s | lesioned | 0.47 | +0.05 ± 0.11 | 0.05 | 0.0 | | |
| 20 s | wanders | 0.47 | +0.05 ± 0.11 | 0.05 | 0.0 | | |

Life is the share of the 120 s lived, and "life less hand's" is the difference on the same agent, with its
standard error over agents; the other columns are means over agents.

- **The gate is what starts deliberation.** Without `need_gate` the agent never deliberates, and its life
  equals wandering exactly.
- **Per need, the gate matches the hand rule within noise** (+0.04 ± 0.08 at 30 s, -0.04 ± 0.08 at 20 s).
  So one hand rule has moved into the network at no measurable cost. The summed gate does worse at 20 s
  (-0.09 ± 0.07), though not clearly.
- **"Before 0.6" no longer tells the two gates apart.** In the life the per-need gate opens near 0.57 to 0.59
  rather than exactly 0.6 (needs keep rising during a move), so 0.75 of its starts are just below 0.6. The
  hand rule starts at 0.65 on average because it looks only between moves and plans. The weaker need at the
  start, which would show the difference, wasn't recorded.
- **The per-need gate still deliberates more often than the hand rule** (3.6 against 2.1 at 30 s). Why
  wasn't traced; starting slightly earlier is one candidate.
- **The test is weak.** In the hub world a walk finds a resource faster than a decision does (L12, L13), so
  wandering lives longest here too, and a gate that changed when the agent thinks would hardly show in life.
- **Still in the agent:** the readout of the gate is a rate threshold (`active_rate`) on its most active
  group, and the patience after a decision that led nowhere (`RETHINK_MOVES`) is a counter. The gate weight
  was set on deterministic needs, not on these seeds.

Functional markers only (§9.3, §9.4). Running time: 119 min (Cython, three explorations per agent).
