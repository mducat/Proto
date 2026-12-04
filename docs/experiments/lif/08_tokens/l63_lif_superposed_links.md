# Experiment L63: two links superposed in one store (`l63_lif_superposed_links.py`)

In L62 each module's link store held one link: its target's identity, permuted by the relation. Here one token gets
a second link, of the other relation, so its store holds both at once. A read with either relation then puts the
other link's scrambled units on the address alongside the right identity. The question is what the decode's veto
does to such a superposition.

## The circuit

L62's circuit, with a way back to a token already written:

- **Coming back.** An object shown with the cue `back` recruits no module: `back` vetoes every `rec_k`. Instead, the
  module whose units match the features shown becomes the last module written.
  - The match, `fmatch_k`, counts a coincidence per unit (10 mV each). It is held off by the tonic input (30 mV) and
    lifted by `back` (15 mV), so that it counts only while `back` is shown.
  - One module is kept by a winner-take-all, `bsel`, which lets go between objects.
  - The module kept sets its own `last_k` and drops the others'. So the next object shown with a relation's cue is
    linked from it.
- **The path.** X r1 A r2 B, then A again with `back`, then D with r' (the other relation than r2). A's store then
  holds B's identity permuted by r2 and D's permuted by r'.
- **Why the scrambled units do not form an identity.** L62 chose the permutation so that each permuted identity, read
  back with the other relation, overlaps every identity by one unit at most. So the scrambled units weigh against the
  right identity only through the decode's veto.

**Fixes found while tuning:**
- *The feature match too weak.* The features fire at about 50 Hz, against 340 Hz for L61's agent. At L61's 3 mV a
  coincidence never reached the bias; it is now 10 mV.
- *The match outside `back`.* The objects being written also matched, and the selector, which holds by itself, kept
  a stale module. The match is now lifted by `back` only, and the selector lets go between objects.

## Conditions

| Condition | What changes |
|---|---|
| strict | L62's decode: each identity vetoed by any address unit outside it (30 mV) |
| soft | the veto at 5 mV: a few scrambled units no longer silence the right identity, which wins the register of the token reached on its three coincidences |
| no veto | the decode by excitation alone |

On 8 tuning seeds the veto was tried at 10 mV and at 2 mV:
- at 10 mV, both superposed reads failed, as with the strict veto;
- at 2 mV, the reads passed (0.96 and 0.92), but so did a read with a relation leading nowhere: none fell to 0.21,
  wrong rose to 0.23.

## Questions and measures

**The questions.** From X, three trials a seed:
- **one**: r1, answer A;
- **first**: r1 r2, answer B, through the superposed store;
- **second**: r1 r', answer D, through it too;
- **none**: the other relation than r1, answer none.

**The measures.** The share of each kind answered right (for none, no answer), and **wrong**, a question answered
with the wrong object.

## Results

These were run on 40 report seeds on the GPU (`L63_GPU=8`, 5 min 50 s for the three conditions on an RTX 4070),
with standard errors over seeds (`results/l63_lif_superposed_links_gpu.txt`):

| Condition | One | First | Second | None | Wrong |
|---|---:|---:|---:|---:|---:|
| strict | 0.88 ± 0.03 | 0.04 ± 0.02 | 0.02 ± 0.01 | 1.00 ± 0.00 | 0.00 ± 0.00 |
| soft | 0.97 ± 0.02 | 0.90 ± 0.03 | 0.93 ± 0.02 | 0.95 ± 0.03 | 0.02 ± 0.01 |
| no veto | 0.09 ± 0.04 | 0.00 ± 0.00 | 0.03 ± 0.02 | 0.67 ± 0.05 | 0.10 ± 0.02 |

**One store holds two links.** With a soft veto, both reads through the superposed store are right (0.90 and 0.93),
and a relation leading nowhere still gets no answer (0.95).

**Strict veto.** L62's veto rejects every read of the superposed store (0.04 and 0.02): the other link's scrambled
units silence the right identity.

**No veto.** Without it, the address reaches modules that share a unit with it, as in L62.

**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l63_lif_superposed_links_brian2_check.txt`, 13 min on
Brian2 for 16 runs): the gain of the soft veto over the strict one, paired by seed, on the first superposed read
+0.833 ± 0.089 on Brian2 against +0.875 ± 0.061 on the GPU (difference −0.042 ± 0.076), on the second +0.833 ± 0.089
against +0.875 ± 0.061 (−0.042 ± 0.076), at one step +0.208 ± 0.108 against +0.167 ± 0.089.

## Limits

- **Two links in a store of 12 units.** Its capacity in links per store, or as a function of the store's size and
  the codes' density, is not measured.
- **The veto's strength is set by hand.** It trades the superposed reads against the rejection of a wrong relation.
- **Coming back is cued from outside** (`back`), and the token is found by content: an object held by two tokens
  would be ambiguous.
- **The step runs on L50's clock.**
- **Functional markers only** (§9.3, §9.4).

## Written as text

`experiments/lif/08_tokens/l63_superposed_links/` is L63 in the text form (`proto.lif.lang`): L62's readable circuit, included by
`use "../l62"` (pinned by its shape) in its circuit, values and constants, with the way back (`recruited until back`) (`seen_again`, a coincidence per unit lifted by `back`; `kept`, one token kept; `last += kept[k]`; the others'
`next_written += kept[!=k]`), its values by role, and its protocol. It is the same network as `net_of` with other names (one shape,
`circuit.shape`, in the three conditions), and its protocol gives the same events, reads and measures seed by seed
(`tests/test_lang_protocol.py`); being renamed, it draws other synapses and noise, so it gives other numbers seed by
seed, to be checked statistically as L62's was:

    .venv\Scripts\python -m proto.lif.lang.run experiments/lif/08_tokens/l63_superposed_links --gpu 8

## Then

The roadmap's next steps for item 7 (the token walk on the loop, the context generated inside), then item 8 (the
agent back in a world with senses).
