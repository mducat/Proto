# L62 read from its text form (`l62_text.py`)

Not an experiment of its own: L62's protocol and measures (`l62_lif_bound_links.py`) run on the circuit read from
`l62/circuit.net`, the text form written for reading (`proto.lif.lang`). That circuit is L62's network with other
names and in another order: one shape (`circuit.shape`, the graph blind to names and order) with `net_of`, not one
fingerprint, so its synapses and noise are drawn otherwise and it gives other numbers seed by seed. The run checks
that its means fall within the standard errors of L62's (`results/l62_lif_bound_links_gpu.txt`).

    $env:L62T_GPU = "8"; .venv\Scripts\python experiments/lif/08_tokens/l62_text.py

Results (40 report seeds, 100 to 139, on the GPU, run 2026-12-02; `results/l62_text_gpu.txt`), with L62's from
its `net_of` in brackets:

| condition | one | two | three | four | none | wrong |
|---|---|---|---|---|---|---|
| bound | 0.91 ± 0.03 (0.88) | 0.87 ± 0.03 (0.82) | 0.83 ± 0.04 (0.74) | 0.74 ± 0.05 (0.74) | 1.00 ± 0.00 (1.00) | 0.01 ± 0.01 (0.02) |
| one key | 0.93 ± 0.03 (0.87) | 0.89 ± 0.03 (0.81) | 0.82 ± 0.04 (0.73) | 0.74 ± 0.05 (0.72) | 0.06 ± 0.02 (0.14) | 0.33 ± 0.01 (0.31) |
| no veto | 0.10 ± 0.04 (0.08) | 0.00 ± 0.00 (0.01) | 0.07 ± 0.03 (0.06) | 0.00 ± 0.00 (0.04) | 0.57 ± 0.03 (0.54) | 0.14 ± 0.01 (0.16) |

Every difference is within about two standard errors of the difference (the largest: "none" with one key, 0.06
against 0.14, 2.2; "four" without veto, 2.0), and the findings are the same: with the relation bound, a question that
leads nowhere is answered none every time, with one key 6 % of the time, and without the veto the steps fail. The
readable circuit scores a little higher on the steps in both conditions that have them (by 0.03 to 0.09), which a
new draw of synapses and noise can give at this number of seeds; it is the same network by its shape, so no
difference of structure can cause it.

The text form names its inputs and its answer in words; the script maps the protocol's names onto them (`obj_i`
onto `object_i`, `ans_i` onto `answer_i`, ...).
