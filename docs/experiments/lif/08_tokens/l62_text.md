# L62 read from its text form (`l62_text.py`)

Not an experiment of its own: L62's protocol and measures (`l62_lif_bound_links.py`) run on the circuit read from
`l62/circuit.net`, the text form written for reading (`proto.lif.lang`). That circuit is L62's network with other
names and in another order: one shape (`circuit.shape`, the graph blind to names and order) with `net_of`, not one
fingerprint, so its synapses and noise are drawn otherwise and it gives other numbers seed by seed. The run checks
that its means fall within the standard errors of L62's (`results/l62_lif_bound_links_gpu.txt`).

    $env:L62T_GPU = "8"; .venv\Scripts\python experiments/lif/08_tokens/l62_text.py

Results: not run yet (2026-12-02). The text form names its inputs and its answer in words; the script maps the
protocol's names onto them (`obj_i` onto `object_i`, `ans_i` onto `answer_i`, ...).
