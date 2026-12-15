# Design: a language to describe the circuits (`.net`)

To write a circuit in this language, start from the quick reference, [docs/netlang.md](../netlang.md); this file
is the design and its history. A proposal, built in part. It comes from rereading L62's `net_of`: the circuit is right, but hard to read. The
numbers on L62's circuit below were counted from `net_of("bound")`.

**Status (2026-12-02).** Adopted in a thin form, for speed: what serves the experiments and their presentation now
is built, the rest waits until a second need shows it is worth it.

- Built: the **fingerprint** (`proto.lif.circuit.fingerprint`, printed under every experiment's header by
  `Experiment.main`), and the **embedded form** in Python (`proto.lif.lang.compiler.logic`): operators on populations (`a & b`,
  `~x`, `any_of(xs)`), one fixed expansion each, over `Net`, with a generated view of the circuit as equations
  (`Logic.view`). L62 rewritten with it (`experiments/lif/08_tokens/l62_logic.py`) gives the identical circuit, the
  same fingerprint in its three conditions (`tests/test_lang_logic.py`), with no simulation run. And the **regimes**
  of its operators (`Logic.check`): each set of values tested alone on Brian2.
- Built next: the **text form** (`proto.lif.lang`): a circuit is a folder with `circuit.net` (the logic),
  `circuit.consts` (what changes the graph) and `circuit.params` (the values, with `?NAME` overrides from the
  environment). `experiments/lif/08_tokens/l62_bound_links/` is L62 in it, and gives the identical circuit, the same
  fingerprint in its three conditions (`tests/test_lang_text.py`). `python -m proto.lif.lang FOLDER` prints the
  equations, the size and the fingerprint (`--check`: the regimes). The form as built is described in "The text
  form as built" below; it is simpler than the design that follows.
- Kept as they are: L30 to L62's Python, in `Net`. Their results stand; migrating them buys nothing for the
  thesis. New experiments (L63 on) may be written in the text form, their Python keeping the protocol and the
  measures (`Experiment(..., proto.lif.lang.build(folder), ...)`).
- Then, at the user's request: **states, patterns and values by role** (the readable L62: the same network as
  `net_of` with other names, one shape, checked statistically), and before that **modules as functions** (`module tok : MODULES`, `in tok:` blocks, `def`) and
  **no templates in the names** (`w[k, u]`, arrays, `tok[<k].free`); L62's `.net` rewritten so, same fingerprint.
- Then **the protocol as text** (`circuit.protocol`: conditions, seeds, measures and the schedule of a seed, with
  seeded draws; `proto.lif.lang.runner.run FOLDER` runs it): L62's gives the events of its Python schedule seed by seed.
  `relay` is now `bus`.
- Then **lesions by named cut points** (`lesion "no veto": reached.veto`, `slot[1].seen.recurrent`), the parts of
  each construct named; L62's fingerprints kept, the playground given its control (no memory: no recall).
- Then **`use`** of another folder's circuit (`use "../l62" @ shape`, pinned by its shape), as L63 does on L62
  (in `.consts` and `.params`, `@` pins the print of the values it gives);
  the protocol stays whole.
