"""Experiment L07: binding by co-activity, alongside chains, on the competitive core.

Experiment 02 bound two concepts presented together: trained A+B ignite as one state, and a cue on A
brings B. Here the cores of different assemblies are joined by associations learned by the minimal
triplet rule of Pfister and Gerstner (2006): a postsynaptic spike potentiates in proportion to recent
presynaptic spikes times its own slower trace, so between independent neurons potentiation wins only
above about 19 Hz. No gate is coded. Successor links still leave the end cells, as in L03 to L06.

One network learns a chain A B C D E (100 ms per step) and a pair F+G presented together (150 ms),
interleaved, for 20 trials. H is never trained.

A. Joint learning, with pauses between chain steps of 200 ms (longer than a held state, so steps never
   overlap) and 50 ms (shorter, so each step arrives while the previous one still holds). Controls: no
   associations. Read: the chain from a cue on A, F+G as one state, a cue on F bringing G, the untrained
   F+H giving one winner, and H alone.
   Also a staggered pair: F alone for 50 ms, then F and G for 100 ms (as in experiment 02).
B. Strength of the paired input, from 10 to 25 mV: rate reached during training and the association
   learned, to see whether binding needs a state.

Parameters were picked on one network of 8 replicas (seed 0); results use 4 networks (seeds 1000 to
1003) of 5 replicas. Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l07_lif_binding.py
"""

from collections import Counter
from dataclasses import replace

import numpy as np

from l05_lif_saturation import REPLICAS, SEEDS, pooled
from proto.lif import LIFConfig, LIFCore, Stimulus, binding_config, competitive_config

LETTERS = "ABCDEFGH"
F, G, H = 5, 6, 7


def order(core: LIFCore, start: float, replica: int) -> str:
    """The order in which assemblies become the most active one, above the active rate."""
    _, rates = core.rates(start, core.t, replica)
    sequence: list[int] = []
    for column in rates.T:
        if column.max() >= core.config.active_rate:
            k = int(column.argmax())
            if not sequence or sequence[-1] != k:
                sequence.append(k)
    return "".join(LETTERS[k] for k in sequence)


def held(core: LIFCore, start: float, replica: int) -> str:
    """The set of assemblies that held the longest state since `start`."""
    states = core.states(start, core.t, replica)
    best = max(states, key=lambda s: s.offset - s.onset, default=None)
    return "".join(LETTERS[k] for k in best.concepts) if best else "-"


REST = 1500  # ms before each test: a bound state leaves adaptation that takes about this long to fade


def probe(core: LIFCore, stimuli: tuple[Stimulus, ...], ms: float, read) -> list[str]:
    core.run(REST)
    start = core.t
    core.run(ms, stimuli)
    core.run(1500 if read is order else 300)
    return [read(core, start, r) for r in range(core.replicas)]


def present_pair(core: LIFCore, staggered: bool, strength: float = 25.0) -> None:
    if staggered:
        core.run(50, (Stimulus(F, strength),))
        core.run(100, (Stimulus(F, strength), Stimulus(G, strength)))
    else:
        core.run(150, (Stimulus(F, strength), Stimulus(G, strength)))


def joint_batch(config: LIFConfig, gap: float, staggered: bool, replicas: int, seed: int) -> list[dict]:
    core = LIFCore(replace(config, concepts=len(LETTERS)), seed, replicas)
    for _ in range(20):
        for k in range(5):
            core.run(100, (Stimulus(k, 25.0),))
            core.run(gap)
        core.run(800)
        present_pair(core, staggered)
        core.run(800)
    core.set_learning(False)
    reads = {
        "chain": probe(core, (Stimulus(0, 25.0),), 30, order),
        "F+G": probe(core, (Stimulus(F, 25.0), Stimulus(G, 25.0)), 150, held),
        "F+H": probe(core, (Stimulus(F, 25.0), Stimulus(H, 25.0)), 150, held),
        "cue F": probe(core, (Stimulus(F, 25.0),), 30, held),
        "cue H": probe(core, (Stimulus(H, 25.0),), 30, held),
    }
    rows = []
    for r in range(replicas):
        row = {key: value[r] for key, value in reads.items()}
        if config.association_max:
            row["associations"] = tuple(core.association(a, b, r) for a, b in ((F, G), (G, F), (0, 1), (1, 2)))
        rows.append(row)
    return rows


def strength_batch(config: LIFConfig, strength: float, replicas: int, seed: int) -> list[tuple]:
    """Train F+G at one strength; per replica: rate during the last presentation, association F>G, and
    whether a cue on F (at 25 mV) then brings G."""
    core = LIFCore(replace(config, concepts=len(LETTERS)), seed, replicas)
    for _ in range(20):
        core.run(600)
        start = core.t
        present_pair(core, False, strength)
    end = core.t
    core.set_learning(False)
    cue = probe(core, (Stimulus(F, 25.0),), 30, held)
    rows = []
    for r in range(replicas):
        _, rates = core.rates(start, end, r)
        rows.append((rates[[F, G]].mean(), core.association(F, G, r), cue[r] == "FG"))
    return rows


def summary(rows: list[dict]) -> str:
    chain = np.mean([r["chain"] == "ABCDE" for r in rows])
    pair = np.mean([r["F+G"] == "FG" for r in rows])
    recall = np.mean([r["cue F"] == "FG" for r in rows])
    winner = np.mean([len(r["F+H"]) == 1 for r in rows])
    alone = np.mean([r["cue H"] == "H" for r in rows])
    return f"{chain:7.2f} {pair:7.2f} {recall:7.2f} {winner:7.2f} {alone:7.2f}"


def main() -> None:
    bind, none = binding_config(), competitive_config()
    print(f"{len(SEEDS) * REPLICAS} agents per condition ({len(SEEDS)} networks of {REPLICAS} replicas).\n")

    print("A. Shares: exact A B C D E from a cue on A, F+G held as one state, a cue on F giving F+G,")
    print("   F+H giving one winner, a cue on H giving H alone. Then associations (mV): F>G G>F A>B B>C")
    print("  condition                        chain    F+G  cue F    F+H  cue H")
    results = {}
    for name, c, gap, staggered in (("associations, 200 ms pauses", bind, 200, False),
                                    ("no associations, 200 ms pauses", none, 200, False),
                                    ("associations, 50 ms pauses", bind, 50, False),
                                    ("no associations, 50 ms pauses", none, 50, False),
                                    ("associations, staggered pair", bind, 200, True)):
        rows = results[name] = pooled(joint_batch, c, gap, staggered)
        links = (np.mean([r["associations"] for r in rows], axis=0) if c.association_max else ())
        print(f"  {name:<31} {summary(rows)}   " + " ".join(f"{v:.2f}" for v in links), flush=True)

    print("\n  Most common reads, associations with 200 ms pauses, then with 50 ms pauses:")
    for name in ("associations, 200 ms pauses", "associations, 50 ms pauses", "associations, staggered pair"):
        rows = results[name]
        print(f"    {name}: " + "; ".join(f"{key} {Counter(r[key][:10] for r in rows).most_common(2)}"
                                         for key in ("chain", "F+G", "cue F")))

    print("\nB. Strength of the paired input during training (20 presentations of F+G)")
    print("  strength (mV)   rate (Hz)   F>G (mV)   cue F gives F+G")
    for strength in (10.0, 14.0, 18.0, 22.0, 25.0):
        m = np.mean(pooled(strength_batch, bind, strength), axis=0)
        print(f"  {strength:13.0f}   {m[0]:9.1f}   {m[1]:8.2f}   {m[2]:15.2f}", flush=True)


if __name__ == "__main__":
    main()
