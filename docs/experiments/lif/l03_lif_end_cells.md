# Experiment L03: end cells that pass a state on (`l03_lif_end_cells.py`)

The user's idea: give each assembly a subsystem that generates the chain, so that the same neurons no
longer have to hold a state and let the next one in. Each assembly now has a core of 40 neurons and 20
end cells. The core excites its end cells through a slow synapse (100 ms) and inhibits them through a
fast one (10 ms, standing for local interneurons), so they are silent while it fires and burst once it
stops, as offset cells do. Only end cells carry learned links, by the same STDP as in L02. With the
links gone from the core, it goes back to weaker shared inhibition and stronger recurrence
(`end_cell_config`). Training shows each step for 100 ms with 200 ms between steps.

- **A state holds, and its end is signalled.** After a 30 ms pulse the core stays active 255 ms, against
  18 ms for the L02 core. Its end cells fire at 0 Hz while it holds and at 112 Hz in the 60 ms after it
  stops. Without the fast inhibition they fire throughout (80 Hz).
- **Chains are exact from the first trial.** A cue on A gives exactly A B C D E in 20 of 20 runs after 1,
  2, 5, 10 and 20 trials. A cue on C gives `C D E`, on E gives `E`, and on the untrained F gives `F`,
  each in 20 of 20. Links are clean: A→B is at its maximum (0.80 mV), and B→A, A→C and E→A are 0.00.

  | Condition | 1 trial | 2 | 5 | 10 | 20 |
  |---|---:|---:|---:|---:|---:|
  | End cells | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
  | Same core, links leaving it, no end cells | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 |
  | L02 core, no end cells | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
  | End cells without the fast inhibition | 0.60 | 0.00 | 0.00 | 0.00 | 0.00 |
  | No STDP | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

  Without end cells, the holding core's links grow in every direction (B→A, A→C and E→A about 0.20
  mV) and chains collapse after 2 trials. The L02 core learns nothing with pauses between steps, since
  its links only bridge steps that follow at once. End cells that fire during the whole state learn
  well at first, then lock into two assemblies alternating without end (such as `CECECE…`).
- **Training needs pauses longer than a state holds.** With 0, 100 or 150 ms between steps no run
  learns the chain; with 200 or 300 ms every run does. A held state can't be replaced by the next input,
  the same takeover problem as before, so the next step must arrive after the previous one has ended.
  In a world, that means items must be spaced in time. Experiment L04 adds an input that interrupts a
  held state.
- **Learning in one trial is suspiciously fast.** A burst of end cells against the start of the next
  state gives many spike pairs at once, so a link reaches its maximum in a single trial. That makes
  chains easy here, but also means one wrong pairing would be learned as fast. Rates also remain high
  (about 100 Hz in a held state).

The tension found in L01 and L02 is resolved in this setting by separating the roles: the core holds,
the end cells pass the state on. It remains a hand-designed circuit, though one built from synapse
types and timing rather than from rules about states.

Numbers are from a run on the Cython target; the first run, on NumPy, differed only in the L02 core
holding 19 ms and the same core without end cells giving 0.95 at 2 trials.