- Then, after a review of the readable L62: **`default KIND : values`** in `.params` (the values of every gate,
  state, register, `+=`... under those of its role), the values used once written in their role (L62's
  `circuit.params`: no `WIRE` set); **`x = atleast(n, xs)`** for a bus, its floor and its inputs in one line;
  **free indices** declared (`index r : RELATIONS`): a statement using `r` in no loop that binds it is made for
  each value, so L62's explicit `for` loops are gone; `x[!=k]` and `x[<k]` on any array; `left` renamed
  `next_written`. The printed equations name each varying number by the loop variable that ran over it (`writing_{k}_{r}`,
  `any(recruited_{!=k})`, `any(unit_{k}_*)`), and `--sources` lists each line of the file with the populations it
  made. L62 and L63 keep their shape in every condition (the pin of L63 on L62 holds); their fingerprints change
  (names and order), the new values files alone change none. A second reading added `x = atleast(n, xs) | y` (y
  fires x alone: L62's `match ... | current[k]`), one name for the tokens' index (`index k : MODULES` outside the
  module, the copy's `k` inside), and the view names a number no loop took by what its array counts
  (`object_{o}`, `identity_{u'}`). Then **a shared `lib/` of values**: `experiments/lib/tokens/circuit.params`
  holds the sets of L53 to L61, and L62's values begin with `use "lib/tokens"` (a `use` path not starting with
  `.` is looked for in the file's folder and those above it); same fingerprints.
- Deferred: circuits (functions of statements) shared in the library (a `lib/`), `extends`, pinning by fingerprint, the parameters'
  selectors, the decompiler, and the optimising passes.

The sections below are the full design, corrected after review (the semantics of the operators, `reset` and `until`,
weights of an OR, free indices, prior work, what the fingerprint covers).

## The text form as built

The design below was written before the parser; what was built keeps its principles (logic apart from values, one
fixed expansion per construct) and differs in its surface. L62's two versions show it:
`experiments/lif/08_tokens/l62_bound_links/` written for reading, `l62_bound_links/faithful/` line for line with `net_of` (one fingerprint).

- **States, written into.** `state unit : UNITS` declares latches, cleared with their module
  (`module token : MODULES, cleared by clear_prog`) or by their own `cleared by`; `unit <- recruited & feature`
  writes into them; `state last until gap & next_written` holds one off. A state is made once the whole file has run: a
  latch per unit, set by its one writer, or through a relay when it has several (`link`, written by each relation)
  or its values say `relay`. `register reached : MODULES cleared by clear_answer` is one item of several,
  written the same way (`reached <- decode(address, IDS)`).
- **Patterns.** A signal and a pattern combine unit by unit (`recruited & feature`: a gate a unit),
  `permute(p, KEY)` and `unpermute` move units, `encode` and `decode` turn choices into patterns and back,
  `match += agent & unit` sums a pattern into one population.
- **Modules as functions.** An `in token:` block runs for each copy, `k` its number; inside, the names the module
  defines are the copy's, the others `token[<k].free`, `token[!=k].recruited`, `token[j].link`, `token.match`.
  `def` gives a function of statements. `x[i, j]` is the population `x_i_j`: no name is spelt as a template.
- **The values by role, in `circuit.params`**: `token.recruited : veto=W53.veto`, `token.unit : STORE,
  write=WRITE`, `token.match.agent : gate=TIGHT, w=3 ?L61_MATCH` (the target of a `+=`, then its source), over the
  values of their kind (`default gate : GATE`, `default state : HOLD`, `default drive : w=WANT`). A role without
  values, and no default for its kind, is an error naming it. A line may still give its values after a colon.
- **Order is free.** The file runs twice, a first time to learn its names, so a name may be used before the line
  that defines it. The readable L62 builds its populations in another order and under other names than `net_of`,
  so it is the same network (one **shape**, `circuit.shape`: the graph blind to names and order) with other random
  draws, checked statistically (40 seeds on the GPU: every measure within about two standard errors of L62's, `docs/experiments/lif/08_tokens/l62_text.md`); only the faithful copy keeps the fingerprint.
- **The parser is a translation**: each line of `.net` becomes one line of Python, run twice; an error points at
  the `.net` line.

What a `.net` holds, in full: `part "title"`, `module m : N, cleared by c`, `in m:`, `def f(...):` and its calls,
`for v in E:`, `if C:`, `index r : N` (a free index), `input` and `bus` (`x : N` an array; a bus only sums what
reaches it), `state`, `register`, `x = expr` (a gate, an OR, a NOT, with vetoes), `x <- expr` (a write),
`x += expr`, `x floor`, `x = atleast(n, xs)`, `x = wta(...)`, `... as name`, `lesion "condition": name`; and the older `x <- s reset r`, `x until c`, `names x "..."`. L62's readable `circuit.net` is about 60 lines,
comments included, against `net_of`'s 130.

## The question

The spiking core is written with `proto.lif.net.Net`: motifs added one by one, wired by `Pop.excites` and
`Pop.inhibits`, in blocks named by `net.part`. That layer settled the names and the wiring, but it stays at the level
of populations, while an experiment is thought of in logic: "free is not taken", "relay A while B", "one module per
token". Can the circuits be described in a small language that reads as that logic, and compiled to the same
`Circuit`, or to a smaller one?

## Why `net_of` is hard to read

1. **Indices.** Nested loops over `k`, `j`, `u`, `r`, names built in f-strings, forward references as strings
   (`f"st_in_{j}_{perm(condition, r)[u]}"`). The structure (a module replicated eight times, a shared bus) is written
   nowhere; it has to be rebuilt from the loops.
2. **Three levels on each line.** The logic (`rec = in_on while free`), the values (`**GATE`, `W53["want"] * 2`,
   `**(HOLD | {...})`) and the fixes found while tuning (the floor, `TIGHT`, `READ`, the comments on leaks).
3. **Logical operators written as constructors.** A `gate` is an asymmetric AND, a `detector(..., tonic=)` a NOT or
   NOR, a `detector` an OR, a `latch` a set-reset flip-flop, a `selector` an argmax.
4. **Operations on patterns have no name.** "Decode the address by the identities, with a veto" takes six lines;
   "store the identity permuted by r" four.

Part of it is intrinsic (the fixes exist because the substrate is analogue and noisy), but they can leave the logic
for the parameters.

## Principles

- **Three levels, none holding the next one's numbers.**
  1. The circuit of an experiment (`circuit.net`): logic only, no values.
  2. The motifs (`lib/`): structure; they declare the names of their parameters and their constraints, not values.
  3. The values (`circuit.params`): in a cascade, apart.
- **One definition per signal.** Everything that drives `x` is on `x`'s line.
- **Several notations, one circuit.** Every notation compiles to one intermediate representation (IR); two
  descriptions are the same experiment if they give the same fingerprint (below).
- **Elaboration only.** `for`, `if`, constants and arrays run at compile time, as in Verilog; nothing runs during the
  simulation. What can't be written in the circuit stays control from outside, in Python (the principle of
  `circuit.py`).
- **Every construct has one fixed, documented expansion**, and a generated view shows it, line by line.
- **The notation names logic; the tuning makes it so.** A gate is an AND only while its hold outweighs its
  source's strongest drive; an OR fires on one input only if the weight drives it; a NOT needs its tonic drive to
  beat its noise; `atleast(3, ...)` is excitation against a bias, and the 3 compiles to nothing: the bias does the
  counting. So each operator is tied to a bench that tests its regime on its own (`Logic.check`, `logic.regime`:
  up to which rate of its source a gate stays shut), and the notation is never presented as a guarantee of the
  logic. A reader
  of the thesis must not take `match = atleast(3, x & unit)` for a proof that three coincidences, and no fewer,
  fire it.

## The notation

ASCII symbols, a few keywords.

| Written | Meaning | Circuit |
|---|---|---|
| `x = expr` | a signal, no memory | populations firing while the expression holds |
| `x <- expr` | written into a state, which keeps it | sets latches |
| `x <- expr reset r` | ... cleared by `r` | the latch's own reset link (`{x}_reset`, the one a lesion names) |
| `x <- expr until c` | ... and held off while `c` | an inhibition apart from the reset; `c` an expression makes its gate (`drop_j`) |
| `x += s` | one more input of an OR or a relay | an excitation with its own weight (`match += cur`, `match += mx`) |
| `floor(x)` | the tonic input against `x` | a floor under a latch's noise, or the bias of a coincidence |
| `a & b` | a, let through while b fires | a gate: **the left operand is the source**, the others open it |
| `a & !v` | a, except while v fires | v inhibits the output directly (a veto) |
| `!x`, alone | true while x is silent | a population with a tonic drive, inhibited by x (`detector(..., tonic=)`) |
| `a \| b`, `any(xs)` | either fires | each excites the target directly; the target is the OR |
| `atleast(n, xs)` | n of xs fire together | excitation from each, against a tonic bias |
| `wta(xs)` | one of them | a selector |
| `encode(s, CODES)` | each unit driven by every source whose code has it | excitation, no gate |
| `decode(p, CODES)` | the one code the pattern is, or none | excitation by the code's units, veto by the others |
| `permute(p, KEY)`, `unpermute(p, KEY)` | unit u sent to unit `KEY[u]`, and back | no neurons: only the targets of the links |
| `slow(x)` | x through slow synapses | `excites(..., slow=True)` |

Declarations and indices:

- `state unit : 8` a state of 8 units (latches); `state taken` one population.
- `register res : 8` one item of 8, held by self-excitation, with competition (`written_register`).
- `x : 12 = ...` an optional size on a signal: inferred by the compiler, written for the reader and checked.
- `module "tok" : MODULES` copies of a block; inside, `k` is the copy's number, `tok[k]` a copy, `tok[<k]` the copies
  before it, `tok[!=k]` the others, `tok.match` the list over copies. `prog` clears every state of a module.
- `[ ]` is always an index. **An index left free on a line makes one copy per value** (`set[r] = ...`). **An index on
  the right that the left lacks is combined by OR, and only inside an explicit `any`**, which names it:
  `a : 8 = any(k: res[k] & tok[k].unit)` is one OR over every module. An index free on the right outside an `any`
  is an error, not a silent sum (a typo would otherwise add a bus). This replaces buses written into from several
  places.
- A pattern and a scalar combine unit by unit: `s & wbus` is one gate per unit of `wbus`, all with `s` as source.
- `part name` titles a block (`net.part`).
- `condition "name": ...` a variant: a constant changed, or a named cut point removed (`cut decode.veto`).

Which arm of a gate is the source is a realisation, not logic (L62's line 127: with the features as the source, every
module took units). The left operand is the default; the parameter file may override it (`tok.unit { source: rec }`).

### Other notations tried

The same IR can take other surfaces; two were kept as candidates, for parts they suit:

- **Transfers of registers** (the RTL style of hardware): `on rec: unit <- feat`. Reads as what the circuit does,
  but hides which arm of a gate is the source; usable once that choice lives in the parameters.
- **Chains** (`|>`): `rel[r] |> only last |> unless rec |> carry wbus |> permute KEY[r] |> store`. Suits read and
  write paths, not latches or competition.
- **A table**, one row per signal (is, of, while, unless, until), and **prose** are better as generated views than as
  input.

## L62 in this notation

### `l62/circuit.net`, written flat

```
# L62: relations and pointers as bound patterns
use std                    # any, atleast, wta, encode, decode, permute, unpermute, slow

input tonic, prog
input obj : OBJECTS, orig : OBJECTS, rel : RELATIONS, ask : RELATIONS
input clear_x, copy, clear_ans

KEY[r] = PERM[r]

part inputs
    in_on  = any(obj)
    in_off = !any(obj)
    feat   = encode(obj, CODES)              # feat[u] driven by every object whose code has u

module "tok" : MODULES                       # k = this copy's number; prog clears every state in it
    state unit : 8, store : 12, taken, last

    part writing
        free   = !taken
        rec    = in_on & free & !in_off & !any(tok[<k].free)
        unit  <- rec & feat
        taken <- any(unit) & in_off

    part links
        leave  = slow(any(tok[!=k].rec)) & !prog       # another module was recruited
        last  <- rec  until in_off & leave             # reset by prog, as every state of the module
        set[r] = rel[r] & last & !rec
        store <- permute(set[r] & wbus, KEY[r])

    part matching
        match  = atleast(3, x & unit)                  # the agent's object (a bias, see the principles)
    match += cur[k]                                # or the current token: its own weight

part links
    wbus : 12 = encode(tok.rec, IDS)         # the identity of the module being recruited

part agent
    state x : 8
    register cur : MODULES, ans : OBJECTS

    x       <- encode(orig, CODES)  reset clear_x  until prog
    cur     <- copy & res  until clear_x | prog
    a : 8    = any(k: res[k] & tok[k].unit)  # the token reached, read back as its pattern
    ans     <- decode(a, CODES)  until clear_ans

part step
    register res : MODULES

    chosen       = wta(tok.match)            # one module read at a time
    asked[r, k]  = ask[r] & chosen[k]
    abus : 12    = any(r, k: unpermute(asked[r, k] & tok[k].store, KEY[r]))
    res         <- decode(abus, IDS)  until clear_ans

condition "bound"
condition "one key":  KEY[r] = PERM[0]
condition "no veto":  cut decode(abus, IDS).veto
```

About 50 lines against 130, with no value in the logic. `& !any(xs)` inside a conjunction is a veto by each of `xs`,
with no `any` population between (what `net_of` does). `match` and `match += cur[k]` are one population `match_k`
carrying the bias and both inputs, as now; each `+=` is its own edge, so the parameters can give it its own weight
(`cur` arrives at twice `want`, each `x & unit` at 3).

### `l62/circuit.consts`

```
OBJECTS = 11, MODULES = 8, RELATIONS = 2
CODES = [(0,1,2), (0,3,4), (0,5,6), (1,3,5), (1,4,6), (2,3,6), (2,4,5),
         (0,1,3), (0,2,4), (0,5,7), (1,2,5)]
IDS   = [(0,1,2), (0,3,4), (0,5,6), (0,7,8), (0,9,10), (1,3,5), (1,4,6), (1,7,9)]
PERM  = [[0,1,2,3,4,5,6,7,8,9,10,11], [11,8,1,5,4,10,2,3,7,9,6,0]]
```

What changes the graph is a constant, even when it is a number (`MODULES`, `CODES`, `PERM`); what changes a quantity
and not the graph is a parameter (weights, drives, biases, and `size`, the neurons per population).

### `l62/circuit.params`

```
use "../l61"                             # L61's values, then what L62 changes
tok.unit, tok.store  : hold { set: 20, recurrent: 1.0, floor: 2 }   # a silent latch grew from its noise
tok.rec, tok.set     : write
asked                : write
tok.store.gates      : { relay: 20 }
tok.match.gates      : tight                         # the agent's units (340 Hz) as a source
tok.match            : atleast { w: 3 ?L61_MATCH, bias: 17 ?L61_BIAS }
tok.match += cur     : { w: 20 }                     # one edge of an OR, addressed by its `+=` line
a.gates              : read { hold: 150 ?L62_READ_HOLD }   # the token reached leaked onto the answer units
abus.gates           : held
wbus                 : { w: 20 }
encode               : { w: 10 }
decode(abus, IDS)    : { excite: 10, veto: 30 }
decode(a, CODES)     : { excite: 12, veto: 30 }
chosen               : wta { in: 10, self: 1, ei: 4, ie: 12 } ?L61_SEL
```

`?NAME` is an override from the environment, as `l28.settings` gives now. The selector syntax is a first idea, to be
designed with more care.

## Parameters: values apart, in a cascade

A motif declares its parameters by name, and the constraints that make it what it is:

```
motif gate(source, by) -> out
  param relay, hold, release, drive, size
  require hold > relay                 # the hold must outweigh the source's strongest drive
  out  = pop[size]
  h    = pop[size] tonic(drive)
  out <- source : relay
  out -| h      : hold
  h   -| by     : release
```

The `require` is what `motifs.gated`'s docstring says and nothing checks today. Values come from `.params` files, from
the general to the particular: the library's defaults, the project's, the experiment's, a condition's, the
environment. A selector names a kind of motif (`gate`), a profile (`@tight`), a role (`: decode`) or a path
(`tok.*.store`). What makes a cascade readable:

- **a view of the resolved values**: for a link, the value kept and the rule it came from (as the "computed" tab of
  a browser's tools);
- **an error when a value is missing**, with the list; a motif has no implicit value;
- **the fixes with their reason**, in the parameter file, where they are looked for when tuning.

Open: either `.params` files become where values live, and `config.py` keeps the neuron's and the simulation's
constants, or the selectors resolve to the dataclasses of `config.py`. Either way the rule of the project ("all
parameters live in the config") is kept by the language, not by convention.

## Reuse

How experiments reuse each other today, and what replaces it:

| Today | Example | Instead |
|---|---|---|
| extending another's net | L55 calls `l54.net_of(...)` and adds `cur` | composition, or `extends` for small variants |
| copying with changes | L62 copies L61's writing of patterns | a motif in `lib/`, used by both |
| importing tuning constants | `HOLD`, `GATE`, `WIRE` from L53, `SEL` from L61 | `use "../l61"` in the `.params`, visible |
| patching the protocol | `schedule` swaps `l55.path_of` for a call | passing the paths: `l55.schedule(job, paths=path_of)` |

### Motifs with ports, and modules that grow

A motif has inputs, public outputs (`export`), named cut points (`cut`), and nothing else visible. A token module
grows from experiment to experiment (L53 the modules, L61 the patterns, L60 the pointers, L62 the bound links), so a
motif may **add to every copy of an existing module** (`in module`):

```
# lib/tokens/circuit.net
motif token_pool(show, gap, feat, count) -> tok
    # recruits the first free module while something is shown; it holds the pattern shown
    module "tok" : count
        state unit : size(feat), taken
        free   = !taken
        rec    = show & free & !gap & !any(tok[<k].free)
        unit  <- rec & feat
        taken <- any(unit) & gap
        export rec, unit

motif bound_links(tok, rel, KEY, IDS, gap, prog) -> wbus
    # each module stores the next one's identity, permuted by the relation into it
    wbus = encode(tok.rec, IDS)
    in module tok
        state store : size(wbus), last
        leave  = slow(any(tok[!=k].rec)) & !prog
        last  <- tok.rec  until gap & leave
        set[r] = rel[r] & last & !tok.rec
        store <- permute(set[r] & wbus, KEY[r])
        export store

motif bound_read(tok, ask, chosen, KEY, IDS) -> res
    # reads the chosen module's store with the relation asked: one module, or none
    register res : count(tok)
    abus = any(unpermute(ask[r] & chosen[k] & tok[k].store, KEY[r]))
    res <- decode(abus, IDS)
    cut veto = decode.veto
```

L60's pointers would be another motif adding something else to the same modules (`pointer_links(tok, rel)`).

### L62 as a composition

```
# experiments/lif/08_tokens/l62_bound_links/circuit.net
use std
use lib.tokens: token_pool, bound_links, bound_read, cleanup
use "../l61": agent_match              # L61's match of the agent's object, as it is

input tonic, prog, obj : OBJECTS, orig : OBJECTS, rel : RELATIONS, ask : RELATIONS
input clear_x, copy, clear_ans

KEY[r] = PERM[r]

part writing
    in_on, in_off = any(obj), !any(obj)
    tok   = token_pool(in_on, in_off, encode(obj, CODES), MODULES)
    wbus  = bound_links(tok, rel, KEY, IDS, in_off, prog)

part step
    match  = agent_match(tok, orig, cur)             # x, and atleast(3, x & unit) | cur[k]
    chosen = wta(match)
    res    = bound_read(tok, ask, chosen, KEY, IDS)  until clear_ans
    cur   <- copy & res  until clear_x | prog
    ans    = cleanup(res, tok, CODES)  until clear_ans

condition "bound"
condition "one key":  KEY[r] = PERM[0]
condition "no veto":  cut res.veto
```

The experiment says only what is new and how the pieces fit; the flat form above and this one must give one
fingerprint.

### Small variants: `extends`

```
net "L62" extends "../l61"
    remove part links                  # L61's pointers, one per relation
    add part links
        wbus = bound_links(tok, rel, KEY, IDS, in_off, prog)
    replace part step
        ...
```

The named parts are the hooks. Inheritance makes one read the parent; the generated flat view, and the fingerprint's
difference against the parent (populations added, removed, changed), keep it readable. `extends` for variants of one
or two parts, composition for what lasts. A piece moves to `lib/` once a second experiment uses it (as `detector` and
`sequence_memory`, made in L53, are imported since).

### Pinning by fingerprint

```
use "../l61" @ 3f9a2c: agent_match
```

If what is imported no longer compiles to the same circuit, the compiler stops and shows the difference: a published
experiment stays reproducible, and moving to the new version is a decision. Motifs of `lib/` can be pinned the same
way.

### The protocol stays in Python, checked

`schedule` and `measure` stay control from outside:

```python
EXPERIMENT = Experiment("L62", compile_net("l62"), schedule, measure, CONDITIONS, KEYS, SEEDS)
```

Since the `.net` declares its inputs, the compiler checks that every event of the schedule names an input, and every
population measured (`ans_{i}`) exists.

### Experiments still in Python (L30 to L61)

Two bridges for a gradual migration:

- **a Python `net_of` as a black box**, its ports declared: `use python "l61_lif_patterns:net_of" as l61 -> tok.unit,
  match`; it works at once, with no structure visible;
- **a decompiler**: a draft `.net` from `Net.graph()` (which already groups motifs made in a loop), cleaned by hand,
  the fingerprint checking that the draft gives the same circuit. It is also the first step: every experiment read in
  the notation before any parser is written.

## Layout

One folder per experiment and per library, holding its three files beside the experiment's Python:

```
lib/
    std/      circuit.net, circuit.params           # gate, latch, wta, encode, decode, permute...
    tokens/   circuit.net, circuit.params           # token_pool, bound_links, bound_read, cleanup
experiments/lif/08_tokens/
    l62/      circuit.net, circuit.params, circuit.consts
    l62_lif_bound_links.py                          # protocol and measures only
```

`use "../l61"` names a folder; its `circuit.net` (or `.params`, `.consts`, by context) is read. The Python file stays
beside the folder, so that the imports between experiments (`on_path`) don't change.

## The fingerprint

A hash of the compiled circuit in canonical form: every population and projection with all its fields (sizes,
connections, weights, synapse models, initial values), **in order**, and the `LIFConfig`. What it must cover: since
L46 a projection's synapses are drawn from its name and the seed (`motifs.draw`), not from its place in the list, so
names matter; on Brian2 the neurons are laid out in population order, which places each neuron's noise, so the
order of populations matters too (on the GPU the noise is keyed by population and neuron, whatever the order).
Recorded in the header of every results file (`circuits: bound c29c66b6cb07, ...`, from 2026-12-02), it says which
circuit gave the numbers; it also proves that two notations, or a rewrite and the Python it replaces, are the same
experiment. Built: `proto.lif.circuit.fingerprint`.

## From the text to the simulators (as tidied on 2026-12-15)

| Layer | File | What it holds |
|---|---|---|
| the text | `lang/compiler/parse.py`, `compile.py`, `names.py`, `values.py` | a `circuit.net` read, its names, roles and values, the cut points of its lesions |
| logic | `lang/compiler/logic.py` | `a & b`, `!x`, `any(...)`, a state, a pattern, each as the motifs and wires it stands for |
| a circuit being written | `net.py` | motifs added in order and the wiring after them, parts, lesions, the agents and their channels |
| motifs | `motifs.py` | fragments of a circuit: an input, a gate, a latch, a selector, a register, a ring (and the older ones, used through `net_legacy.py`) |
| the circuit | `circuit.py` | populations and projections as data; the fingerprint |
| simulators | `sim/brian.py`, `sim/gpu.py`, `sim/lite.py`; `synapses.py` | the same circuit on Brian2, on the GPU, as logic; how its synapses are drawn |

What a layer needs from the one under it is said in the data, not read back from names or from Brian2's code:

- a projection says what its synapses do (`Projection.synapse`, a `Synapse`: its rule, what a spike adds to, its
  values). Brian2's `model`, `on_pre` and `on_post` are written from it; the GPU and `--lite` read it;
- a projection says the part it plays in the motif or the expression that made it (`Projection.role`: a gate's
  `source`, `hold`, `opener`; a latch's `recurrent`, `reset`; a NOT's `tonic`, `inputs`; a `veto`). The cut points
  of a lesion (`slot.seen.recurrent`) are these roles;
- a population says what it is and, when it serves another, whose it is (`Population.kind`, `of`: a gate's hold, a
  latch's inhibition). `Net.kinds` and the rules of `--lite` come from them;
- `atleast(n, ...)` keeps its n (`Logic.atleast`).

These notes are not part of the circuit: they are left out of the fingerprint, which every circuit written before
kept (1077 circuits and conditions compared, with their kinds, lesions and `--lite` rules).

## Compiling: faithful and optimised

**Faithful**: the same populations and projections, with the same names and in the same order, as the current
`net_of`. Required to keep the published numbers: synapses are drawn from projection names and the seed, so renaming a
link changes the results. Name templates give the current names to the populations the notation leaves implicit
(`full_k`, `taken_set_k`, `st_in_j_u`, `x_in_u`, `res_in_k`): `name "st_in_{j}_{u}"`. First test of the whole
language: L62 rewritten gives the identical `Circuit`, with no simulation run.

The cost is real: L62 alone needs some fifteen such templates (`taken_set_k`, `taken_by_k`, `drop_j`, `leave_j`,
`st_in_j_u`, `sw_j_r_u`, `sr_j_r_u`, `ar_r_j`, `x_in_u`, `cur_copy_k`, `mx_k_u`, `read_k_u`, ...), and the order of
populations and of the wiring must follow `net_of`'s. So the faithful mode is a test, not a migration: L62 passed
it with the embedded form, where the names are written out, and the experiments before stay in `Net`. A text form
for new experiments needs no templates: its names are its own, and a new experiment has no published numbers to
keep.

**Optimised**: groups what can be grouped when resolving to populations and projections. Merging into Brian2 or GPU
objects is done already (`motifs.build_merged` and the GPU simulator: one group of neurons, one set of synapses per
kind), so the gain is in neurons and synapses. L62's circuit (`bound`): 1931 populations, 41 160 neurons, 4228
projections.

| Kind | Populations | Neurons |
|---|---:|---:|
| gate | 640 | 12 800 |
| gate's hold | 640 | 12 800 (31 %) |
| latch, and its inhibition | 184 + 184 | 7360 + 1840 |
| population (relays) | 213 | 4260 |
| the rest (registers, inputs, selectors) | 70 | 2100 |

The passes, from the safest:

1. **Dead code**: populations nothing reads and nothing records. The only exact pass.
2. **Common expressions**: `!taken` or `atleast(3, x & unit)` written twice made once.
3. **Shared holds**: gates opened by the same population, with the same values, share one hold. L62's 640 holds have
   285 distinct pairs (release source, weight): 355 holds, about 7100 neurons (17 %), fewer. The writes `w{k}_u` of
   the eight modules are all opened by `feat[u]`, and the `sw_j_r_u` of the sixteen (module, relation) pairs by
   `wbus[u]`.
4. **Fused relays**: a population that only sums (`st_in_j_u`, `taken_set_k`) replaced by wiring onto the latch. 213
   populations, 4260 neurons; it removes a synaptic stage, so changes the delays.
5. **Fused chains of gates**: `a & b & c` as one conjunction with two holds.
6. **Vector populations**: a pattern of 8 units as one population with structured connections. Smaller description,
   not fewer neurons; the GPU simulator would need structured connections.

Every pass but the first changes the network (one population with its own noise instead of two; one hold correlating
the inhibition of several gates). Each pass can be switched on alone, and the optimised circuit is a new network,
checked statistically against the faithful one as the GPU is against Brian2 (about ten seeds, the measures compared
with their standard errors). The passes work on the IR, where a gate is an AND with its opening signal; finding those
structures again in 4228 named projections would be far more fragile.

## What it does not cover yet

- **Plasticity.** Synapses written in one go have an operator since 2026-12-08 (`x <~ y when g cleared by c`,
  `motifs.bind`: a store of links, `docs/netlang.md`). The slowly learned projections (`motifs.plastic`, `association`, the learning waves of L25, L26) have no
  operator. The roadmap's next stage (the agent back in a world with senses, item 8) will likely need them; a
  learned edge (`y += learned(x)`, its rule's values in the parameters) must fit the IR without changing the rest.
- **Clocks and rings**: `phase_ring` has a statement since 2026-12-14 (`ring x : N started by a stopped by b`, L99's
  clock of beats; `docs/netlang.md`). L50's clock, position registers, move choosers: used as motifs (`wta`,
  `register`), not written as logic. They stay calls to `Net`, as any motif without an operator does.
- **The protocol**: schedules and measures stay Python, by design.

## Prior work

The thesis will be asked why this is not Nengo. The nearest are:

- **Nengo, the NEF and the SPA** (Eliasmith and colleagues): a high-level description compiled to spiking neurons;
  the SPA binds by circular convolution, close to the binding by permutation of L62. The difference to defend:
  Nengo solves for decoders in populations representing vectors, with weights computed by least squares, where here
  every population is a discrete signal and the logic is built from a few hand-wired motifs (gates by disinhibition,
  latches, competition), each a biological circuit one can point to.
- **NIR** (the Neuromorphic Intermediate Representation) and **PyNN**: interchange formats between simulators and
  chips, at the level of populations and projections: what `Circuit` is here, not a logic above it.
- **Fugu** (Sandia) and **Lava** (Intel): composition of spiking "bricks" or processes into algorithms, closest in
  spirit to the motifs with ports.

So the contribution, if there is one, is not the compiler but the vocabulary: which logical operations a few
plausible motifs give, in which regime, and that compositional reasoning (bound links, pointers, search) can be
written with them. The design should say so wherever it is presented.

## Order of work

Done (2026-12-02):

1. **The fingerprint**, printed under every experiment's header.
2. **The embedded form in Python** (`proto.lif.lang.compiler.logic`) and its view; L62 rewritten gives the identical `Circuit`.
3. **The regimes of the operators** (`Logic.check`), in place of static `require` constraints: whether a hold
   outweighs a source depends on the source's rate, which no inequality between weights states (the default gate,
   a hold of 4 against a relay of 10, works for slow sources). Each set of values a circuit uses is run alone on
   Brian2 at source rates from 50 to 400 Hz, and the rate up to which it stays shut is listed with the values.

4. **The text form** (`proto.lif.lang`), L62 in it with the same fingerprint.

Next, each only when it pays:

4b. **The rates in the circuit** beside the regimes: each gate's source rate measured in a trace, flagged when it
   passes the rate its values hold shut. Needs a run, so it belongs to an experiment's `TRACE`, not to the build.
5. **New experiments in the text form**, from L63; then functions shared in `lib/` (`use`), as a second
   experiment reuses a piece; then `extends` and pinning.
6. **The optimising passes**, each with its statistical check (shared holds first: 17 % of L62's neurons).
7. **The decompiler**, if old experiments must be read in the notation (a figure of the thesis, say).

## Open questions

- Where values live: `.params` files or `config.py`'s dataclasses behind the selectors. For now the embedded form
  takes them from the experiment's dicts, as `Net` does.
- Opening a block: with a trailing colon or without (`module "tok" : MODULES` has none; this document writes `part`
  without one too, for consistency).
- The syntax of the parameters' selectors (`tok.store.gates`, `decode(abus, IDS)`).
- Whether transfers (`on c: x <- v`) and chains (`|>`) become accepted surfaces beside the equations.
- How `+`/`-` sums are written if a motif other than `atleast` needs one.
