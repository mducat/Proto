# Design: control by selection (roadmap item 4)

A plan for the experiment after item 3 (one step repeated, `docs/design/one_step_repeated.md`), to agree on before
it is built. Base circuit: L45, with item 3's step on it. Nothing here is run.

## The problem

Every command of the search is a gate the clock opens at a fixed time and for a fixed time: `T_clear_agent` for
100 ms, `T_copy` for 200 ms, and so on, whatever the state of the roles when it fires. When a clear ends before
its effect, nothing sees it, and the next command runs on what is left. L46's probe of "more objects" traced most
of the linked questions ending on nothing to this:

| What the right programs did (L46, 34 questions) | Questions | A matter of control? |
|---|---:|---|
| the guided try's B left in the agent role (28 to 58 Hz after the clear), so A is never restored | 11 | yes: a clear that ends before the role is empty |
| B not copied as the agent after the first step | 8 | yes: a copy that ends before the role holds B |
| the first step's answer wrong or silent | 9 | silent: yes (asked once, never again); wrong: no |
| B not copied, or the first step wrong | 1 | in part |
| the second step's answer wrong | 3 | no |
| C reached, not detected | 2 | yes: the hit read at one tick only |

So 21 of the 34 are failures of fixed times for certain, and up to 31 if the silent first steps are counted, not
of recall or of the wave. Each fix so far added one
more inhibition at one more time (L43's relation emptied, L44's patient emptied), and item 3 adds what it can't
do on a clock: knowing when the repeated step should stop, and going back at a dead end.

The essay already says how control should work (§3, "Inhibition as control"): by releasing one channel from
inhibition, as the basal ganglia do (Redgrave, Prescott and Gurney 1999). L22's gate by disinhibition is that
release for one gate. What is missing is the loop that chooses which gate, from the state of the network, and
holds it open until its effect is seen.

## The idea in one paragraph

