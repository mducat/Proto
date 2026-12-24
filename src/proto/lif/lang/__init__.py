"""Circuits written as logic: in Python (`logic`) or as text, a folder of `.net`, `.params` and `.consts` compiled
to that logic (the rest of this package).

A circuit is a folder: `circuit.net` (the logic, no values), `circuit.consts` (what changes the graph: counts, codes,
permutations) and `circuit.params` (what changes only quantities: weights, drives, by role). `compile_net(folder,
condition)` reads the three and gives `(config, net, logic)`, as an experiment's `net_of` does; `build(folder)` gives
the `build(condition)` an `Experiment` takes. The design: `docs/design/network_dsl.md`.

`circuit.net`, one statement a line, blocks by indentation:

    part "writing"                          # a named block (`net.part`)
    input tonic, clear_prog                 # inputs (the one named `tonic` drives every NOT)
    input object : OBJECTS                  # an array of inputs, object[0] to object[OBJECTS - 1]
    bus feature : UNITS                     # populations that only sum what reaches them (+=, encode)
    shown = any(object)                     # an OR of a whole array
    gap = !any(object)                      # a NOR
    feature += encode(object, CODES)        # feature[u] driven by every object whose code has u
    module token : MODULES, cleared by clear_prog
    in token:                               # a block run for each copy, k its number
        state taken                         # a latch, cleared with the module
        state unit : UNITS                  # UNITS latches
        state last until gap & next_written # ... also held off while gap & next_written
        free = !taken                       # this copy's free (free[k] outside), from this copy's taken
        recruited = shown while free & !gap & !any(token[<k].free)   # a gate: shown relayed while free fires
                                            # (the left operand the source), vetoed. `a & b` is a conjunction
                                            # by a veto, which does not leak; in a file that declares `gate
                                            # conjunctions` (those written before) it is the same gate as `while`
        unit <- recruited & feature         # written: one gate a unit (a signal and a pattern combine unit by unit)
        taken <- any(unit) & gap
        link <- permute(writing[r] & identity, KEY[r])   # unit u written into link[KEY[r][u]]
        next_written = slow(any(token[!=k].recruited))   # the other copies; token[j].link, token.recruited
        match += agent & unit               # one more input, here a gate a unit
        match floor                         # the tonic input against it
        match = atleast(3, agent & unit)    # the three lines above in one: a bus, its floor, its inputs; the 3
                                            # is what the floor is tuned for (the compiler checks only n <= inputs)
        match = atleast(3, agent & unit) | current[k]   # ... or current[k] alone (a `+=` above the floor)
        others += kept[!=k]                 # all but this copy of an array (kept[<k]: those before it)
    state agent : UNITS cleared by clear_x, clear_prog   # the first clears its latches, the others hold them off
    register reached : MODULES cleared by clear_answer   # one item of MODULES, held
    reached <- decode(address, IDS) as vetoes            # the one identity the address is, or none
    chosen = wta(token.match)               # one of them
    index r : RELATIONS                     # a free index: a statement using r, in no loop that binds it, is made
    asked[r, k] = ask[r] & chosen[k]        # for each value (each r and each k, with `index k : MODULES`; inside
                                            # `in token:`, k stays the copy's)
    lesion "no memory": slot.seen.recurrent # what a condition cuts, by role and part (`slot[1]...`: one copy)
    def pool(n):                            # a function of statements, called as `pool(8)`
    use "L62" @ 7c5e4d3b8ee5                # another experiment's circuit.net, included here; `@`: its shape pinned
    only "the selection", "sel_*"           # a bench: the circuit cut to these parts (or populations), what reached
                                            # them from the rest made inputs of the same name (`compiler.bench`)
    recruited until back                    # an inhibition added to a population defined elsewhere (a veto)
    homonyms landing                        # this file's `landing` and a library's `token.landing` are two things: a
                                            # name two files define is refused without it (`names.check_homonyms`)
    trace <~ port when storing cleared by wipe   # synapses from port onto trace that start at 0 and are written
                                            # whole while port, trace and storing fire together (`motifs.bind`)
    trace <~ port cleared by refuted        # (no `when`) one clear more for synapses a `<~ ... when` made before,
                                            # a library's: what erases a link, added by who uses it

`x[i, j]` is the population `x_i_j`; inside `in token:`, a name the module defines is this copy's, so `unit[u]` is
`unit_k_u`. A state is made once everything is written into it: a latch per unit, set directly by its one writer,
or through a relay `{name}_in` when it has several (or its values say `relay`). Gates made inside a write or a `+=`
are named after their target (`unit_3_5_w0`).

The values of a statement come from `circuit.params`, by role: `token.recruited : GATE, veto=VETO` for what
`recruited = ...` makes in the module `token`, `agent : HOLD, encode=FEATURE, clear=PROG` for a state, `token.match.agent
: gate=TIGHT, w=MATCH` for `match += agent & unit` (the target, then the first name of the source). A line may also
give its values after a colon (`x = a & b : GATE`), which wins. Keys: a gate's (`w_relay`, `w_hold`, ...), `veto`, `w`
(an OR's inputs, a `+=`), `slow`; for a state, a latch's (`w_set`, `w_recurrent`, ...) and `floor`, `relay`, `write`
(the values of its write gates), `until` and `until_w`, `clear`, `encode`; for a register, `motifs.written_register`'s
and `clear`, `write`, `relay`, `decode`, `veto`, `held` (each item's slow self-excitation); for a `+=`, `w`, `gate`.

A lesion names cut points, as a role and a part: a state's `write` (its set, or its relay's inputs), `recurrent`,
`reset`, `inhibition`, `floor`, `clear`, `until`; a gate's `source`, `opener`, `hold`, `veto`; an OR's `inputs` and
`veto`; a NOT's `tonic` and `inputs`; a register's `write`, `clear`, `decode`, `veto`; a `+=` by its role
(`token.match.current`), and `floor` and `until` statements by theirs. A role alone cuts all its parts; a path that
names nothing is an error that lists the cut points there are.

`circuit.consts` and `circuit.params`: `NAME = value` a line, Python expressions with `condition` (the condition
compiled) in scope, `{key: value}` for a set of values, `a | b` to change some of a set, `x ?NAME` an override from
the environment (a number: the variable's value; a set: `key=value,...`), `use "../other"` that folder's file first
(a path not starting with `.` is looked for here and above: `use "lib/inputs"`, the drive of the inputs);
`role : values` a role's values; `default KIND : values` the values of every statement of a kind (gate, any, not,
state, register, wta, drive for a `+=`, floor, until, atleast), under those its role gives. A set's values read as
`WIRE.floor`.

Older forms still read: `x <- s reset r` (a latch written out), `x until c`, `names w "w{}_{}"`, values after a colon.

Subpackages: `compiler` (`parse`: a `.net` translated line for line into Python; `values`: `.consts` and `.params`;
`names`: what a compiled file has made; `compile`: `compile_net`, `build`; `logic`: the operators over `Net`, and the
regimes of each), `runner` (`protocol`: what is shown and when, what is read and what counts; `run`; `tune`),
`viewer` (`view`, `page`, `graph`, `rates`), `experiments` (`ids`, `pins`). The old paths (`proto.lif.lang.compile`,
`python -m proto.lif.lang.run`) still resolve. The tools by name: `python -m proto.lif.lang run FOLDER` (an
experiment's table), `tune`, `sensitivity` and `pairs` (which knobs matter, alone and two at a time), `lint` (what
cannot fire, before a run), `view` (a page of one seed's run), `page`, `rates` (one seed's rates beside the lines
that made them, and the gates that leak), `graph`, `pins`; `experiments/playground/` is an example to start from;
`python -m proto.lif.lang FOLDER` prints a circuit (its equations, copies folded into one line whose varying numbers
are named by the file's loop variables: `writing_{k}_{r}`, `any(recruited_{!=k})`, else by what the array counts:
`object_{o}` for `input object : OBJECTS`, primed when taken, `identity_{u'}`); with `--sources`, each line of
the file with the populations it made; with `--expanded`, the file with its `use`s expanded.
"""

