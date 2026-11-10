# The spiking core (`src/proto/lif/`)

The rate model (experiments 01 to 10) relies on rules written by hand at every level. The spiking
core is a second version, built to replace them with local mechanisms one at a time, each checked
against the rate model's results and given a control without it. It runs on Brian2's Cython target where a compiler
works, and on NumPy otherwise (see [Running time](../../tools.md#running-time)).

A concept is an assembly of 40 excitatory LIF neurons with recurrent synapses, spike-frequency
adaptation and membrane noise. All assemblies share one population of 40 inhibitory neurons, whose
synapses onto each assembly are scaled by that assembly's inhibitory weight (§3, not used yet). Links
between assemblies start at zero and change only by pair-based STDP. They act through a slow synapse
(100 ms, like NMDA), while inhibition is fast (10 ms). Nothing computes coherence or picks a winner.
`LIFCore.states` reads afterwards which assemblies were active above 20 Hz for at least 20 ms. The
weights were picked on seeds 0 to 3 and 100 to 102, and results use seeds 1000 to 1019.
