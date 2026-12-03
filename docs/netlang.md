# Writing a circuit in the text form (netlang): a quick reference

For whoever writes a new spiking-core experiment (the rule in `CLAUDE.md`: new experiments are written this way).
The full design and its history: `docs/design/network_dsl.md`; the package docstring of `proto.lif.lang` lists every
statement. Examples to copy from: `experiments/playground/` (small), `experiments/lif/08_tokens/l62/` (a full
experiment), `l63/` (one built on another with `use`).

## The folder

An experiment is a folder of four files:

| File | Holds |
|---|---|
| `circuit.net` | the logic: populations and how they are wired, no numbers but counts |
| `circuit.consts` | what changes the graph: counts, codes, permutations (`MODULES = 8`, `CODES = [...]`) |
| `circuit.params` | what changes only quantities: weights, by role (`token.unit : STORE, write=WRITE`) |
| `circuit.protocol` | conditions, seeds, measures, and one seed's schedule (what is shown when, what is read) |

    .venv\Scripts\python -m proto.lif.lang FOLDER                 # the equations, size, fingerprint
    .venv\Scripts\python -m proto.lif.lang FOLDER --sources       # each .net line with the populations it made
    .venv\Scripts\python -m proto.lif.lang FOLDER --expanded      # circuit.net with its `use`s expanded
    .venv\Scripts\python -m proto.lif.lang FOLDER --check         # each operator's values tested alone (Brian2)
    .venv\Scripts\python -m proto.lif.lang.view FOLDER --until 12000 --gpu --open   # a page of one seed's run
    .\view.ps1 l62 --until 12000                                  # the same by name (asks if none), GPU, opened
    view.pyw (double-click)                                       # the same in a small window, no terminal
    .venv\Scripts\python -m proto.lif.lang.run FOLDER --gpu 8     # the experiment: all seeds, its table
    .venv\Scripts\python -m proto.lif.lang.rates FOLDER --read 3 --gpu   # one seed: each line's rates, the gates that leak

FOLDER is a path, from the project or from `experiments/` (`lif/08_tokens/l64`), or a folder's name (`l64`) or a prefix
only one folder has. The page's card *rates by line* shows the same rates and leaks as `.rates`, over the whole run or
any read's window. Run from PowerShell (Brian2 compiles with MSVC there). An experiment written so needs no Python file; it gets its
`docs/experiments/` file and its README line like any other.

## `circuit.net` in one screen

```
module token : MODULES, cleared by clear_prog   # copies of a module; its states cleared by clear_prog
index r : RELATIONS                             # a free index: a line using r, in no loop binding it, runs per r
index k : MODULES                               # outside `in token:`, k runs over the tokens; inside, k is the copy's

part "a named block"                            # parts group the view and the page
    input tonic, clear_prog, go                 # inputs (`tonic` drives every NOT); turned on by the protocol
    input object : OBJECTS                      # an array: object_0 ... object_10
    bus feature : UNITS                         # a population that only sums what reaches it by +=
    feature += encode(object, CODES)            # object i onto the units of CODES[i]
    shown = any(object)                         # an OR
    gap = !any(object)                          # a NOR (driven by tonic, inhibited by each)
    g = go while shown & !gap                   # a gate: go relayed while shown fires, vetoed by gap
    in token:                                   # run once per copy, k its number
        state taken                             # a latch (cleared with the module)
        state unit : UNITS                      # UNITS latches
        state fresh, moved cleared by again, start   # several states, the same size, until and clears
        state last until gap & next_written     # ... also held off while the condition holds
        free = !taken                           # this copy's names inside; token[<k].free, token[!=k].x outside
        recruited = shown & free & !any(token[<k].free)
        unit <- recruited & feature             # written into, unit by unit (signal & pattern)
        taken <- any(unit) & gap
        match = atleast(3, agent & unit) | current[k]   # a bus, its floor, its inputs; | an input firing it alone
        writing[r] = relation[r] & last         # per relation (free index r)
        link <- permute(writing[r] & identity, KEY[r])
    register reached : MODULES cleared by clear_answer  # one item of several, held
    reached <- decode(address, IDS)             # the one code the pattern is, or none (vetoes)
    chosen = wta(token.match)                   # one of several
    code[TO] += light[FROM]                     # two lists of indices: light[FROM[n]] onto code[TO[n]]
    others += kept[!=k]                         # all but this copy of an array (kept[<k]: those before, [>k]: after)
    recruited until back                        # an inhibition added to a population defined elsewhere
    lesion "no veto": reached.veto              # a condition's cut, by role and part (slot[1].seen.recurrent: one copy)
    use "../l62" @ 7c5e4d3b8ee5                 # another folder's circuit included; @ pins its shape
```

`a while b` and `a & b` are one operator, a gate: `a` (the left operand) is the source, relayed while `b` fires;
`while` reads better where the source is a brief signal (`cue while seen`), L62 writes `&` throughout.
`x[i, j]` is the population `x_i_j`. `def f(...):` defines a function of statements; `for` and `if` are Python's.
Order is free: a name may be used before the line that defines it.