import importlib
import importlib.abc
import importlib.machinery
import sys

# The modules' paths before the subpackages (`proto.lif.lang.compile`, `python -m proto.lif.lang.run`): each resolves
# to its module where it is now, the same module object, and runs it under `-m`.
MOVED = {m: f"{__name__}.{sub}.{m}" for sub, ms in {
    "compiler": ("parse", "values", "names", "compile", "logic"), "experiments": ("ids", "pins"),
    "runner": ("protocol", "run", "tune"), "viewer": ("view", "page", "graph", "rates")}.items() for m in ms}


class _Moved(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path=None, target=None):
        parent, _, name = fullname.rpartition(".")
        if parent == __name__ and name in MOVED:
            return importlib.machinery.ModuleSpec(fullname, self)
        return None

    def create_module(self, spec):
        module = importlib.import_module(MOVED[spec.name.rpartition(".")[2]])
        spec.loader_state = module.__spec__  # the import writes the alias's spec on the module: put it back after
        return module

    def exec_module(self, module):
        module.__spec__ = module.__spec__.loader_state

    def get_code(self, fullname):  # `python -m` an old path: the module where it is now, as __main__
        target = MOVED[fullname.rpartition(".")[2]]
        return compile(f"import runpy; runpy.run_module({target!r}, run_name='__main__', alter_sys=True)",
                       f"<{fullname}, now {target}>", "exec")


if not any(isinstance(f, _Moved) for f in sys.meta_path):
    sys.meta_path.insert(0, _Moved())

from .compiler.compile import build, compile_net  # noqa: F401,E402
from .compiler.logic import Logic, any_of, pair  # noqa: F401,E402
