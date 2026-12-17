# Experiment L123: one agent, a need asks, supposes, tries and keeps what stood (`experiments/lif/17_agent/l123_needs_ask_and_try/`)

**State (2026-12-17): done, reported on the first 12 report seeds (GPU). Not checked on Brian2.**

From L110 to L122 each experiment adds one ability to L80's network and tests it alone, with a protocol that asks
the questions. This is the first step of putting them in one network with nobody asking. Six of them are here:

| From | What it gives here |
|---|---|
| L120 | Needs compete for the workspace; the one in control wipes it, shows it the thing that would meet it and starts the loop |
| L118 | The need's question is not wired: it is a chain of relations kept under that thing's token, and called back |
| L122 | The world's relations are not named: a pattern on `how`, taken by the first free key |
| L116, L119 | Where the question lacks a link, the things of the kind it ends on are listed and supposed in turn, on layers apart |
| L121 | The least doubted first; a level of doubt on each, a step down when it stands, a step up when refuted |
| L117 | A supposition is tested, here by acting: the world tries what the question ends on |
| L111 | What was not foretold is written, what was foretold is not: a supposition that stood becomes a belief, an opening the beliefs foretold writes nothing |

Left for the next steps: the world found by the agent's own acts (the facts are still shown), perception (things
come as their codes, not as images: L82), the doubt read from the workspace's competition (L113, L114), a belief
that fails (L111's wipe), time, and a second agent.

## The world (`circuit.protocol`)

Three things that each meet a need, the store each is kept in, the kinds STORE and KEY, two keys: ten tokens. Shown
once: where each thing is kept; that a store is opened by a key (a fact of the kinds); which things are stores and
which are keys. Never shown: which key opens which store. The second key learned opens the stores of the first two
needs met, the first key the third's.

The two relations of the world (*kept in*, *opened by*) come as patterns on a ring of cells, jittered at every
showing and every word (L122); `is a` alone is told by its input, as the network's own relation rather than the
world's (lib/kinds deduces it from traits; its key is the one the library climbs by).

One question is told once, of one thing ("where is it kept, what opens that"; it ends on the kind KEY), and kept
under each of the three things (`keep`, L118). From then on the protocol is the body and the world: it puts a
need's level on, and when the network's loop ends on a key it tries that key on the store of the need in control.
If the store opens the need is met (its level put to nothing, `met` said); if not the world says `shut`.

## What the network does (`circuit.net`, 224,980 neurons)

1. The need in control wipes the workspace, shows it its thing, and that thing's token calls its chain into the
   slots; the loop starts.
2. The loop follows the two words. Where the store has no link *opened by*, the library climbs to its kind and
   answers from there: the loop ends on KEY, a kind. New here: the token and the relation where the climb started
   are noted (`lacker`, `lacked`).
3. An answer that names a kind and no thing meets no need. The things of that kind are listed (L119's synapses
   from a kind to its things), and after some 300 ms the least doubted is supposed: the link *lacker, lacked,
   that key* is written on the supposed layers, and the question asked again from its echo. It now ends on a key.
4. The world tries the key. `shut`: the supposition is dropped, its key marked and a step of doubt noted, the next
   taken. `met`: a step of trust noted, and, new here, the supposed link is written again on the believed layers
   by the same token (`crediting`); a need that presses meanwhile waits for it.
5. The next time that need presses, its question ends on the key with no climb and no supposition; the world
   opens the store and nothing is written.

Three parts are new: the place of the lack (L119 supposes from the question's subject, under its first word), the
world's answer as the test (L117 compares two tokens), and the belief written. The rest is copied from L119 to
L122 (`docs/tech_debt.md`).

## Controls

- **named**: the protocol names the relations (`relation[r]`, `say[r]`): what the result is stated against.
- **nothing kept**: what stood is not written as a belief: each need supposes again every time.
- **no doubt kept**: no step of doubt is noted (L119: the order learned, at each question).
- On the `extra` line, **no chain**: a token's port of chains never fires; a need has no question.

## Measures

Seven episodes a seed. 1 to 3: each need alone, for the first time; 4 to 6: each again; 7: the three at once at
32, 25 and 20 mV. *served*: the need is met. *made*: the suppositions made before the store opens; the doubt kept
says 2, 1, 2, then 0, 0, 0 (nothing known; the key that stood tried first; tried first again where it does not
fit; believed). *order*: the three served from the most pressing to the least. *learned*: asked afterwards "what
opens this store", told as a question, the answer is the key that opened it (before: KEY, the kind). *s_0, s_1,
s_2*: seconds from a need's onset to its being met, by the suppositions made.

## Results (12 report seeds, 100 to 111, GPU; `results/l123_needs_ask_and_try_gpu.txt`)

Means over the seeds, ± one standard error. *first*, *second*, *third*, *again*: suppositions made in episodes 1,
2, 3 and (a mean) 4 to 6.

| condition | served | made as the doubt says | first | second | third | again | order (episode 7) | learned |
|---|---|---|---|---|---|---|---|---|
| whole | 0.99 ± 0.01 | 0.97 ± 0.03 | 2.00 ± 0.00 | 1.00 ± 0.00 | 2.00 ± 0.00 | 0.06 ± 0.06 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| named | 0.94 ± 0.03 | 0.92 ± 0.04 | 2.00 ± 0.00 | 1.00 ± 0.00 | 2.00 ± 0.00 | 0.11 ± 0.07 | 0.92 ± 0.08 | 0.94 ± 0.06 |
| nothing kept | 0.97 ± 0.02 | 0.49 ± 0.01 | 2.00 ± 0.00 | 1.00 ± 0.00 | 2.00 ± 0.00 | 1.33 ± 0.04 | 0.92 ± 0.08 | 0.00 ± 0.00 |
| no doubt kept | 0.99 ± 0.01 | 0.65 ± 0.01 | 2.00 ± 0.00 | 2.00 ± 0.00 | 1.00 ± 0.00 | 0.06 ± 0.06 | 1.00 ± 0.00 | 0.97 ± 0.03 |
| no chain (`--all`) | 0.00 ± 0.00 | 0.00 ± 0.00 | | | | | 0.00 ± 0.00 | 0.00 ± 0.00 |

In every condition the facts shown are answered when told as questions, before and after (0.97 to 1.00), and
"what opens a store" asked before the episodes gives the kind KEY (1.00).

- **The whole agent, nobody asking**: 71 episodes of 72 end with the need met, with the suppositions the doubt
  kept says on 0.97 ± 0.03 of them (2, 1, 2, then none); three needs at once are served from the most pressing to
  the least on 12 seeds of 12; asked afterwards what opens each store, the network names the key that opened it
  on 36 questions of 36 (before: the kind).
- **Relations not named cost nothing** here: 0.99 ± 0.01 against 0.94 ± 0.03 named (the difference is within two
  standard errors; the losses of both are the walk's, below).
- **The belief is what stops the supposing**: with nothing kept a need served before supposes again 1.33 ± 0.04
  times (the doubt alone orders the keys: 1, 1, 2), and the key that opened a store is never named afterwards.
- **The doubt is what orders the keys**: with none kept the second episode takes two suppositions and the third
  one (the order learned), against one and two.
- **No chain, no act**: a need takes control and nothing follows.

On tuning seeds (0 to 9, `whole`): 58 episodes of 60 served; the controls were run on seeds 0 to 2 with one weight
changed by mistake (see below) and are not given.

## What it predicts

- **The time to meet a need is set by what is believed about it**: 3.43 ± 0.01 s when the key is believed,
  6.97 ± 0.03 s with one supposition, 9.58 ± 0.01 s with two: 3.5 s for the question, then 2.6 to 3.5 s a
  supposition (listing, writing, the question again, the world's answer). A need met for the second time is
  met in half the time of the first at best, a third at worst.
- **A key that fits most stores is tried first everywhere** (the doubt is on the key, L121): the third need pays
  one supposition more than with no doubt kept (2 against 1), the second one less.
- **With the belief cut, behaviour stays right and stays slow**: the needs are still met (0.97), by supposing
  again each time; what is lost is the answer to a question told (0 of 36) and the time.
- **How it fails**: an episode is lost whole, at one step of the walk, and the next episodes of the same seed go
  on as if nothing happened (the need's level is put to nothing by the protocol at the episode's end).

## What was traced

- **A stage that comes back.** `presenting`, let go for 100 ms when the loop was launched, came back by its slow
  excitation, showed the thing and called its chain again into the running loop, which ended at its second step
  (tuning seed 0, one episode of six). Both stages are now held off for as long as the loop runs or has ended.
- **A timer near its threshold.** The dwell between the loop's end on a kind and the first supposition, at the
  weight L120 uses for its dwells (0.15), took 3 s once and never fired the next time; at 0.7 it takes 150 ms.
- **The losses are the walk's** (`lib/tour_walk`, in `docs/tech_debt.md`), two races found on tuning seeds 5 and
  7: a relation given up on the token before is asked late on the next (its mark is cleared only as the token
  comes in), its timer gives it up before the link answers, and the loop ends on the kind STORE, where nothing is
  listed for the need; and the channel that clears the token, let go, lights again between two steps and clears
  the token just copied in: the loop never ends. 2 episodes of 60 on tuning seeds; on the report seeds 1 of 72
  (`whole`), 4 of 72 and one order (`named`), by the first of the two as far as the protocol's `cause` lines tell
  (they tell the stage reached, not the race).
- **A name that the runner also reads.** A weight named `FULL` with a `?L123_FULL` hook was set to 1 by `run
  --full`, which puts `L123_FULL=1` in the environment: the controls on tuning seeds 0 to 2 ran with it (2
  episodes lost on seed 1 in three conditions). Renamed `RAN`; the report was run after.

## Limits

- The facts are shown by the protocol, and the question is told once and kept on command (`keep`). What meets a
  need is wired (`GOAL`).
- The world answers only when the loop ends on a key, and tries it on the store of the need in control, which it
  reads from the network (`urge`): the act is not carried out by the network (no walk, no hand).
- One lack a question: the place noted is the first climb's; a question that lacks two links is not handled.
- A belief that fails is not handled (the world here never changes): L111's wipe is the next part to bring in.
- The doubt is on the key, not on the pair of a key and a store (L121's limit): a key that fits most stores is
  tried first everywhere, which costs one supposition where it does not fit.
- `is a` is told, by an input of its own.
