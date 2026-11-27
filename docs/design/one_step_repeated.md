# Design: one step repeated, in place of the programs listed (roadmap item 3)

A plan for the experiment after the choice of item 2 (L49 or L45 as the circuit to build on), to agree on before it
is built. Nothing here is run.

## The problem

From L39 to L49 a path is found by trying programs wired in advance: a program is a pair of relations (first step,
second step), its place on the try pointer `pp` gates `lead_r` at `T_rel1` and `T_rel2`, and the clock has two steps
per try. The programs grow as R^k (4 for two relations over two steps, 8 for three steps, 27 for three relations),
and a path of three steps cannot be asked at all (L46). L45's loop makes a guided step sure (0.95 of the paths
without the teacher), and L41's wave already sets, at every object it reaches, a pointer to the relation that leads
one step closer to the goal. So the length of a path need not be wired: one step, applied again and again, can
follow the pointers until the goal.

## The step

One cycle of the clock, the same at every step, on L45's circuit (or L49's, item 2):

| Tick | What it does | Exists as |
|---|---|---|
| `t_clear_rel` | empty the relation register | L39 |
| `t_rel` | write the relation the pointers at the agent lead to (the guide gates onto `lead_r`) | L41's `t_rel1`, from the guided try only |
| `t_clear` | empty the result | L39 |
| `t_ask`, `t_take` | ask for the patient of (agent, relation), the step's unit amplified (L45), take the answer into the result | L39, L45 |
| `t_hit` | the hit compares the result with the goal register: `found` stops the clock | L38's hit, read at `T_ask2` today |
| `t_clear_agent`, `t_copy` | empty the agent (and the patient, L44), copy the result in as the agent | L39, L43, L44 |

The first step starts from the origin, restored into the agent (`t_restore`, L39). There are no programs and no try
pointer: `pp` and the programs' gates go, and the guided try's two steps become the same tick repeated. A step
counter is not needed for the circuit; the schedule gives a fixed number of cycles (four, for paths up to four
steps), and the clock stops on `found` as the halt of L32 does.

## What stops a walk, and the way back

- **The goal reached:** `found` above 20 Hz, as now.
- **No pointer at the agent** (the wave didn't reach it, or a pair was never learned): no relation is written, the
  ask finds nothing, the result stays empty. A first version stops there and reports *none*, as L32's halt does on a
  dead end. A way back (restore the origin, shut the relation that failed, step again) is item 4's: a selection loop
  that opens one gate at a time is the natural place for it, and wiring it here as one more inhibition at a fixed
  time is what item 4 is meant to end.
- **A loop** (the walk returns to an object): the wave's pointers lead strictly closer, so a walk on right pointers
  can't loop; an extra pointer (L42's "extra", 0.01 to 0.11 per question) could. Counted, not prevented, in a first
  version.

## The experiment (L50)

- **Tasks** (through the suite, item 1): "as tuned" and "mirror" (paths of two steps), and "three steps", which the
  suite runs once the circuit sets `PATH_STEPS = 4`. For three steps, `questions_of` takes the pairs at a distance of
  exactly three (no path of one or two), with the unreachable pairs as now. With two relations over six objects,
  paths of three steps exist on most seeds; with nine objects ("more objects") more of them.
- **Conditions:**
  - *repeated step*: as above;
  - *programs* (the reference): L45 or L49 as it stands, on the tasks it can run;
  - *no teacher* (the lesion of the wave): no pointer is set, no relation is written, every walk ends at its first
    step; it says that the walk is the pointers' and not the clock's;
  - *no loop* (the lesion of L45's amplification on the repeated step): whether each step stays sure when compounded.
- **Measures:** the suite's (linked, wrong, unlinked, none), and *steps*, the cycles taken against the fewest, and
  *loops*, walks that came back to an object. Paired by seed with the programs on the tasks both run.
- **Done when** paths of three steps are found with no setting changed from two (on the report seeds), at a rate
  near the compound of a step's (0.95 per step gives about 0.86 over three), with the lesion of the wave at zero.

## Open questions

- Whether the wave set once at the start (600 ms after the goal is written) still holds its pointers over four
  cycles, or must be set again each cycle; with L49's registers the goal is held in synapses and re-read by pulses,
  which may change it.
- Whether the guide gate, which reads the pointer through the agent's item, fires as reliably for a copied agent (an
  answer carried in) as for the origin restored; L43 found the first step's relation lingering at the copy.
- The time per cycle: L39's try is about 2.6 s for two steps; one step is about 1.3 s, so four cycles take about the
  time of two tries, against six tries now. Writes with L49's registers take 1.4 s, but they happen once per
  question, not per step.
