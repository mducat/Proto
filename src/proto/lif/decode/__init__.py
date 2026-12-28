"""A decoder: the tokens a network holds and the links between them, read with none of its names.

`record` keeps a run without its names, and the answer apart. Two readers, by where the memory is:

- `written.read_synapses`: in synapses a rule wrote (S03's recruited tokens). It reads the synapses alone, no spike.
- `probed.read_state`: in the cells a wired network keeps on (L62's latches). It reads the wiring and one look at the
  rates, and probes a reduced copy of the network.

`score` compares what was read with the answer. `python -m proto.lif.decode --help`; `docs/design/decoder.md`."""