## `circuit.params`

```
use "lib/tokens"                    # the tokens family's sets (experiments/lib/tokens); "../l62" for a sibling
STORE = HOLD | {w_set: 20, floor: 2}   # a set: GATE | {...} changes some of its values
READ = GATE | {w_hold: 150 ?L62_READ_HOLD}   # ?NAME: overridden by that environment variable

default gate     : GATE             # the values of every gate, under those of its role
default state    : HOLD             # kinds: gate, any, not, state, register, wta, drive (+=), floor, until, atleast, input
default drive    : w=WANT
default input    : drive=25         # an input on: its drive in mV (25, about 47 Hz, unless given), or rate=Hz
                                    # (experiments/lib/inputs: the sets and the table of rate against drive)

reached          : decode=10, veto=30      # a role: the name it defines (outside modules)
cue              : rate=80                 # an input's rate when on (Hz, through INPUT_RATES), or drive=35 (mV)
token.unit       : STORE, write=WRITE      # in a module: module.name

in token:                                  # the roles indented under it are the module's (token.)
    unit, link   : STORE, write=WRITE      # several roles with the same values
    match        : floor=17                # atleast's floor
    match.agent  : gate=TIGHT, w=3         # a += edge: target, then the first name of the source
```

A role written again (in a file that `use`s another) replaces the earlier one whole. Values used once are best
written in their role, not in a set.

## Pitfalls

- **A gate's source is its left operand** (`while` or `&`, the same). `cue while seen` relays the cue while `seen` holds; `seen while cue`
  relays the latch (about 200 Hz, for as long as it holds) and leaks through the gate. Put the brief signal on the
  left; the compiler warns when a state or register item is a gate's source under a weak hold.
- **Every projection needs values.** A missing role is an error naming it (`give token.x : ... in circuit.params`),
  unless a `default` of its kind covers it. A `+=` needs a `w` (on its edge, its target, or `default drive`).
- **The notation hides rates.** A pattern of three units at 340 Hz onto an `any` makes 400 Hz, which a gate's hold of 30
  does not hold back. `proto.lif.lang.rates FOLDER --read n` runs one seed and prints each line with the rates of what
  it made over that read's window, then the gates that fire while their opener is shut, with their source's rate
  and hold (`--trace a,b,c` for rates in bins of 50 ms). Run it on a tuning seed before tuning by hand.
- **`atleast(n, ...)` and `!x` are logic only by their tuning**: the floor (or the tonic drive) does the work, n
  is only checked against the number of inputs. Check a new operator's values with `--check`, and the circuit on a
  page (`proto.lif.lang.view`).
- **A name never defined is an error** with the nearest names the file defines (a typo: `leave` for `left`).
- **Changing the language**: circuits already written (L62, L63, playground) keep their fingerprint, or keep their
  shape and you say which changed (`circuit.fingerprint`, `circuit.shape`; the tests in `tests/test_lang_*.py`).
- **New mechanisms get a lesioned control**: a `lesion "..."` line and a condition in the protocol.
- **Missing a construct** (plasticity, inputs from a world, actions)? Extend `proto.lif.lang` (`parse.py` for the
  statement, `compile.py` for what it makes, a test) instead of writing the circuit in Python.

## `circuit.protocol`

```
experiment L64T                     # its name: its environment is L64T_GPU, L64T_ONLY, L64T_TRACE
conditions "intact", "no veto"      # the lesions of circuit.net, by condition name
seeds "L64"                         # report seeds; L64_SEEDS=tuning for the tuning ones, L64_N=n
measure recall = correct("recall")  # share of reads of that kind giving the expected answer
measure wrong = wrong()

def show(o):
    pulse object[o] for SHOW        # an input on for SHOW ms from now; the clock does not move
    pulse cue for SHOW at 80 Hz     # at a drive of its own (`at 30 mV`, or a rate); `on x at ...` too
    wait SHOW + GAP                 # the clock moves

schedule:                           # one seed, one condition (`seed`, `condition` in scope)
    on tonic
    off recording                   # spikes kept only over the reads
    for trial in TRIALS:
        rng = draw(64, trial)       # seeded by the seed and these numbers
        o = rng.integers(OBJECTS)
        show(o)
        read answer over 100 above 20 as "recall" expect o
        read answer at onset of found over WINDOW as "walk" expect o   # the answer when `found` first holds
                                    # (50 Hz over 100 ms) in the last WINDOW ms, none if it never does
```

`measure time = time("walk")` gives the mean onset (ms) of the reads at an onset answered right. A register's
values may say `held=0.3`: each item's own slow self-excitation (L64's current token). A `+=` that makes a gate
(`x += a & b`) needs `gate=...` in its role: the compiler refuses it otherwise, rather than use the motif's defaults.
Inside `in slot:` a role is `slot.x` (`slot.rel_now.pick`), even for an array declared outside the module.

Other lines are Python; the consts and params are in scope.
