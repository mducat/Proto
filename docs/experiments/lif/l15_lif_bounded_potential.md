# Experiment L15: keeping the membrane potential bounded (`l15_lif_bounded_potential.py`)

In L11 to L14 synapses act as currents and adaptation is subtracted whatever the voltage, so the potential
falls far below anything a reversal potential would allow (known problem 15 in `limits.md`). This probe
crosses two changes: conductance-based synapses (reversal at 0 and -80 mV) and bounded adaptation
(`bounded_adaptation`, reversal at -85 mV, new here). Current synapses with subtracted adaptation are the
control.

**No weight was tuned again.** Every condition uses `binding_config`, whose weights were picked with
current-based synapses. So this measures what the switch costs the agent as it stands, not what bounded
potentials could do after tuning.

Ten agents (seeds 1500 to 1509, the same in every condition) explore the hub world for 600 moves, then make
one decision from starts 0, 2 and 9 for each need, with the rules of L13 (peak evaluation, branch blame, 6
plans) and routes read against true paths. The potential of one neuron per assembly is sampled every 5 ms
during decisions.

| Synapses | Adaptation | Reached | Plans | True paths learned | False links per place | Resource bound to its place | Rate held (Hz) | Time active | Lowest (mV) | Samples below -100 mV |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Current | Subtracted | 0.78 | 1.9 | 1.00 | 0.0 | 1.00 | 71 | 0.67 | -726 | 0.34 |
| Current | Bounded | 0.27 | 2.9 | 1.00 | 0.1 | 0.80 | 86 | 0.73 | -740 | 0.33 |
| Conductance | Subtracted | 0.02 | 5.0 | 0.98 | 3.7 | 0.50 | 179 | 0.97 | -102 | 0.00 |
| Conductance | Bounded | 0.03 | 5.2 | 0.97 | 3.2 | 0.80 | 191 | 0.98 | -83 | 0.00 |

Lowest is the minimum over all agents; the other columns are means over agents.

- **The deep potentials come from inhibition.** Bounding adaptation alone leaves the lowest potential and the
  share below -100 mV unchanged (-740 mV, 0.33). Conductance synapses alone bring it to -102 mV, and both
  together to -83 mV.
- **With these weights, conductance synapses break the agent.** Some place is active 0.97 of the time, at
  about 180 Hz against 71, false links appear (3.7 per place), and almost no decision succeeds (0.02). The
  likely reason is that inhibition, scaled to mean the same at threshold, is weaker on a neuron below
  threshold; that was not traced.
- **Bounding adaptation alone costs too** (0.78 to 0.27), though the map is learned as well as before. Why
  plans fail then was not traced.
- **This doesn't settle whether unbounded potentials harm the agent.** The two bounded forms were not tuned,
  and the control was. All it shows is that they can't be switched on without tuning again.
- The control reaches 0.78 on these seeds, against 0.68 for the same rules on the seeds of L13.

Ten agents, six decisions each. Functional markers only (§9.3, §9.4). Running time: 34 min (Cython).
