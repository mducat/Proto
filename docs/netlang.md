# Writing a circuit in the text form (netlang): a quick reference

For whoever writes a new spiking-core experiment (the rule in `CLAUDE.md`: new experiments are written this way).
The full design and its history: `docs/design/network_dsl.md`; the package docstring of `proto.lif.lang` lists every
statement. Examples to copy from: `experiments/playground/` (small), `experiments/lif/08_tokens/l62_bound_links/` (a full
experiment), `l63_superposed_links/` (one built on another with `use`).

## The folder

An experiment is a folder of four files:

| File | Holds |
|---|---|
| `circuit.net` | the logic: populations and how they are wired, no numbers but counts |
| `circuit.consts` | what changes the graph: counts, codes, permutations (`MODULES = 8`, `CODES = [...]`) |
| `circuit.params` | what changes only quantities: weights, by role (`token.unit : STORE, write=WRITE`) |
| `circuit.protocol` | conditions, seeds, measures, and one seed's schedule (what is shown when, what is read) |

Names (`docs/design/experiment_naming.md`): one experiment is one id, one folder, one doc, one line of
the status table (`docs/experiments/README.md`). The folder is `lNN_<slug>/` under its family, a folder per question, with consecutive numbers (`FAMILIES` in
`src/proto/experiments.py`: `08_tokens/l64_bound_walk/`, the doc's slug without `lif_`);
its steps are numbered subfolders (`l66_closed_loop/2_world/` is L66.2), its variants named ones
(`l62_bound_links/faithful/` is L62.faithful); a gate experiment, run only as its gates, is
`experiments/gate/gNN_<slug>/` (G01, no families: `experiments/gate/README.md`). The id comes from the path (`proto.lif.lang.experiments.ids`); every tool takes an
id (`L66.2`), a path, a folder's name from before the ids (`l66_world`) or a word only one folder has (`world`).
`circuit.net` opens with its title and its description, the comments right after it, which the tools show:

    title "The moves carried out in the world, the place reached checked"
    # Added to L65: the move taken (`act`), which the world carries out, and the place the world then shows,
    # compared with the token the move reached.
    use "lib/map/tour_walk" @ 7af16dbeae8e

Comments say why, not what the line already says.

**Short names for the pages.** A part is named by a sentence, too long for the page's list, its score or a node drawn
small. There its name is cut from the sentence and its group is the folder that writes it. A folder may say
better in an optional `parts.names` beside its `circuit.net`:

    group Supposing and doubt
        next supposition = the next supposition
        ways = module way

After `=`: the part's name or its start, or `module` and a module's name (its count is added, `ways ×4`). The names of
the libraries a circuit `use`s come with them (as the libraries are now, whatever their pin); the experiment's own win. The compiler, the pins and the
runs' keys do not read this file: naming a part changes no fingerprint and runs nothing again (`proto.lif.view.names`).

**Libraries: experiments use libraries, libraries use libraries.** An experiment `use`s only libraries
(`experiments/lib/`), never another experiment; a library `use`s only other libraries, pinned (`@`), never an
experiment, so that a change to an experiment never reaches a library, and a change to a library reaches another only
once it is pinned again (tests check both). Libraries stack: `lib/map/tour_walk` is `lib/map/bound_links` and the lines after
its `use`, `lib/map/map` is `tour_walk` and the map's fixes, `lib/map/map_plan` is `map` and L67's plan; each is written as
its base's `use` and its own lines, in its four files (`--expanded` shows the whole). A base goes into
`lib/` once two experiments build on it (`lib/map/bound_links`: L62, for L62 to L65a; `lib/map/tour_walk`: L65 as published,
for L65 and L66; `lib/map/map_plan`: the parts L67.1 and L67.2 shared); one that serves a single experiment is copied into
it (L63's lines in L65a). Variants of a module:
when only values change, one library with named sets or `?knobs`; when a few lines are added, the library and the
experiment's own lines after its `use` (new populations, `x += ...`, `until`, `lesion` to cut a projection); when the
structure differs, a library that takes lines out of another: `use "lib/map/map_plan" @ <pin> without writing, coming, asked`
removes every statement of the library (and of those it uses) that names one of these populations (its definition, what
is written into it, what reads it), and the user writes its own in their place (`lib/map/map_plan_shared`: the links
written and read through a shared binding). The names the rest of the library reads must still be defined (an unknown
name is an error, as anywhere); a name no line mentions, or a declaration of several states (`state a, b`), is refused; inputs or buses declared together (`input a, b`) lose the one named and keep the others.
`--expanded` shows each line taken out as `pass  # without name: the line`. The pin is the library's own shape, as
without `without`. A library whose parts are turned on by constants (`if PUT_DOWN == 1:`, given by the experiment after
its `use`) names them on a line `switches PUT_DOWN, ...`: a part that is off is not in its shape, so its pin is then a
hash of the shape and of the file's statements (`lib/kinds/kind_rules`).
The libraries are grouped in folders (`map/`, `questions/`, `puzzles/`, `kinds/`, `agent/`, `emergent/`; `signs` and `inputs` at the
root; `experiments/lib/README.md`), and a `use` gives the whole path, `lib/map/tour_walk`. The files written before the
groups (2026-12-24) keep the shorter one, `lib/tour_walk`, which still resolves; `lib/map` and `lib/kinds` are there the
libraries, not the groups.
What each library builds, its inputs, knobs, users and the names its users read or bend: `experiments/lib/CATALOGUE.md`,
generated (`python -m proto.lif.lang catalogue`; a test fails when it is not current). Read it before writing a part,
and give a new library a `title` and a description, the only part of its entry written by hand. The copies kept for pinned `use`s (`experiments/.pins/`) are pruned each time a new
one is kept, of those no circuit needs any more (`python -m proto.lif.lang pins` lists them, with what pins each).

    .venv\Scripts\python -m proto.lif.lang FOLDER                 # the equations, size, fingerprint
    .venv\Scripts\python -m proto.lif.lang FOLDER --sources       # each .net line with the populations it made
    .venv\Scripts\python -m proto.lif.lang FOLDER --expanded      # circuit.net with its `use`s expanded
    .venv\Scripts\python -m proto.lif.lang flat L101              # the circuit and its libraries as one block to read: results/flat/L101.net
    .venv\Scripts\python -m proto.lif.lang FOLDER --check         # each operator's values tested alone (Brian2)
    .venv\Scripts\python -m proto.lif.lang view FOLDER --until 12000 --gpu --open   # a page of one seed's run
    .venv\Scripts\python -m proto.lif.lang page L62 --until 12000   # the same by id (asks if none), GPU, opened; `--main`: the main condition only (the protocol's first), `--only a,b`: those named
    .venv\Scripts\python -m proto.lif.lang page L83 --lite --main   # the same page run as logic (`--lite`: a boolean per population, 200 Hz when on; never a result), written as `..._lite.html`
    view.pyw (double-click)                                       # the same in a small window, no terminal
    .venv\Scripts\python -m proto.lif.lang run FOLDER --gpu       # the experiment: all seeds, its table (batches sized by the circuit; `--gpu n`: n copies at a time; `--all`: its extra conditions too)
    .venv\Scripts\python -m proto.lif.lang run FOLDER --lite      # the same as logic, a boolean per population, on the CPU in seconds: a check of the logic, never a result (docs/tools.md); `timeline --lite` too
    .venv\Scripts\python -m proto.lif.lang run FOLDER --gates     # the same as its gates: one node per operator, the motifs' double negations folded, event by event in compiled code (5 to 10 times faster than --lite, the same rows); `timeline --gates`, `page --gates` too
    .venv\Scripts\python -m proto.lif.lang gates FOLDER --only "^unit_"   # the circuit as boolean equations (`a & b`, `any(...)`, `!v`, a threshold gate as its sum)
    .venv\Scripts\python -m proto.lif.lang graph FOLDER --open    # the blueprint alone: a node per .net line
    .venv\Scripts\python -m proto.lif.lang rates FOLDER --read 3 --gpu   # one seed: each line's rates, the gates that leak
    .venv\Scripts\python -m proto.lif.lang timeline FOLDER --gpu --window 3500:13300 --only "run|found|step_"   # one seed as text: inputs, populations starting (+) and stopping (-), reads, failed expectations
    .venv\Scripts\python -m proto.lif.lang replay L76 --gpu --seed 0 --open   # one seed replayed in its world: the scene and what the protocol shows of the network (`world`, `display`)
    .venv\Scripts\python -m proto.lif.lang diff L65:tokens "L65:no search" --gpu --window 0:13000   # two runs (seeds @n, conditions, folders, --b KNOB=v): the populations that diverge first
    .venv\Scripts\python -m proto.lif.lang timeline L65 --gpu --window 38500:47750 --checkpoint 38500   # the state at 38.5 s saved once (.checkpoints/), later runs go on from it (rates, timeline, diff)
    .venv\Scripts\python -m proto.lif.lang tune FOLDER --knob NAME=1,2 --gpu 2   # ?NAME knobs against the values as written, seed by seed (docs/design/tuning.md)
    .venv\Scripts\python -m proto.lif.lang triage --from results/rows/L92_2026-12-13_021500.json   # the rows a run kept: each failed question, where it broke, no run
    .venv\Scripts\python -m proto.lif.lang triage FOLDER --gpu 2  # the same on a run of its own (`question`, `cause`)
    .venv\Scripts\python -m proto.lif.lang lint FOLDER           # before a run: what cannot fire, gates never opened, weights out of range
    .venv\Scripts\python -m proto.lif.lang sensitivity FOLDER --gpu 2   # every ?NAME moved by ±20 %, ranked by what the objective feels
    .venv\Scripts\python -m proto.lif.lang innate               # the innate share of the emergent circuits (docs/design/innate_share.md); `innate L128 S07.2:value` for any other
    .venv\Scripts\python -m proto.lif.lang pairs FOLDER --gpu 2  # the knobs that matter, two at a time, and their interaction

FOLDER is a path, from the project or from `experiments/` (`lif/08_tokens/l64_bound_walk`), or a folder's name (`l64`) or a prefix
only one folder has. The blueprint (on the page, or alone with `.graph`) draws a node per line of `circuit.net` and copy, its copies
folded (×N), its inputs named by what reaches them (`in`, `opener`, `inhibits`, `reset`, `floor`), the values its
roles gave it (resolved) under its text; each part laid out alone, its links routed. Past 60 nodes each part (a section
under its comment, a module's block) starts as a card, opened by its button or a double click; between parts, one link
per pair of parts (as wide as its projections, grey when of several kinds, faint when it runs back against the flow),
the parts laid out left to right by those links; a node's own links to other parts show when it is hovered or chosen.
`--motifs` draws a node per motif
instead. The page's card *rates by line* shows the same rates and leaks as `.rates`, over the whole run or
any read's window. Run from PowerShell (Brian2 compiles with MSVC there). An experiment written so needs no Python file; it gets its
`docs/experiments/` file and its line in the status table like any other.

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
    both = held & shown                         # a conjunction by a veto: held relayed, shut while shown is silent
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
    register reached : MODULES cleared by clear_answer  # one item of several, held (in a module's block, a register or a `wta` for each copy, of a size of its own if it is given by `k`: S17)
    reached <- decode(address, IDS)             # the one code the pattern is, or none (vetoes)
    chosen = wta(token.match)                   # one of several
    ring beat : BEATS started by turn stopped by halt   # phases that follow one another by themselves: a clock
    code[TO] += light[FROM]                     # two lists of indices: light[FROM[n]] onto code[TO[n]]
    others += kept[!=k]                         # all but this copy of an array (kept[<k]: those before, [>k]: after)
    trace <~ port when storing cleared by wipe  # synapses that start at 0, written whole while the three fire together
    hidden += weights(pixel, EYE_IN)            # by a matrix of the .consts (matrix("eye.npz", "in")): a trained network
    recruited until back                        # an inhibition added to a population defined elsewhere
    sel[0] until done_ask, timer_ask            # one from each (`done_ask | timer_ask` would add an OR population)
    lesion "no veto": reached.veto              # a condition's cut, by role and part (slot[1].seen.recurrent: one copy)
    only "the selection", "done"                # a bench: the circuit cut down to these parts, the rest made inputs
    homonyms landing                            # `landing` is also a library's `token.landing`, on purpose (below)
    agents "a", "b"                             # the run holds one whole copy of this circuit for each (below)
    channel ear <- mouth : w=HEARD              # what an agent's `mouth` drives in every other (0: the channel cut)
    use "L62" @ 7c5e4d3b8ee5                    # another experiment's circuit included, by id; @ pins its shape
```

**Several agents** (L102): with `agents`, `circuit.net` is still one agent's, and every tool that reads a circuit shows
one; a run has a copy for each, `a_current_3` and `b_current_3`, with synapses of its own, joined by the `channel` lines
alone (two arrays of one length, unit by unit). In the protocol `agent "a"` says to whom what follows is done, and from
whom it is read; the names are written as ever. `timeline --only` sees the names with their agent's.

`rest "b"` puts an agent at rest and `rouse "b"` wakes it: on the GPU its neurons are not computed in between, and it
goes on from the state it was left in (a latch held is still held; what the other sent it meanwhile is dropped). For
the stretches in which an agent only waits for the other: nothing is sent to it that matters and nothing reads it (a
read looks back over its window, so wait after a `rouse` before reading). Brian2 ignores both lines, and
`PROTO_NO_REST=1` in the environment makes the GPU ignore them too, which gives the run to compare with
(`docs/tools.md`).

`a & b` and `a while b` are two operators:

- `x = a & b` is a conjunction that cannot leak: `a` relayed, held off by the silence of `b` (the compiler makes
  `x_off = !b` and writes `x = a & !x_off`). Values `w=` and `veto=` (20 and 250 where its role gives none: shut
  for a left operand up to 400 Hz; its kind is `and`, so a `default any` does not reach it, and it also takes `tonic=` and `silence=` for its own NOT (the set `DETECT`'s where it gives none: at 12 and 8 that NOT fires near 50 Hz and a state at 200 Hz gets through at times; `default and : w=WANT, veto=90, tonic=40, silence=120` is what lib/puzzles/puzzle_synaptic uses); `python -m proto.lif.lang FOLDER --check` shows the regime of each). It costs one
  population more than a gate and opens a little later (the time `x_off` takes to fall silent). It needs a `tonic`
  input.
- `x = a while b` stays the gate by disinhibition, for a brief source. With a state or a register item as its
  source it is refused unless its role gives a hold of 200 or more (`w_hold`), since such a gate leaks.

**`gate conjunctions`.** The circuits written before 2026-12-08 (L62 to L79, the libraries they use, the playground,
the benches, the copies in `.pins/`) hold a line `gate conjunctions` under their description: in such a file `a & b`
and `a while b` are one operator, the gate by disinhibition (`a`, the left operand, relayed while `b` fires), as the
language had it then, and they give the fingerprints they gave. The line is the file's own: it says nothing of what the
file `use`s, nor of who uses it, so a new experiment with no such line can build on a library that has one. A new file
does not declare it; do not remove it from a file that has it (every `&` of the file would become another motif, with
other values and one population more: another network, to check as a new one). `safe conjunctions`, the line that
asked for the conjunction by a veto before it was the default, is still read and changes nothing.

**One name, one file.** A circuit and all the libraries under it share one set of names. So a name (population, bus,
input, state, register, module) that one file defines and another file of the circuit defines too, at any level (`x`,
`token.x` and `slot.x` are three levels of one name), is an error that gives both places: without it, a
circuit's `committed` would take the values of a library's in `circuit.params`, and `any(slot.gone)` in a library would also
read a circuit's `token.gone`. A definition under an `if` that is off does not count, nor a line taken out by `without`.
What to do about it, in this order:

- rename the circuit's own;
- to replace the library's population: `use "lib/x" @ <pin> without ready`, then define `ready`;
- to keep both under one name, at two levels: a line `homonyms landing, gone`, in the file that brings the two together (the
  error names it). A bare name then is the one the line's own file defines, else the one of the files it uses (the
  library goes on reading its own), and `token.landing` says which anywhere; `landing += x` takes the values of the
  role it was made under. Two homonyms at one level (they would share their role) or of one population
  (`token.gone` and `slot.gone` are both `gone_0`) are refused all the same.

Giving values to a library's role in `circuit.params`, or another value to one of its constants, is tuning, and is not
concerned.

`module.name` (`token.x`, `token[j].x`, `token[<k].x`) reads what that module defines and nothing else; a name the
module does not define is an error, with the nearest names it has.

**`shared names`.** The circuits that had such a clash before 2026-12-24 (from L68 on, some libraries, the gate experiments,
five copies in `.pins/`) hold a line `shared names` under their description: their clashes are accepted, and the names in clash
are read as they were then (`module.name` takes every population of that name, whichever file made it), so that they
give the fingerprints they gave. The line covers the clashes of the file with what it `use`s, not those of who uses it: a new
experiment on such a library is checked. A new file does not declare it.

`x[i, j]` is the population `x_i_j`. `def f(...):` defines a function of statements; `for` and `if` are Python's.
A library may hold only functions (`lib/emergent/needed_senses`): the circuit that uses it calls them where the part belongs, and their statements read its
own populations by name; such a library's pin is a hash of its statements, since it makes nothing alone. The names of a function's arguments are its own:
elsewhere in the circuit they are populations' as any other.
Order is free: a name may be used before the line that defines it.

## `circuit.params`

```
use "lib/inputs" @ <print>        # a library's values (experiments/lib/inputs); only libraries;
                                    # @ pins the print of the values it gives (also in .consts)
STORE = HOLD | {w_set: 20, floor: 2}   # a set: GATE | {...} changes some of its values
READ = GATE | {w_hold: 150 ?L62_READ_HOLD}   # ?NAME: overridden by that environment variable

default gate     : GATE             # the values of every gate, under those of its role
default state    : HOLD             # kinds: gate, and, any, not, state, register, wta, drive (+=), floor, until, atleast, input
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
written in their role, not in a set. The keys each kind takes, their units and defaults: the next section. A `use` of
values pinned with `@` checks what it gives: the print is a hash of the names, roles and defaults the file adds, as
written (no environment variable, no condition), so writing them otherwise keeps it. A new `use`: write `@ x`, read
the print in the error.

**`WIRING = "even"`.** A projection between two populations is drawn link by link (each with probability 0.5 by
default), so the number of synapses a neuron gets from a population of 20 varies: 10 on average, 3 or fewer for one
neuron in 770, none for one in a million. A network of 300,000 neurons holds a few neurons with none, and one
neuron that a veto or a gate's hold does not reach fires alone and can set a latch (L83, seed 17: a walk ended before
its first step). With the line `WIRING = "even"` in its `circuit.params`, every projection of the circuit gives each
neuron of its target the same number of synapses (the probability times the source's size, rounded, one at least),
from sources still drawn by the seed (`motifs.draw`). It is another circuit, with another fingerprint: the circuits
written without the line are as they were. From L83 on. `WIRING_BY_LOT = "shown|current|link_.*"` beside it leaves the
projections onto the populations whose whole name it matches drawn link by link: a pool whose cells recruit themselves by what
their lot gave them (`lib/emergent/recruited_tokens`) names nothing right with even wiring (S09: 0.17 against 0.92).

Old experiments keep running when what they use changes (`proto.lif.lang.experiments.pins`). Each time a pinned `use` (of a
`.net` at its shape, or of values at their print) resolves, the folder's `circuit.*` files are copied to
`experiments/.pins/<kind>_<print>/`, unless a copy is there. Once the folder changes, a `use` still pinned at the old
print takes that copy, with a warning that names it, and gives the circuit as it was; with no copy kept, the compiler
stops with the new print, as before. A copy keeps the folder it came from (`.origin`), and its own `use`s resolve from
there. The copies are small text files, committed with the experiments, so a fresh clone runs the old experiments too.
So a fix goes into the library a later experiment uses, and nothing is copied by hand.

## Keys by kind of statement

What each statement takes from its role (or from a set, or from `default KIND`). A weight is in mV, added at each
spike of its source to the target's synaptic variable (fast, slow or inhibitory); a drive is a constant in mV; a size
is in neurons; `p` is the probability of each pair's synapse. *required*: no default, the params must give it. The
defaults are the code's (`tests/test_lang_text.py` checks these tables against the functions named); the tokens
family's sets (at the top of `lib/map/bound_links`'s `circuit.params`) replace most of them: `GATE`, `WRITE`, `STRONG`, `HELD` for gates, `LATCH`, `HOLD` for states,
`REGISTER`, `ITEM` for registers, `SEL` for `wta`, `DETECT` for ORs and NOTs.

**Gate** (`x = a & b`, `a while b`; kind `gate`). Its values also go, as a set, under the keys `write=`, `until=` and
`gate=` of other roles (a write, an until or a `+=` that makes a gate).

<!-- keys: proto.lif.net:Net.gate proto.lif.motifs:gated -->
| Key | Unit | Default | Effect |
|---|---|---|---|
| `w_relay` | mV | 10 | source (left operand) onto the output |
| `w_hold` | mV | 4 | the gate's hold onto the output: what keeps it shut; must beat the source's drive |
| `w_release` | mV | 8 | opener onto the hold: how far the opener silences it |
| `hold_drive` | mV | 30 | the hold's tonic drive |
| `size` | neurons | 20 | the output |
| `hold_size` | neurons | 20 | the hold |
| `p` | | 0.5 | |
| `depress` | (use, recovery ms) | none | the source through depressing synapses: about the same drive whatever its rate |
| `veto` | mV | required with a `!y` | each `!y` onto the output |

**OR, or one signal** (`x = any(a)`, `x = a & !b`; kind `any`)

| Key | Unit | Default | Effect |
|---|---|---|---|
| `w` | mV | `DETECT.on` (8) | each input onto `x` |
| `slow` | bool | false | through slow synapses |
| `veto` | mV | required with a `!y` | each `!y` onto `x` |

**NOT, NOR** (`x = !a`, `x = !any(a)`): no values of its role. `tonic` (12 mV, the `tonic` input onto `x`) and
`silence` (8 mV, each operand onto `x`) come from the set `DETECT` where the params define one, else these defaults.

**State** (`state x`, kind `state`): a latch per lane.

<!-- keys: proto.lif.motifs:latch -->
| Key | Unit | Default | Effect |
|---|---|---|---|
| `w_recurrent` | mV | required | its own recurrent excitation (what holds it) |
| `slow` | bool | true | the recurrence through slow synapses (fast ones run away or die out) |
| `size` | neurons | 40 | |
| `w_set` | mV | 10 | its write (or its relay `x_in`) onto it |
| `w_reset` | mV | 15 | the first clear (the first name of `cleared by`, or the module's) |
| `w_ei` | mV | 2 | it onto its own inhibitory population (a quarter of its size) |
| `w_ie` | mV | 2 | that population back onto it, keeping its rate moderate; `w_ei` or `w_ie` 0 removes it |
| `p` | | 0.5 | |
| `floor` | mV | none | the tonic input against it: a floor under its noise |
| `relay` | mV | required with several writes | each write onto its relay `x_in`, which sets it (also used when given for one write) |
| `write` | gate set | required for a gated write | the gate of each write `x <- a & b` |
| `encode` | mV | required with `x <- encode(...)` | each source onto the units of its code |
| `clear` | mV | required with a second clear | each further name of `cleared by` onto it |
| `until` | gate set | required when the condition is an expression | the gate made for `until a & b` |
| `until_w` | mV | required with `until` | the condition onto it |

**Register** (`register x : N`, kind `register`): one item of N, held by its own slow excitation, the items competing
through one inhibitory population; written through relays `x_in[k]`.

<!-- keys: proto.lif.motifs:written_register -->
| Key | Unit | Default | Effect |
|---|---|---|---|
| `w_write` | mV | 20 | relay `x_in[k]` onto item k |
| `w_self` | mV | 0.7 | each item's slow self-excitation |
| `w_ei` | mV | 4 | the items onto the inhibitory population |
| `w_ie` | mV | 8 | that population onto the items: the competition |
| `size` | neurons | 40 | each item |
| `p` | | 0.5 | |
| `held` | mV | none | a further slow self-excitation per item, holding it longer (L64) |
| `clear` | mV | required with `cleared by` | each clear onto each item |
| `relay` | mV | required with a write | each write's signal onto the relay of its item |
| `write` | gate set | required for a gated write | the gate of each write `x <- a & b` |
| `decode` | mV | required with `x <- decode(...)` | each unit of an item's code onto its relay |
| `veto` | mV | required with `x <- decode(...)` | each unit outside the code onto that relay |

**wta** (`x = wta(a)`, kind `wta`): an output per input, each excited by its input and itself, all inhibiting each
other through one population.

<!-- keys: proto.lif.net:Net.selector proto.lif.motifs:selector -->
| Key | Unit | Default | Effect |
|---|---|---|---|
| `w_in` | mV | required | each input onto its output |
| `w_self` | mV | required | each output's slow self-excitation |
| `w_ei` | mV | 4 | the outputs onto the inhibitory population |
| `w_ie` | mV | 8 | that population onto the outputs; 0 removes the competition |
| `size` | neurons | 40 | each output |
| `p` | | 0.5 | |

Its cut points: `x.competition` (each output's inhibition by the population), `x.self` (the self-excitation).

**ring** (`ring x : N started by a stopped by b`, kind `ring`): N phases `x[0]` to `x[N-1]` that follow one another
in a ring, one at a time, with nothing from outside (L33's clock, `motifs.phase_ring`). Each phase holds by its own
slow excitation through depressing synapses and collapses as they run down; its inhibition silences the other
phases and holds the next one off, which its slow excitation then carries on. `a` sets the first phase; `b` silences
them all. With no other signal the last phase carries the first on. A phase read by a gate or an OR is read through
slow synapses (`slow(any(x[2], x[3]))`): its rate falls as its synapses run down. Starting the ring again while a
phase runs needs that phase silenced too (`x[k] until a`), and `a` held until the first phase fires (L99's `turning`).

<!-- keys: proto.lif.motifs:phase_ring -->
| Key | Unit | Default | Effect |
|---|---|---|---|
| `hold` | mV | required | by how much a phase holds the next off: how long it lasts (4: about 100 ms, 16: about 200); one value, or one per phase |
| `w_recurrent` | mV | 1.2 | a phase's slow self-excitation, through the depressing synapses |
| `use` | | 0.15 | the share of a synapse's resources a spike uses |
| `recovery` | ms | 500.0 | the time they take to come back |
| `w_forward` | mV | 0.8 | a phase onto the next, slowly: what carries it on |
| `w_others` | mV | 16.0 | a phase's inhibition onto every phase but the next |
| `w_ei` | mV | 4.0 | a phase onto its inhibitory population (a quarter of its size) |
| `w_ie` | mV | 8.0 | that population back onto it |
| `w_start` | mV | 10.0 | `a` onto the first phase |
| `w_stop` | mV | 40.0 | `b` onto every phase |
| `size` | neurons | 40 | each phase |
| `p` | | 0.5 | |

Its cut points: `x.forward` (what carries the next phase on: removed, the ring stops after a phase), `x.hold` (what
holds it off: removed, the phases rush on).

**The others**

| Statement (kind) | Roles looked up | Keys |
|---|---|---|
| `x += y` (`drive`) | `x.y`, then `x` | `w` (mV, required), `slow` (false), `p` (0.5; 1 drives the cells evenly, S03), `facilitate` (`(use, decay, recovery)`: the share of `w` a first spike gives, then ms, ms; none unless given), `depress` (`(use, recovery)`: a share, then ms; levels off as `y`'s rate rises), `gate` (a gate set, required when `y` is `a & b`); `x += decode(...)` takes `w` and `veto` |
| `x <~ y when g cleared by c` (`bind`) | `x.y`, then `x` | `w` (mV, required: a synapse once written), `p` (0.5), `window` (20 ms), `slow` (false), `after` (ms, 0: with a value, written at the first spike of `y` after that long a silence if `x` fired within `window` before it: `y` is bound to what was firing when it started, not to what it lights next, S05), `veto` (false: with `true` the synapse inhibits by `w` until it is written and is silent after, so an `x` written with some `y` is held back by all the others, S08; its projection is `{y}_holds_{x}_until_written`; Brian2 and the GPU only), `inhibit` (false: with `true` the synapse is silent until it is written and inhibits by `w` after, until cleared: `y` holds back the cells of `x` that fired with it under `g`, a mark on whatever was there, S10; its projection is `{y}_holds_{x}_once_written`; Brian2 and the GPU only) |
| `x <~ y scaled by m : by=...` | | while `m` fires (within 50 ms), what the synapses a line `x <~ y when g` wrote transmit is multiplied by `by`, as a neuromodulator does (a library's synapses too; their writing is as it was). A circuit without the line is as it was (S05) |
| `x until c` (`until`) | `x.until`, then `x` | `w` (or `clear`): `c` onto `x` in mV; when `c` is an expression, its gate's values beside it |
| `x until y balanced` (`until`) | `x.y`, then `x` | inhibition of `x` by the population `y` whose weight is learned while `on learning`, toward a rate of `x` (Vogels et al. 2011, `motifs.balance`): `w` (mV at the start, may be 0), `rate` (Hz), `eta` (mV a pairing) and `w_max` (mV) required, `tau` (20 ms), `p` (0.5) (S01) |
| `x += y rewarded by r` (`until`) | `x.y`, then `x` | excitation of each `x` by each `y` whose weight is learned while `on learning`, from a late reward `r` (`motifs.reward`; three factors, Frémaux and Gerstner 2016): a spike of `x` marks the synapse by `y`'s recent spikes, a mark costs, a spike of `r` pays the marks still there. `w` (mV at the start), `eta` (mV a mark and a spike of `r`), `cost` (mV a mark), `w_max` (mV), `trace` (ms, how long a mark lasts) required, `tau` (20 ms, how long a spike of `y` counts), `p` (0.5), `burst` (0: each spike of `x` marks; else only one that comes when `x` has fired more than that many times of late, itself counted, each for 50 ms: a cell silenced after a spike or two leaves no mark, S07), `ripen` (0 ms: a mark counts at once; else its trace rises with this constant before it fades, so what fires with `r` is hardly paid and what came some hundreds of ms before is) |
| `x += y punished by q : dip=...` | | what takes at once from the synapses a line `x += y rewarded by r` made before (a library's): each spike of `q` takes off `dip` (mV, given in the line) times the marks still there, the freshest most. A circuit without the line is as it was (S04.4) |
| `x += y unmarked by e` | | what ends the marks of the synapses a line `x += y rewarded by r` made before: each spike of `e` puts them to zero, so that a later spike of `r` no longer pays what was done before it. `e` has to be brief: while it fires, new marks go too. A circuit without the line is as it was (S16) |
| `x floor` (`floor`) | `x` | `w` (or `floor`): the tonic input against `x`, mV |
| `x = atleast(n, ...)` (`atleast`) | `x` | `floor` (mV, required); each input, and each `\| y`, takes the values of its `+=` edge (`match.agent : w=3`) |
| `input x` (`input`) | `x` | `drive` (mV, 25 unless given, about 47 Hz) or `rate` (Hz, 4 to 231, through the table of `experiments/lib/inputs`); `size` (neurons, 20 unless given; also for a `bus`) |
| `x += weights(xs, M)` (`drive`) | `x.xs` | `w` (required): a factor on `M`, the matrix of the `.consts` (`matrix("file.npz", "key")`, a file of the folder), units of `xs` by units of `x` in mV per spike, signed (positive onto the fast excitation, negative onto the inhibition); the units of a list of populations are its populations, those of one population its neurons. A synapse where `M` is not 0, whatever the seed (L82's eye) |
| `bus x` | | none: a population of 20 that only sums what reaches it |

**Links held in synapses** (`x <~ y when g cleared by c`, `motifs.bind`). The synapses from `y` onto `x` start at
0 and transmit nothing. At a spike of `y`, a synapse is written whole (to `w`) if its `y` neuron's previous spike, its
`x` neuron's last two spikes and the last spike of `g` all fall within `window` (20 ms): both ends firing at 50 Hz
or more under the write signal, so an input at its default drive (47 Hz) writes nothing, a stray spike of `x` writes
nothing either, and a signal still counts for 20 ms after it ends.
A spike of `c` (one or several, `cleared by a, b`; optional) puts back to 0 the synapses written before it. Each
synapse hears one neuron of `g` and one of `c`, chosen by its two ends. Nothing decays: a written synapse stays
until cleared. A line with no `when`, `x <~ y cleared by d`, adds a clear to the synapses a `<~ ... when` made
before it (a library's: `lib/kinds/surprise_write` wipes a rule's link when its prediction fails); the synapses then hear an
OR of the clears. The cut point is `x.bind`. Used as a store (`lib/questions/held_question_synaptic`,
`experiments/bench/map_link_synapses`): `x` a layer every token shares, where the pattern to store appears, `y` a
token's port, `g` the token's write signal; read, the port alone lights on `x` the units it was written with. Two
things the bench shows: a token needs a port per pattern written at one time (with one, the token storing its link
on lights its links back on the layer another token writes from, which takes them), and a token must not be read
while another writes on the same layer (`reading until writing_now`). The layers go straight onto the bus the rest
reads (`stored += trace`, held off outside a read): each relay between the ask and the bus costs 10 to 15 ms, and a
read that came 60 to 70 ms after the ask was too late for the walk (L80; 40 ms is not). A written weight is read by
`Bench.weights` and, on the GPU, `bound_weights()`.

## Before, beside and after a run: lint, benches, sensitivity

**`lint`** (`proto.lif.lang.compiler.lint`) reads the circuit's graph, its values and the inputs its protocol turns on
(the schedules of 20 seeds; a protocol that waits on the network with every wait run to its end, then a thousand
times with its waits answered by chance), and lists, with no simulation: an error that stops the protocol on one of
those branches (a variable called `here` hides the input `here` from a library's function: L94, found this way
rather than on its first run); the populations nothing excites; the inputs never turned on; the gates never opened (their source can
fire, their opener cannot: nothing the protocol turns on reaches it by excitation); how many other populations no
excitation reaches (`--all` lists them, by line); weights over 300 mV, zero or below; the compiler's warnings. The
reachability is an upper bound: a population reached may still stay silent (that needs `rates`), one not reached
never fires. Run it on a new circuit before its first run, and on each condition (`--condition`) to see what a lesion
leaves dead. Found on its first use: unit 11 of L62's identities is in no code, so 16 link gates of L62 never open;
in L65 and L66, three identity units of the back links' `prev_id` too.

**A bench** (`only`, `proto.lif.lang.compiler.bench`) runs one module of a library alone, on synthetic inputs. A
folder under `experiments/bench/` `use`s the library as an experiment does, then names the parts to keep:

    title "Bench: the walk's selection of channels, alone"
    use "lib/map/tour_walk" @ 7af16dbeae8e
    only "the candidates", "the selection", "done"   # parts, by their name or a start only one has, or "sel_*"
    lesion "no competition": sel.competition

Each population outside them that projects into them becomes an input of the same name (`tonic` is kept too), with
its projections into what is kept; the rest goes. Its `circuit.protocol` drives those inputs as the rest of the
circuit would (`on fresh at 200 Hz`: a latch's rate; `pulse`), and reads, expects and measures as any protocol: a
module's contract tried clause by clause in seconds, without the experiment around it.
`python -m proto.lif.lang FOLDER` lists the inputs a bench made. `experiments/bench/README.md` lists the benches.

**`sensitivity`** (`proto.lif.lang.runner.sensitivity`) finds every `?NAME` the values files read (a set's by each of
its numbers, `L53_LATCH.w_set`), moves each by `--step` (0.2) down and up, and runs each setting with the values as
written on the search seeds, judged as `tune` judges (paired, seed by seed, over 2 standard errors). The knobs come
ranked by what the objective feels, each with its shape: `flat`, `slope` (a gain one way: the value as written is not
the best of the three), `peak` (a loss both ways: a local optimum along it), `edge`. A knob the circuit does not read
(the same fingerprint) costs no run. `--knob REGEX` picks some. **`pairs`** then runs the first `--top` knobs that
matter (3) two at a time on the grid {-step, 0, +step}², the axes already run, and gives each corner's difference
with the base and its interaction (the corner less the sum of its two axes, seed by seed): a pair that gains only
together, which one knob at a time cannot find. A gain over 2 standard errors comes with the `tune` line that
confirms it on the validation seeds. Both keep every job where `tune` does, so none runs twice
(`docs/design/tuning.md`).

## Pitfalls

- **A gate's source is its left operand** (`while`; `&` too in a file of `gate conjunctions`). `cue while seen` relays the cue while `seen` holds; `seen while cue`
  relays the latch (about 200 Hz, for as long as it holds) and leaks through the gate. Put the brief signal on the
  left; such a `while` is an error (in a file of `gate conjunctions`, a warning). `&` is a veto that does not leak:
  do not write `x_off = tonic & !b` then `x = a & !x_off` by hand, `x = a & b` is that.
- **Every projection needs values.** A missing role is an error naming it (`give token.x : ... in circuit.params`),
  unless a `default` of its kind covers it. A `+=` needs a `w` (on its edge, its target, or `default drive`).
- **The notation hides rates.** A pattern of three units at 340 Hz onto an `any` makes 400 Hz, which a gate's hold of 30
  does not hold back. `proto.lif.lang.viewer.rates FOLDER --read n` runs one seed and prints each line with the rates of what
  it made over that read's window, then the gates that fire while their opener is shut, with their source's rate
  and hold (`--trace a,b,c` for rates in bins of 50 ms). Run it on a tuning seed before tuning by hand.
- **`atleast(n, ...)` and `!x` are logic only by their tuning**: the floor (or the tonic drive) does the work, n
  is only checked against the number of inputs. Check a new operator's values with `--check`, and the circuit on a
  page (`proto.lif.lang.viewer.view`).
- **A name of the library's defined again is an error** ("One name, one file"): rename yours, or say what is meant.
- **A name never defined is an error** with the nearest names the file defines (a typo: `leave` for `left`).
- **Changing the language**: circuits already written (L62, L63, playground) keep their fingerprint, or keep their
  shape and you say which changed (`circuit.fingerprint`, `circuit.shape`; the tests in `tests/test_lang_*.py`).
- **New mechanisms get a lesioned control**: a `lesion "..."` line and a condition in the protocol.
- **A report runs the controls that make a claim**: the comparison the result is stated against, and the lesion of
  what the experiment adds. A control that adds little (a lesion an earlier experiment already showed, a second lesion
  that fails as the first does) goes on the protocol's `extra` line: left out of a run, kept runnable (`--all`,
  `--only "its name"`).
- **A report says what it is run for**: a `contrast MEASURE: "condition", "control"` line per claim. The run then takes
  the seeds a few at a time (12, then 4 by 4, every condition on the same ones) and stops once each contrast is
  established, seed by seed (`docs/tools.md`, running an experiment); its table says how many seeds it ran.
- **Missing a construct** (plasticity, inputs from a world, actions)? Extend `proto.lif.lang` (`parse.py` for the
  statement, `compile.py` for what it makes, a test) instead of writing the circuit in Python.

## `circuit.protocol`

```
experiment L64T                     # its name: its environment is L64T_GPU, L64T_ONLY, L64T_TRACE
conditions "intact", "no veto"      # the lesions of circuit.net, by condition name
extra "no floor"                    # conditions a report leaves out; `run --all` or `--only "no floor"` runs them
contrast recall: "intact", "no veto"   # what the run is for: it stops once this difference is established (`--full`: every seed)
seeds "L64"                         # report seeds (run with --report); L64_SEEDS=tuning for the tuning ones, L64_N=n
measure recall = correct("recall")  # share of reads of that kind giving the expected answer
measure wrong = wrong()

def show(o):
    pulse object[o] for SHOW        # an input on for SHOW ms from now; the clock does not move
    pulse cue for SHOW at 80 Hz     # at a drive of its own (`at 30 mV`, or a rate); `on x at ...` too
    pulse reward for 200 after 1000 # the pulse starts 1000 ms from now, whatever the protocol does meanwhile
    wait SHOW + GAP                 # the clock moves

schedule:                           # one seed, one condition (`seed`, `condition` in scope)
    on tonic
    off recording                   # spikes kept only over the reads
    for trial in TRIALS:
        rng = draw(64, trial)       # seeded by the seed and these numbers
        t = now()                   # the clock, in ms: for a world that moves at its own pace (`wait max(0, t1 - now())`)
        o = rng.integers(OBJECTS)
        show(o)
        read answer over 100 above 20 as "recall" expect o
        read answer at onset of found over WINDOW as "walk" expect o   # the answer when `found` first holds
                                    # (50 Hz over 100 ms) in the last WINDOW ms, none if it never does
```

`read weight of y onto x as "w"` reads the mean weight (mV) of the synapses from `y` onto `x` at the end of the run (S01). `read weight now of y onto x as "w" label n` reads it at that moment, in a protocol with a `wait until` (S07).
The values a protocol takes from `.params` are those of its first condition: a value the protocol itself uses (a drive,
a duration) and a condition changes is worked out in the protocol, from `condition` (S01's `regime`).

`measure time = time("walk")` gives the mean onset (ms) of the reads at an onset answered right. `read rate of clash
over 2000 as "clash" label name` reads a rate (Hz over the last ms; a stem's populations summed) where a read gives
which population fires, and `reads(kind)` gives a measure every read of a kind, in order, as (label, expected, got):
a protocol's own functions then work out what pairs two reads of a trial (the answers right among the questions not
declined, an area under a curve; L113). Name the kinds in `wrong(...)` and `judge` in such a protocol: a rate is not an
answer. A register's
values may say `held=0.3`: each item's own slow self-excitation (L64's current token). A `+=` that makes a gate
(`x += a & b`) needs `gate=...` in its role: the compiler refuses it otherwise, rather than use the motif's defaults.
Inside `in slot:` a role is `slot.x` (`slot.rel_now.pick`), even for an array declared outside the module.

Other lines are Python; the consts and params are in scope. `use "lib/NAME"` on a line of its own brings in what that
library's protocol defines (its constants and functions: a world, a walk), not its header nor its schedule.

**Expectations.** `expect` says what populations should do over the last ms; a run names those that failed, rather
than leave it to a trace. They change nothing of the run (their windows are recorded, as a read's are):

```
    expect run, found, dead silent over 50       # each under 5 Hz over the last 50 ms (`below 2`: under 2 Hz)
    expect current fires over 150                # over 10 Hz (`above 30`); a stem: one of current_0, ... fires
    expect found holds over WINDOW label d       # holds (50 Hz over 100 ms, as `wait until`) somewhere in it
    expect "token_*_w0" silent over 100          # a pattern in quotes: all the populations it matches
```

A stem or a pattern fires or holds if one of its populations does, and is silent if all are; a list (`run, found`)
expects it of each. `measure kept = expected()` is the share met (`expected("holds")`: of the statements holding that
text). `proto.lif.lang.runner.run` lists the failed ones under each condition's row, by line, with their seeds and what was seen
(`dead 36 Hz from 9250 ms`, `found never holds (0 Hz)`); `--strict` exits with 1 if one failed, a regression test
(`--only tokens --strict` with `L65_N=2`). `proto.lif.lang.viewer.rates` lists them for its one seed, met or failed, each
with its window for `--window`. Quote a population whose name the protocol also uses as a variable (`"at"` in L65,
where `at` is an argument of `ask_goal`). L65's protocol has a few, as an example.

**Leaks outside a window.** `watch run, found, current` names populations that should fire only in their windows:
those of their `expect ... fires` and `holds`, and those an `allow` opens from now (`allow found, dead for WINDOW +
500`). `python -m proto.lif.lang rates FOLDER` (one seed, every spike kept) then lists each stretch of 50 ms bins where
one fires over 10 Hz outside them, with the read or expectation it falls in or follows:

```
outside their windows (1 stretches of a, b over 10 Hz where no expectation or `allow` has them):
  a  52 Hz from 800 to 1000 ms, after line 12 expect b fires over 200
```

The rates tool's other list, the gates that fire while their opener is shut, needs no declaration.

**Triage: where a failed question broke.** A protocol can say what its questions are and how they fail; a run then
puts each failed question down to its first cause in time, and counts them per condition
(`proto.lif.lang.runner.triage`):

```
judge "before", "past"                       # the read kinds whose failure fails a question (all if not given)

def ask_goal(at, goal_object, kind, d):
    question "d" + str(d)                    # a question starts here: what follows, to the next one, is its own
    ...
    expect current fires over 150 cause "walk: no token to start on"   # an expectation that names a cause
    read answer at onset of found over WINDOW above 20 as kind expect goal_object
    cause "walk: gave up" if onset(dead) over WINDOW                  # Python, evaluated once the run is over
    walk_causes(goal_object, WINDOW)         # a library's causes (`lib/map/tour_walk`'s protocol)
```

A cause's condition reads the run's spikes over its window (`over`, else from the question's start): `rate(x)`,
`rates(x)`, `top(stem, above)`, `onset(x)` (holds), `first(x, above)`, `sequence(stem)` (the populations that held in
turn: the tokens walked), `window()`, `stored_map(KEY, IDS, CODES, MODULES)` (each token's object and the token each
key reads from it, from the rates of `unit_k_u` and `link_k_j`: `.way(start, goal)`, `.reachable`, `.describe(k,
r)`), with the values the schedule's variables had when the line ran. It gives False, True, a time (ms), a detail
(text) or `(time, detail)`. A failed expectation is a cause too, at the time it went wrong (a `silent` one when it
first fired). Causes from before the first question (the tour) count in every question of the seed. `run` prints
the histogram under each condition's row, with the seeds that hold a failed question; `triage` also a line per failed
question (`--ok`: every question), with what its judged reads gave:

```
  tokens          0.83 ± 0.17    0.46 ± 0.21 ...
    triage: 8 of 20 questions failed, first cause of each:
         3  walk: gave up, no move left                     before 2, past 1
         1  walk: left the map's way                        past 1
      seed 1    d6     past     FAIL  walk: left the map's way at 10050 ms: token 4 from 9 (...); the map's way 11 10 9 8 7 6 5, walked 11 10 9 4 3 4 3
                                      then walk: still walking at the end at 14500 ms: walked 11 10 9 4 3 4 3
```

**The rows of a run are kept** (`runner.rows`): each seed's measures, questions with their causes, reads, and the
expectations that failed, with the commit, the files not committed and the circuits' fingerprints. `run` writes them
as its batches finish, in `results/rows/` (ignored by git) or in the file `--save` names, and says where on its last
line; `triage --from FILE` (`--only C`, `--ok`) then lists the failed questions without a run. A run that is stopped
leaves the batches it had done. A report's rows go beside its table (`--save results/lNN_<slug>_gpu.json`).

A failed question with no cause of its own is put down to what went wrong before it in its seed, if anything did, as
`earlier: ...`: the first question with a cause, or that failed, since the last one of the same kind ("solved 3" looks
back to "solved 2"). It says what came before, which need not be the reason.

**Steps to write an episode with.** `use "lib/kinds/kind_rules"` in a protocol, over the circuit of the same name, brings the
steps L85 to L94 wrote out each time: showing a kind or a thing, naming the door, asking until the network names a
place (`next_place`), going there, and what the world answers. The experiment writes its world and its loop:

```
for attempt in range(int(MOST)):
    stand(objects[spot])                                    # the agent finds itself where it is
    target, why = next_place(str(attempt), place_of_token)  # the network's: where to go, or why it names no place
    if target is None:
        break
    spot, stopped, barred = go_to(edges, objects, spot, target, None)
    off recording
    if spot == door_at and "key" in [kind_of[j] for j in holding]:    # the world's: what opens the door
        door_opened(door_object, "gate")
        break
    elif spot == door_at:
        says_shut(door_object, "gate")
    elif spot in thing_at:
        holding = holding + [thing_at.index(spot)]
        thing_taken(holding[-1])
```

The circuit's parts are turned on by constants (`experiments/lib/kinds/kind_rules/circuit.net`), given in the experiment's
`circuit.consts` after its `use`. A step's name is never a population's (a test checks it): `go` would have hidden
`go_0` to `go_3` from every `wait until`.

For an episode on `lib/kinds/kinds`, `ending_causes(asked, said, ended)` in its protocol names the ways a question ends wrong
(an answer where none is known, "not known" with nothing lacking...), with the token the network is on; L92 calls it
once each question is probed.

Under each failed question, `triage` prints the command that runs it again alone, with every spike kept, up to the
end of that question:

```
        again, seed 100 d6: .venv\Scripts\python -m proto.lif.lang timeline FOLDER --condition "tokens" --gpu --seed 100 --window 27000:33000
```

It is the report's run to the bit (a wait hears only what the protocol records, as there: `live.AllRecorded`), one
copy, stopped at the window's end: about half a minute for L66.2 (`view` and `rates` take the same seed and condition).

`seen on N that did not fail` beside a cause says it explains little. Libraries hold the causes of what they build:
`use "lib/map/map"` (or `"lib/map/tour_walk"`) in a protocol brings `walk_causes(goal, span)`: no way to the goal on the
stored map, the walk leaving the map's way, giving up (no move left, a step timed out), still walking at the end,
stopped on a token that is not the goal. Their functions' locals start with `_`: a protocol's names are global, and a
local named like a population (`start`, `goal`) would hide it everywhere (`docs/tech_debt.md`).

**A replay of the agent in its world.** Two statements, which change nothing in the run, say what a replay shows
(`python -m proto.lif.lang replay FOLDER --gpu --seed n --open`, a page alone in its file under `results/traces/`,
`--json` its data beside it):

```
world place p with x=p % 3, y=p // 3, label=names[p]   # an entity of a kind, by its id, with fields, from now on
world edge (a, b) with a=a, b=b                         # a later line with the same kind and id changes its fields
world thing "key" with at=4                             # at: the id of a place; held=True: with the agent
world agent "agent" with at=place
world note "the way is shut"                            # a line of the page's log
display need as flag label "a way was shut"             # a population, on or off
display current as one label "token" names tokens       # current_0, ...: the one firing, named by names[i]
display want as set label "asked" names asked           # those firing; names a dict by index ("0_8") or a list
display pixel as image width 16 label "the image"       # an array of inputs as a grid: the rate each is given
display trace, trace_b as links by writing_on keys KEY ids IDS relations MOVES cleared by clear_prog names called
```

A `links` display decodes the links the tokens write, for the card *Links between tokens*: each time a token's
writer fires (`writing_on_3`), the units lit on the layers named (above 40 Hz and a third of the busiest) are the
pattern written; unpermuted by each relation's key, the identity whose units it holds whole is the token linked to
(one unit short: shown as half written). With several layers, `STORE_OF` says which relations each holds, and
relations sharing a key in one layer read as one (`E or is a`). `keys`, `ids` and `relations` are read from the
circuit's constants, never from the schedule's names; `cleared by` empties the card when that input comes on; `names`
names the tokens by index (what each holds). The card lists every token with its links at the time shown, each
token a button that opens its populations on the blueprint. Its button `graph` draws the same links as a graph: a node a token
(placed from every link the run writes by ELK, the blueprint's engine: of its stress and force layouts, the one
whose links cross least; names and arrows keep their size on the screen as the view zooms; then pulled for a few frames
by the links held whenever they change, loosely held to that place; a node dragged stays where it is put; the
background dragged pans, the wheel zooms, a double click resets both; grey while it holds none at
the time shown), an arrow a link with its relation, dashed when half written; a click on a node opens it too. It reads what is written, not what a store still holds
(a link wiped by anything but `cleared by` stays shown). The protocols of L68 to L120 have the line (by `storing` on
`bound`, by `writes_on` on `links_a`, by `writing_on` on `trace`, as their library writes). In a circuit of several agents
(`agents "a", "b"`), the line goes under `agent who` in a loop over the agents, and the card has a section per
agent (L102, L103, L115).

Every input the protocol turns on is shown with no line needed: the card *The inputs* lists, at each time, each
input on with the rate it is given, grouped by array (`trait: 1, 4, 6  100 Hz`), and each has a strip under the
others. An `image` display draws an array of inputs as a grid of `width` columns from the protocol's events: what the
network is shown, not what it makes of it (L82's eye).

The page knows nothing of an experiment: it draws `place` (x, y, label, lit, note), `edge` (a, b, shut), `thing`
(at or held, label), `agent` (at) and `note`, lists an entity of any other kind and any field it does not know, and
rings a place when a display's value is that place's id (the token the network is on, shown where it is). The world
written there is the protocol's own bookkeeping (where it moved the agent), not a reading of the network; the
displays are the network. A new world or a new part of the circuit needs lines in the protocol, and a change to the
page (`viewer/replay.py`) only for a new kind of drawing; the data has a `version`, and the page skips what it does
not know.

**Waiting on the network.** `wait until found, dead within WINDOW` waits until one of these populations holds (50 Hz
over 100 ms, the reading of `read ... at onset of`), at most WINDOW ms, and sets `waited` to the time waited and `which` to the population that held (the first to, by
its onset; None if none did), so that the protocol can answer what the network did: a world in the loop, a move
`act[r]` held moving the agent and showing it the next place. In a loop of waits on the same populations (the moves
of a walk), after a wait ended on a population the next wait counts a population once it starts to hold after that
onset, and the one that ended it (the move just carried out) only once it has let go (under 25 Hz over 50 ms) and
holds again; `found` just after the move counts. A wait on other populations than the wait before starts where it
starts and looks at nothing earlier (since 2026-12-10: looking back, the latch that ended one question, flickering
before it was cleared, ended the next question's wait before it began, and the schedule's clock went back).
With `from now` at its end (`wait until dead, declined within WINDOW from now`) a wait looks at nothing from before it starts, whatever the wait before was on: for trials that follow one another, where a latch set earlier in the trial (L113's `declined`, set at the offer) ended the wait before it began and set the clock back.
`score x as kind expect y label z` counts what the protocol itself saw (where the world left the agent) as a read
that gave `x` (`correct(kind)` the share equal to `y`, `mean(kind)` the mean of the `x`, a number such as a coverage); `python -m proto.lif.lang rates` runs such protocols too. The
spikes are recorded over the wait, so the read after it reads that span:

```
    wait until found, dead within WINDOW    # the question ends when the walk ends, not after WINDOW
    read answer at onset of found over waited above 20 as kind expect goal
```

A protocol with a `wait until` is run as the simulation goes (`proto.lif.live`): its schedule runs in a thread per
job, events are applied at the start of each 50 ms tick, and a wait ends on the tick after the population held. Its
reads read only what was recorded (its waits, or where it turns `recording` on itself): a read cannot record the
past. On the GPU the copies of a batch share a clock, so a batch lasts as long as its slowest copy (L66).
