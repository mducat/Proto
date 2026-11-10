# Experiment 03: states with no input (`e03_spontaneous.py`)

Six unrelated concepts, no stimuli, 4000 steps. Below arousal 0.6 no state ever forms. From
0.6 to 1.0, with noise at 0.05 or 0.15, a stream of about 9 to 18 states appears, reaching
2 to 5 of the 6 concepts and rarely repeating one twice in a row (at most 11% of transitions).
At noise 0.30 it disappears. This was not designed: it appeared when link gain was raised
above inhibition for recall. It needs the right arousal and noise, and the sequences can
fall into loops (one example: `AFBAFEBFABFABFABF`).
