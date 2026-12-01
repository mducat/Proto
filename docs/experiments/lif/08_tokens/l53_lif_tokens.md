# Experiment L53: tokens in a sequence, replicated modules on a bench (`l53_lif_tokens.py`)

The bench of `docs/design/replicated_modules.md`, the first test of roadmap item 7's proposed form. The spiking core
so far holds an object by a population per concept. A sequence held that way is a chain of types, and it loses its
place at the second A of "A B A C", because A then has two successors. Here K = 4 identical modules can each hold any
of OBJECTS = 6 objects. A sequence is held as the modules it was written into and the directed links between them,
so the same object can sit in two modules: two tokens of one type.

## The circuit

**The input.** One object is shown at a time (`obj_i`, 150 ms, then 100 ms of nothing). `in_on` fires while any
input does. `in_off` is tonic and silenced by every input, so it fires between objects.

**Recruitment.** `rec_k` relays `in_on` while module k is free (`free_k`: tonic, silenced by `taken_k`). Every free
module before k holds `rec_k` off, so the first free module wins, as in L34's recruitment. `rec_k` opens its module's
write gates. A module that holds an item when the input ends is taken (`taken_k`, a latch set by `full_k` while
`in_off`).

The design asked for a winner-take-all among the free modules. With four equal candidates, it chose none within
150 ms (the outputs stayed at 10 to 40 Hz). The priority order replaces it. As a result the modules fill in a fixed
order, 0, 1, 2, 3.

**A module.** Each module is a register of the 6 objects, held by firing (L44's). It is written through a gate per
object (`w{k}_{i}`, `obj_i` relayed while `rec_k`, with a relay of 20 mV, since the inputs fire at about 45 Hz).
`full_k` fires while any of its items does.

**The links.** Each module has a `last_k` latch, set by `rec_k`: it marks the module written last. A directed link
`link_j_k` is a latch set by the gate `set_j_k`, which relays `rec_k` while `last_j` is on. So the module written
before is linked to the one written now. There are no self-links.

**Dropping the last.** Every setter `set_j_*` excites `leave_j` through slow synapses, which outlast the input. When
the input ends, `in_off` passes `drop_j` (opened by `leave_j`) and resets `last_j`. The new module keeps its
`last_k`, since no link has left it yet.

**The head.** `head_k` is set by `rec_k` while the sequence has not started. `started` is a latch set when an input
ends with a head set.

**The run.** `go` (100 ms, after a 200 ms pause) sets the head's unit in `cur`, a register over the modules. Until
`go`, `idle` holds `cur` off. The current module's item drives its object's effector (`eff_i`), through a gate per
item opened by `cur_k`.

A dwell sets the current module's timer. The dwell is two slow stages, `cur_k` onto `dwell_k` (0.3) and `dwell_k`
onto the latch `timer_k` (0.16), about 300 ms a unit. The timer then does three things:
- it ends `cur_k` for the rest of the run (a unit is current once);
- it relays through each of its links onto `cur` (`hand_k_j`), so the linked module becomes current;
- that module's own timer, once set, shuts the handovers into it.

With no link out, the run ends.

**Two kinds of latch.** The links, the heads, `started`, `running`, the timers and the types' `seen` use a holding
latch (recurrence 1.0). At 0.6, the setting of L51's latches, they fade in 1 to 2 s, before the run. The `last`
latches keep 0.6.

**Leaks found while tuning, and their fixes:**
- *Links set backwards.* With the `last` latch as the relayed source, its onset burst (300 to 400 Hz) leaked through
  the gate's hold and set links backwards (1→0, 2→1). Relaying the clean recruitment signal instead, with the latch
  as the permission, removed them.
- *Strays at the end of a run.* The timers, held at 60 to 130 Hz, leaked through handover gates with a hold of
  30 mV and lit units never shown. The handovers now have a hold of 60 mV.
- *Depressing handovers, tried and dropped.* Handovers through depressing synapses lost the tokens' handovers
  (plain 0.47 to 0.59 on 8 tuning seeds), so they were left out (`use` 0 in `HAND`).

## Conditions

| Condition | What changes |
|---|---|
| tokens | as above |
| no links | each timer relays onto every module written (`full_j`), not the linked one: the order after the head is left to competition (the lesion of the directed links) |
| one module | K = 1, no recruitment: each object is written into the same module and overwrites the last (no replication) |
| types | the reference, a chain of types: the same latches of last, links and head, between the objects themselves (`link_a_b` set by `obj_b` relayed while `last_a`), and the same run on a register over the objects; an object drives its effector only if it was shown in the trial (`seen_i`), as a module expresses only what it holds |

The reference departs from the design, which called for L02's STDP successor links. Here it uses the same latches as
the tokens, so that only the token/type difference separates the two conditions: one link per ordered pair of
objects, written in one presentation.

## Trials and measures

**A trial:**
- `clear_prog` for 300 ms. At 100 ms, a latch held at 440 Hz came back after it at 30 to 70 Hz.
- The objects shown, 150 ms each with 100 ms between.
- A 200 ms pause, then `go`.
- 2.5 s with nothing from outside.

**The sequences.** Eight a seed, the objects drawn per sequence: two of A B C, two of A B C D, two of A B A, one
A B A C and one A B C B.

**The measures:**
- the effectors' bursts in order (the strongest above 30 Hz per 10 ms bin, runs of 50 ms or more, the same object
  twice in a row merged);
