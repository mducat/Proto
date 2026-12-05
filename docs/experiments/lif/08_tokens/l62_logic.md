# L62 written as logic (`l62_logic.py`)

Not an experiment of its own: L62's circuit (`l62_lif_bound_links.py`) written with `proto.lif.lang.compiler.logic`
(`a & b` a gate, `~x` a NOT or a veto, `any_of(xs)` an OR), in the order of `net_of`'s calls. It gives the same
circuit, the same fingerprint in the three conditions (`tests/test_lang_logic.py`), so it has no results of its own.

    .venv\Scripts\python experiments/lif/08_tokens/l62_logic.py            # the circuit as equations
    .venv\Scripts\python experiments/lif/08_tokens/l62_logic.py --check    # each operator's regime, alone on Brian2

The design of the language: `docs/design/network_dsl.md`; its use: `docs/tools.md`.