Each command becomes a *channel*. A channel has a candidate population (the striatum's part), driven by detectors
of the state its command needs; the candidates compete in one winner-take-all (`motifs.selector`); the winner
inhibits the tonic hold of its own gate (`motifs.gated`, the pallidum's part), and the gate drives the command's
input as the clock's tick does now. The winner holds by its own excitation until a detector of its command's
effect resets it (closed loop), or until a slow stall detector gives up (a timeout, read as a failure). Then the
next candidate wins. The sequence of one step is not written as times but as conditions, the same at every step;
the clock's ticks for the step go.

The point of entry is narrow: the downstream wiring reads `T.t_clear_agent`, `T.t_copy` and the rest. Today each
is `gate(tick, by=run)`. Here each becomes `gate(tonic, by=channel)`. Nothing that the T gates drive changes, so
L45's circuit and item 3's step stay as they are.

## The parts

### Detectors of state

Each reads a register as a whole, as L32's halt reads silence: one population excited by every item ("on"), one
tonically driven and inhibited by every item ("off"). The "off" detectors must stay silent for L46's lingering B
(28 to 58 Hz) and fire only near silence (a few Hz); that threshold is the first thing to tune.

| Detector | Reads |
|---|---|
| `agent_on`, `agent_off` | the agent role's items (`f_0_k`) |
| `patient_off` | the patient role's items (`f_1_k`) |
| `rel_on`, `rel_off` | the relation register (`rel_r`) |
| `res_on`, `res_off` | the result (`f_ans_k`) |
| `hit_sum` | L39's hit (answer and goal, item by item), read whenever a result is fresh, not at one tick |

### A little state: four latches

The conditions alone can't tell a result just taken from the one left by the step before (both are `res_on` with
the agent held). Four latches (`motifs.latch`) carry what the rules need:

| Latch | Set by | Reset by |
|---|---|---|
| `walk` (put the origin back) | `start`; `back` | `restore` done (`agent_on`) |
| `fresh` (a result just taken) | `ask` done (`res_on`) | `copy` done; `back` |
| `carry` (copy the result in) | `go_on` | `copy` done |
| `dead` (the step failed) | a stall: `choose` or `ask` given up | `restore` done |

### The channels and their conditions

"Done" is the detector that resets the winner; "stall" is the slow detector that gives up on it.

| Channel | Wins when | Drives (today's T gate) | Done when | Stall means |
|---|---|---|---|---|
| `clear` | (`walk` or `carry`) and not (`agent_off` and `patient_off` and `rel_off`) | `T_clear_agent` (agent, patient, relation emptied: L43, L44) | `agent_off`, `patient_off`, `rel_off` | a role that won't empty: `dead` |
| `restore` | `walk`, roles empty | `T_restore` | `agent_on` | the origin lost: stop, none |
| `choose` | `agent_on`, `rel_off`, not `fresh` | `T_rel` (the relation the selection among the agent's units picks, below) | `rel_on` | no relation to take at this agent: `dead` |
| `clear_res` | `agent_on`, `rel_on`, `res_on`, not `fresh` | `T_clear` | `res_off` | - |
| `ask` | `agent_on`, `rel_on`, `res_off`, not `fresh` | `T_ask` then `T_take` (L45's loop opened by the question) | `res_on`, which sets `fresh` | a silent answer: `dead` |
| `stop` | `fresh`, `hit_sum` | sets `found` | - | - |
| `go_on` | `fresh`, no hit, depth left, the result not visited | sets `carry` | at once | - |
| `copy` | `carry`, roles empty | `T_copy` | `agent_on` | B lost: `dead` |
| `back` | `dead`, or `fresh` with no depth left or the result visited | marks what failed (below), sets `walk` | at once | - |

`stop`, `go_on` and `back` compete for the same fresh result: the winner-take-all chooses one, which is what the
clock can't do. `clear` comes before both `restore` and `copy` because both wait for the roles to be empty, and a
clear that has not emptied them simply keeps winning. This is where L46's 11 and 8 questions should go: a lingering
B keeps `agent_off` silent, so `clear` holds until it is gone, and `copy` holds until B is in.

A walk then reads: `walk` → `clear` → `restore` → `choose` → `clear_res` → `ask` → (`stop` | `go_on` → `clear` →
`copy` → `choose` → ... | `back` → `clear` → `restore` → ...).

### Holding and giving up

The winner's self-excitation (`selector`'s `w_self`) holds it; its "done" detector inhibits it (the latch's reset).
A stall detector per channel that can fail (`clear`, `restore`, `choose`, `ask`, `copy`) is driven by the channel
through slow, weak synapses and fires only after the channel has held for a while (to tune: about twice the time
the command takes when it works, 200 to 400 ms). It resets the channel and sets `dead`. No timer is coded, as in
L33's ring: the stall's time is how long its slow input takes to reach threshold.

## When the repeated step stops, and when it goes back

This is the decision item 3 left to item 4.

**It stops with an answer** when a fresh result is the goal (`stop`, sets `found`, which holds `run` off as now).

**It goes back** (`back`) on any of:
- *a dead end*: no relation to take at the agent (`choose` stalls: no pointer and no untried unit), or the answer
  silent (`ask` stalls);
- *the depth used up*: a position register counts the copies of the walk (L21's, moved on by `copy` done, reset by
  `restore`); at its last place (`D`, four by default) `go_on` is shut, so a fresh result that isn't the goal goes
  to `back`;
- *a loop*: a latch per object, `visited_k`, set when it is copied in as agent and reset by `restore`; `go_on` is
  shut when the result is visited. Item 3 counts loops without preventing them; here they become a reason to go
  back. Cheap, and a lesion of its own.

**Going back** restores the origin and walks again, with what failed marked:
- a latch per recruited unit, `tried_j`, reset by `clear_prog` (each question). When `ask` stalls, the unit that was
  amplified while it held is marked (gate: `pu_j` and the stall). When `choose` stalls, or the depth or a loop calls
  `back`, the unit that led here is marked: the last unit whose answer was taken, held in a one-slot register
  (`last`, written at `ask` done);
- `tried_j` inhibits its unit's relay, weakly: a tried unit is a worse candidate, not a forbidden one. When every
  other candidate at an agent is tried, it can win again, which gives a silent answer a second chance (9 of L46's
  34 questions had a first step silent or wrong).

**The relation chosen** at each step (`choose`) is then itself a selection, and it unifies L41's guided try and
L39's programs: the candidates are the agent's units (each fires a little on half its pair when the agent is held,
L42), relayed through `lead` to a winner-take-all over the relations; a unit pointed at by the wave is amplified
(L42's guide gate, as item 3 uses it), a tried unit is inhibited. With the wave, the first walk follows the
pointers; without it (the lesion "no teacher"), noise picks a relation and backs try the others, a depth-first
search with no program wired.

**It stops with none** when the budget is spent: a position register counts the backs (moved on by `back`); at its
last place (`B`, six by default: two relations over three steps give at most eight leaves, and the wave makes most
walks right the first time) it sets `exhausted`, which holds `run` off. A `restore` that stalls (the origin lost)
stops at once.

The schedule still gives each question a fixed window (simulation needs it); the network falls silent once
`found` or `exhausted` is set, and the time to the answer is read from the spikes.

## What stays outside

The storing of facts, the three times of binding (item 5, which is meant to run on this loop), `explore`, the
question's loading, `start`, and with L49's registers their refresh pulses. The rules of the table are wired by
hand, as the programs were; learning them (reward-modulated STDP on the candidates' inputs, Later) is not part of
this step. What changes is the kind of wiring: conditions on the state, the same for every step and every length,
in place of a list of programs and times.

## The experiment (L51)

Two parts, the first cheap.

**L51a, the loop alone** (the style of L19 to L22, on Brian2, a few minutes a seed): three registers stand for the
roles, the detectors and channels above drive their clears and copies, with a lingering item planted (an item held
at 30 to 60 Hz as in L46) and with clears made deliberately too weak. Measures: commands done in the right order,
the lingering item cleared before the copy, transitions' latency, stalls. Lesions: *no competition* (`w_ie` 0: two
channels open at once), *no completion* (each channel held for a fixed time, then released: the clock again).

**L51b, on item 3's step**, through the suite (item 1):

- **Tasks:** "as tuned", "more objects" (where L46's misses are), "mirror", and "three steps" from item 3.
- **Conditions:**
  - *selection*: as above;
  - *clock* (the reference): item 3's repeated step on its clock, as L50 leaves it;
  - *no completion*: the channels, each held for its fixed time and released, done or not: the lesion that says
    the gain is the closed loop and not the new wiring;
  - *no back*: `back` stops with none, as item 3's first version does;
  - *no teacher*: the wave's lesion; the walks are then the backs' search alone.
- **Measures:** the suite's (linked, wrong, unlinked, none); *steps* against the fewest; *backs* per question;
  *stalls* per channel; *time to the answer*; and, on the questions ending on nothing, the probe of L46 (what the
  right walk did), to see whether the kinds traced to fixed times are gone.
- **Done when**, on the report seeds, paired by seed with *clock*:
  - on "more objects", the linked questions ending on nothing fall (L46: 1.45 a seed), and the probe finds no
    lingering agent and no copy left undone among them;
  - paths found are no lower on any task, and wrong and unlinked-answered no higher;
  - *no completion* loses the gain;
  - *no teacher* finds paths by backing alone, in fewer walks than L46's 3.3 to 4.1 tries.

Settings found on `TUNING_SEEDS`, results on `REPORT_SEEDS`; L45's settings unchanged. On the GPU, then the
statistical check against Brian2 (about 8 seeds), since the circuit changes how every phase is timed.

## Open questions

- **The "off" thresholds.** They decide everything: too high and a lingering item passes as empty (L46 again), too
  low and noise keeps `clear` winning and the walk stalls. The planted lingering item of L51a is there to set them.
- **Latency.** A transition costs the time for the winner to fall and the next to rise; spiking models of this
  loop take some 15 to 50 ms (Stewart, Choo and Eliasmith 2010). Nine transitions a step at that cost is faster than
  the clock's 1.3 s, but the commands' own times (a copy takes about 200 ms) stay.
- **The one-slot `last` register and the marks.** Marking the last unit taken is depth-first with one level of
  memory; a wrong first step found only at depth three is marked last, after a walk per wrong branch below it. With
  paths of three steps and the wave mostly right it should be enough; it is the first thing to change if backs run
  out.
- **The wave over several walks.** Item 3 asks whether pointers set once hold over four cycles; with backs, a
  question can take several walks. If they fade, `back` could set the wave again (one more channel).
- **Size.** About nine channels (candidate, gate, hold, stall), eight detectors, four latches, two counters, and a
  latch per unit and per object: a few thousand neurons on L46's 26k.
- **What is not addressed:** wrong answers of the recall (L46's 3 wrong second steps, some wrong first steps). A
  wrong answer that is not the goal walks on and is caught later only by depth, a loop or a dead end.

## References

- Redgrave, P., Prescott, T. J., and Gurney, K. (1999). The basal ganglia: a vertebrate solution to the selection
  problem? *Neuroscience*, 89(4), 1009–1023.
- Gurney, K., Prescott, T. J., and Redgrave, P. (2001). A computational model of action selection in the basal
  ganglia. I. A new functional anatomy. *Biological Cybernetics*, 84(6), 401–410.
- O'Reilly, R. C., and Frank, M. J. (2006). Making working memory work: a computational model of learning in the
  prefrontal cortex and basal ganglia. *Neural Computation*, 18(2), 283–328. (Gating the updates of working memory
  registers by the basal ganglia: the role our channels play for the role registers.)
- Stewart, T. C., Choo, X., and Eliasmith, C. (2010). Dynamic behaviour of a spiking model of action selection in
  the basal ganglia. *Proceedings of the 10th International Conference on Cognitive Modeling*, 235–240.