- **plain** and **repeat**: the share of the sequences without and with a repeat played whole and in order;
- **pos plain** and **pos rep**: the share of positions right;
- **long** and **short**: runs with more bursts than the sequence, or fewer;
- repeat minus plain, paired by seed.

Settings were tuned on `TUNING_SEEDS` and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L53_GPU=8`, 74 s for the four conditions on an RTX 4070), with
standard errors over seeds (`results/l53_lif_tokens_gpu.txt`):

| Condition | Plain | Repeat | Pos plain | Pos rep | Long | Short | Repeat − plain |
|---|---:|---:|---:|---:|---:|---:|---:|
| tokens | 0.94 ± 0.02 | 0.91 ± 0.02 | 0.97 ± 0.01 | 0.95 ± 0.01 | 0.00 ± 0.00 | 0.07 ± 0.02 | −0.037 ± 0.028 |
| no links | 0.01 ± 0.01 | 0.01 ± 0.01 | 0.38 ± 0.01 | 0.44 ± 0.01 | 0.00 ± 0.00 | 0.99 ± 0.01 | +0.006 ± 0.011 |
| one module | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.17 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.000 ± 0.000 |
| types | 0.98 ± 0.01 | 0.00 ± 0.00 | 0.99 ± 0.01 | 0.60 ± 0.01 | 0.00 ± 0.00 | 0.51 ± 0.01 | −0.981 ± 0.011 |

**Tokens.** The tokens play sequences with a repeated object about as well as sequences without: 0.91 against 0.94,
paired −0.037 ± 0.028, within two standard errors. The chain of types, with the same latches, plays sequences
without a repeat at 0.98 and none with one. At the second A it either stops, since A has been current once, or
takes A's other successor.

**The design's criterion is met:**
- tokens about as good with a repeat as without;
- the chain of types failing at the repeat;
- both lesions failing:
  - *one module* plays only the last object written (its positions right, 0.17, are the A B A sequences, whose last
    object is also the first);
  - *no links* mostly stops after one or two objects. The handover reaches every written module, and the timers set
    by the competition's losers use them up.

**Where the tokens fail.** On the tuning seeds, every token failure was a run cut short. The head stays current and
hands over to nobody (seed 13 on every sequence), or a module is skipped. That is the dwell, set by the current
unit's rate, which varies across seeds. It was raised in three rounds (ramp 0.1, 0.13, 0.16) and still misses on
some seeds.

The run was tuned in about fifteen rounds of probes (`L53_*` settings) on seed 0 and on 8 and 20 tuning seeds.

**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l53_lif_tokens_brian2_check.txt`,
4 min on Brian2 for 16 runs). The tokens' gain over types on the sequences with a repeat is 0.81 ± 0.06 on Brian2,
against 0.91 ± 0.05 on the GPU on the same seeds: the difference, −0.094 ± 0.081, is within its error. Tokens
play the repeats at 0.81 on Brian2 against 0.91, and types fail at every repeat on both.

## Limits

- **The recruitment's order is fixed.** The modules fill 0, 1, 2, 3, so on this bench the links coincide with the
  modules' order. A wired handover from k to k + 1 would do as well. The links are tested against competition (no
  links), not against a wired order. They become necessary when modules are freed and reused out of order, or when
  the structure is not a chain (the next step: links labelled by relation).
- **A unit is current once**, held by its timer through the run. In the tokens this costs nothing, since each module
  holds one token. In the chain of types it stops the run at the second A instead of looping. Either way, types fail
  at the repeat.
- **The modules are few, and they hold no structure but a chain.** Each has its own item populations, wired to the
  inputs: the shared concept layer of the design's open questions is not built.
- **The times are given from outside.** The presentations' times, `go` and `clear_prog` come from outside. The dwell
  is set by hand and varies with the current unit's rate.
- **Functional markers only** (§9.3, §9.4).

## Then

Links labelled by relation between modules (a gate per relation on each link), so that a set of facts is held as
tokens and L50's step runs on them: follow the link of the asked relation from the current module. With modules
freed and reused, the links' order stops coinciding with the modules' order.
