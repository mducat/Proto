# Experiment 01: the workspace (`e01_workspace.py`)

Concepts are imprinted in advance, so this tests the dynamics, not learning.

- **Ignition.** A 30-step pulse never ignites a state at strength 0.36 or below, ignites in
  90% of runs at 0.40, and always ignites at 0.44 or above. Activity 10 steps after the pulse
  is at most 0.11 below the threshold and at least 0.80 above it. Without broadcast it rises
  gradually instead, staying below 0.35.
- **Selection.** Given two equal stimuli, one wins (activity 1.00 against 0.00, coherence 1.00).
  Without inhibition both stay on (1.00 and 1.00, coherence 0.71).
- **Succession.** Two sustained stimuli give about 14 alternating states of about 178 steps.
  Without adaptation or without broadcast fatigue, the first state is pinned. Without
  inhibition about 3 states form, and the system is ignited 30% of the time instead of 89%.
