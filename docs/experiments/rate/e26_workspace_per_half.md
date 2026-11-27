# Experiment 26: a workspace per half (`e26_workspace_per_half.py`)

The test experiment 24 left open (§9.2). With the shared inhibition cut, each half of the mesh ran a stream of its
own, but the one workspace recorded neither: two unrelated concepts active at once bind at about 0.71, below
`ignite_at` (0.85). Only observers of each half, which fed nothing back, saw the two streams. Here each half gets a
workspace and a recorder of its own, as part of the system, to see whether there are then two recorded successions,
each reporting its own half's content, rather than two oscillations that only an observer sees.

## Setup

e24's setup: six unrelated (orthogonal) concepts split into two halves of three, each an area of its own
(`area_inhibition`), no input, arousal 0.8, noise 0.05, 4000 steps, no learning, the second half held silent for 100
to 400 steps at the start (drawn per seed) so that the halves don't start in phase.

In the conditions with a workspace per half, the system's single workspace and recorder are removed. Each half's
`Workspace` reads that half's units only, broadcasts its held content to them, and its `Recorder` feeds its trace
back to them, with the same settings as the single workspace's. Since the concepts are orthogonal and the halves
share no links, a half's workspace can only hold its own half's concepts: its content is its own by construction.

| Condition | Inhibition across | Workspaces | Broadcast | Recorder feedback |
|---|---:|---|---|---|
| one, cut | 0 | one over the mesh (e24), halves read by observers | yes | yes |
| two, cut | 0 | one per half | yes | yes |
| two, lesioned | 0 | one per half | no | no |
| no feedback | 0 | one per half | yes | no |
| two, shared | 1 | one per half | yes | yes |

Measures: *recorded*, the states the system's workspaces record in all (with one workspace, its own states; the
observers' don't count); *per half*, the states each half's workspace (or observer) records, mean of the two halves;
*concepts*, the concepts a half's states reach, of 3; *held*, the share of steps a half's workspace holds a state;
*together*, the share of steps both hold one; *duration*, the mean length of a half's states in steps; *returns*,
the share of a half's states, after the first, whose concept is that of one of the two states before; *locked*, as
in e24, the share of onsets within 25 steps of one in the other half beyond chance (0: independent).

## Results

20 seeds, means with standard errors.

| Condition | Recorded | Per half | Concepts | Held | Together | Duration | Returns | Locked |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| one, cut | 1.50 ± 0.11 | 25.62 ± 0.12 | 3.00 ± 0.00 | 0.83 ± 0.00 | 0.68 ± 0.01 | 126.93 ± 0.20 | 0.00 ± 0.00 | −0.02 ± 0.08 |
| two, cut | 34.50 ± 0.11 | 17.25 ± 0.06 | 3.00 ± 0.00 | 0.88 ± 0.00 | 0.77 ± 0.01 | 198.48 ± 0.07 | 0.00 ± 0.00 | −0.07 ± 0.07 |
| two, lesioned | 52.05 ± 0.18 | 26.02 ± 0.09 | 3.00 ± 0.00 | 0.82 ± 0.00 | 0.68 ± 0.01 | 125.09 ± 0.04 | 0.00 ± 0.00 | −0.02 ± 0.08 |
| no feedback | 35.20 ± 0.12 | 17.60 ± 0.06 | 3.00 ± 0.00 | 0.87 ± 0.00 | 0.77 ± 0.01 | 191.99 ± 0.06 | 0.00 ± 0.00 | −0.01 ± 0.08 |
| two, shared | 17.85 ± 0.08 | 8.93 ± 0.04 | 1.93 ± 0.05 | 0.43 ± 0.00 | 0.00 ± 0.00 | 190.40 ± 0.31 | 0.81 ± 0.03 | −0.11 ± 0.01 |

As in e03 and e24, the standard errors near 0 say that the seeds hardly change these runs.

- **With a workspace per half, the system records two streams.** Where the one workspace records 1.5 states in a
  run (during the silence at the start), the two record 34.5, about 17 each, each through its own three concepts.
  Both hold a state 0.77 of the time, and their onsets stay independent (locked −0.07 ± 0.07).
- **The record is part of each stream, not a reading of it.** Each half's broadcast holds its states longer: 198
  steps against 125 when the same workspaces only record (the lesion) or are observers (e24), so each half goes
  through fewer states. The recorder's feedback adds little (192 steps without it): broadcast does the work, as with
  one workspace. The lesioned workspaces see what e24's observers saw, within noise.
- **Two workspaces don't make two streams on their own.** With the inhibition shared, the two workspaces are never
  on together; between them they record what one workspace records over the whole mesh (17.85 against e24's 17.05),
  each half reaching about 2 of its concepts and returning to them (0.81). The cut makes the two streams; the second
  workspace makes the second one recorded.
- **Returns stay at 0 in each cut half.** With three concepts per half and adaptation, each half cycles through its
  concepts in a fixed order, with or without its recorder's feedback: e11's marker of the feedback (a stream
  returning to a recent concept) can't show in halves this small.

## Limits

- Each half's content is its own by construction: the concepts are orthogonal and no links run between the halves,
  so nothing can cross from one workspace's content to the other's. With learned links across the halves (one
  object seen by both, say) the two streams could pull into step or leak into each other, and that is the more
  telling test.
- Where the workspaces sit is given, one per area of inhibition. What would make a workspace form over a region
  that its inhibition has cut off is not modelled.
- Each workspace reports only to its own record: nothing reads both, as speech would read one hemisphere only in
  the split-brain reports §9.2 cites. Which stream an agent's behaviour follows was not measured.
- Only the stream with no input, at one arousal and noise, as in e24.
