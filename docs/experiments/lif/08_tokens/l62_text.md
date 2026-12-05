# L62 written as text (`l62_bound_links/`)

Not an experiment of its own: L62 written as text (`proto.lif.lang`), its circuit in `l62/circuit.net` (with
`.consts` and `.params`) and its protocol in `l62/circuit.protocol`. The protocol gives the events, reads and measures
of `l62_lif_bound_links.py`'s schedule and measure, seed by seed (`tests/test_lang_protocol.py`). The circuit,
written for reading, is L62's network with other
names and in another order: one shape (`circuit.shape`, the graph blind to names and order) with `net_of`, not one
fingerprint, so its synapses and noise are drawn otherwise and it gives other numbers seed by seed. The run checks
that its means fall within the standard errors of L62's (`results/l62_lif_bound_links_gpu.txt`).

    .venv\Scripts\python -m proto.lif.lang run experiments/lif/08_tokens/l62_bound_links --gpu 8

Results (40 report seeds, 100 to 139, on the GPU, run 2026-12-02 with `l62_text.py`, the Python protocol on the
text circuit, since replaced by `circuit.protocol` with the same events; `results/l62_text_gpu.txt`), with L62's from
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

Since that run the file was rewritten (2026-12-03: free indices in place of its loops, `atleast`, `left` renamed
`next_written`, its values by kind): the same shape in the three conditions, so the same network, with other names
and order again; the run above stands statistically, not to the bit.

The text form names its inputs and its answer in words (`object_i`, `answer_i`, where the Python has `obj_i`,
`ans_i`).
