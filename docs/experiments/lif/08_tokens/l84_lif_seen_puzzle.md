# Experiment L84: from pixels to a rule (`experiments/lif/08_tokens/l84_seen_puzzle/`)

L81 deduces a thing's kind from its traits, L82 reads the traits from an image, L83 writes a rule on kinds from a
few successes. Each was run alone. Here one session holds the three: two kinds are taught from one image each,
doors, keys and a coin are seen as images at their places, the network writes what each one is from what its eye
saw, opens doors by trying, writes the rule DOOR `opened by` KEY after two successes, and deals with a door and a
key seen afterwards at once. Nothing says what a thing is nor what opens what.

Two steps. L84.1 (`1_sorted/`, 9 tokens) is the interface alone: the things of L83 sorted from images, with the
clean-up stage this experiment adds between the eye and lib/kinds. L84.2 (`2_puzzle/`, 290,384 neurons, eighteen
tokens) is L83's session with every look made through the eye. The parts below the eye are L83's, copied (an
experiment uses only libraries); on `lib/kinds`. Both circuits are wired evenly (`WIRING = "even"`, below).

Replay of one session (seed 0): `python -m proto.lif.lang replay L84.2 --gpu --seed 0`, and the whole page with
the blueprint, `python -m proto.lif.lang view L84.2 --main --gpu`.

## What is added

**A clean-up stage between the eye and the traits (`circuit.net`, "the eye's glimpses made into traits").** In
L82.2 the eye's output populations were lib/kinds's `trait` lines. A trait the image does not have fired there at
5 to 60 Hz, and a trait fired at up to 300 Hz where lib/kinds was tuned on 100. The loss of L82.2 on clean images
was traced to this: at a kind's teaching, a trait glimpsed at 20 Hz was written as a trait of the kind (`typical`
is written by any spike while the kind is taught), and a thing that lacked it no longer resembled its kind. Now
the eye writes on a bus of its own (`glimpse`), under a floor (`GLIMPSE_FLOOR`), and a trait line is the look
itself (`examine`, the 100 Hz the libraries expect) relayed while the trait is glimpsed: `in_view[f] = examine &
glimpse[f]`, `trait[f] += in_view[f]`. A trait is then there or not, at one rate, only during a look.

**The image is shown before the look.** As in L82.2, the image is on for 300 ms (`SHOWN`) before `examine`: every
trait fires at an image's onset (L82.1).

**Even wiring.** See "The base's losses" below.

## Controls

L84.1: `cleaned` (as written), `raw` (L82.2's wiring: the eye's output as the traits), `traits given` (L81's
inputs); extra: `noisy`, `noisy raw` (degraded images), `blind`.

L84.2: `seen` (as written), `traits given` (L83: the traits as inputs, no image), `blind` (the eye cut: no trait,
so no kind and no rule, L79's search on every door); extra: `no rule` (L83's lesion, with the eye).

## The base's losses, traced

L81.2, L82.2 and L83 lost episodes in every condition alike (L83: 0.85, 0.80, then 0.55 to 0.70 solved, the rule
told included). Traced here on tuning seeds 12 to 25 of L83 (`after two`: 6 episodes lost of 42 on four seeds),
never on the report seeds. Four causes, in the order found:

1. **The runner: a wait that looked back.** A `wait until x` looked back to the onset that ended the wait
   before, so that a loop of waits misses nothing. A wait on *other* populations looked back too, and a signal
   that had fired before it began (a `dead` left from the question before) ended it at once, with the clock set
   back: the protocol then pulsed 900 ms early, a clearing pulse was lost and the wave seeded on the wrong token
   (seed 12). Since 2026-12-10 a wait looks back only when it is on the same populations as the wait before
   (`proto.lif.live`, a test). This is a defect of the tool, not of the network: it touched every experiment
   whose protocol waits on the network (L66 on), whose reports are to be run again (`docs/tech_debt.md`).
2. **The wiring: one neuron in a million has no synapse from a population.** A projection was drawn link by
   link, each with probability 0.5: a neuron gets 10 of a population's 20 on average, 3 or fewer once in 770,
   none once in a million. This network has about 290,000 neurons and several million such pairs, so a few
   neurons in every network are not reached by one of their inputs. Seen neuron by neuron on seed 17: one neuron
   of `exhausted` (20 neurons) had no synapse from the one move a guided walk asks, fired at 320 Hz through a
   veto of any weight, and set the latch that ends the walk, before its first step; one neuron of a gate's hold
   let 1 to 4 Hz through, and the agent was marked at a second place. With `WIRING = "even"` every neuron of a
   projection's target has the same number of synapses, from sources still drawn (`docs/netlang.md`). On the
   same 14 seeds the first two episodes are then solved 14 times of 14 (0.79 ± 0.11 and 0.93 ± 0.07 before, with
   the runner's defect; four of those seeds lost episodes with the runner fixed).
3. **Three timings of L81.2 and L83 that held by a few tens of ms** (met once the wiring was even, where a
   signal is about 10 % slower to rise; they are the "calls of the kind that nothing answers" of L83's report):
   the tick that takes a thing came as the things of the kind began to answer (the call now lasts 400 ms and the
   take comes 250 ms into it); the call itself sat at the floor of the identity's units and came in bursts of 20
   to 125 Hz (`CALL` = 30 for 20: 270 Hz, steady); a thing's `sorting` rises 100 ms after the kind it resembles,
   and with a kind read for 100 ms the synapses by which the thing answers its kind's call were written in the
   50 ms left, or not (`DECIDE` = 150).
4. **The eye's stray traits**, above (L82.2's loss on clean images).

## Results (report seeds 100 to 139, GPU, run once; mean ± standard error over seeds)

L84.1, the things of a session sorted from images (`results/l84_1_sorted_gpu.txt`): a key or a door resembles its
kind and only it (`sorted`), the coin none (`unsorted`), every thing of the seed right (`whole`), and what a kind
was taught, read back by a bare look (a trait it was shown with lit, one it was not silent):

| condition | sorted | unsorted | whole session | taught: hits | taught: rejections |
|---|---|---|---|---|---|
| cleaned | 0.98 ± 0.01 | 1.00 ± 0.00 | 0.90 ± 0.05 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| raw (L82.2's wiring) | 0.87 ± 0.03 | 1.00 ± 0.00 | 0.70 ± 0.07 | 1.00 ± 0.00 | 0.97 ± 0.01 |
| traits given | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| noisy (extra) | 0.80 ± 0.03 | 1.00 ± 0.00 | 0.38 ± 0.08 | 0.95 ± 0.01 | 0.99 ± 0.00 |
| noisy raw (extra) | 0.51 ± 0.05 | 1.00 ± 0.00 | 0.12 ± 0.05 | 1.00 ± 0.00 | 0.84 ± 0.02 |
| blind (extra) | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 |

L84.2, the session (`results/l84_2_puzzle_gpu.txt`):

| condition | door 1 | door 2 | door 3 | rule read after door 2 | things sorted |
|---|---|---|---|---|---|
| seen | 1.00 ± 0.00 | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.93 ± 0.04 | 0.99 ± 0.00 |
| traits given | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.97 ± 0.02 | 0.95 ± 0.03 | |
| blind | 0.97 ± 0.02 | 0.93 ± 0.04 | 0.95 ± 0.03 | 0.00 ± 0.00 | 0.14 ± 0.00 |

The third door (a door and a key seen after the second episode; a search with no repeat takes 5.00 attempts):

| condition | attempts when solved | in three attempts | coins fetched |
|---|---|---|---|
| seen | 3.21 ± 0.10 | 0.85 ± 0.06 | 0.10 ± 0.05 |
| traits given | 3.05 ± 0.05 | 0.95 ± 0.03 | 0.03 ± 0.02 |
| blind | 5.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 |

The first two doors cost what a search costs in every condition (3.55 ± 0.14 then 4.26 ± 0.16 attempts `seen`,
the search with no repeat 3.60 ± 0.15 and 4.30 ± 0.15). Questions (`seen`): the goal 983 ± 2 ms, the question
that ends with no fact on DOOR 2457 ± 16 ms, the one that ends on KEY by the rule 3059 ± 70 ms. With the way shut
the network says it does not know on 1.00 of the questions; the thing picked is the one expected on 0.96 ± 0.02.

Against L83's report before the fixes (0.85, 0.80, 0.65 solved `after two`; the rule told 0.90, 0.75, 0.70), the
same session with its things seen is solved 1.00, 0.95, 0.95. What is left: 12 questions failed of 598 `seen` (4
of 595 with the traits given), among them walks that do not stop on a token (2) and one call of the kind nothing
answers; on tuning seed 6 such a walk was a move's signal counted twice by the protocol (the world one move
ahead of the network), not traced further. Seeing costs 0.10 of the third doors in three attempts (0.85 against
0.95): a key or a door whose trait the eye missed at its one look has no kind (tuning seed 3), founds no rule or
answers no call, and is found by search.

On tuning seeds (as run before the report): L84.1 `cleaned` sorted 0.99 ± 0.01, whole 0.92 ± 0.08 (twelve
seeds); L84.2 `seen` three doors on six seeds of seven; L83 `after two` with the same fixes and no eye, seeds 12
to 25: three episodes solved 14 times of 14, the rule written 14 of 14, no question failed of 212.

## Predictions

- **A network's faults grow with its size when its wiring is drawn link by link.** With 20 neurons a population
  and one link in two, a neuron misses one of its inputs entirely once in 2^20 pairs: a circuit of a thousand
  neurons almost never holds one, one of 300,000 holds a few, and each one is a fault that depends on the seed
  alone and comes back at every use of that gate (seed 17 lost the same walk each time the same move was asked).
  The cure is not a stronger weight (a veto of 30, 90 and 240 failed alike) but a rule of wiring (a number of
  synapses per neuron), or populations of 40 (once in 10^12). The same count says how often a veto is weak: 3
  synapses or fewer of 20 once in 770 pairs.
- **What the eye glimpses is not what is known.** The same eye, with the same errors, gives a kind's traits
  written wrong at its teaching when its output is taken as the traits (`raw`), and right when a glimpse only
  gates the look (`cleaned`): the loss was at the interface, in what a stray 20 Hz writes, not in the eye.
- **The cost of seeing is paid at sorting, not afterwards.** Once a thing is sorted, everything is L83's: the
  rule is written and used alike with the traits given or seen. A thing whose trait flickers under the floor at
  its one look is left without a kind, and is then searched for as a thing of no kind (L79's search).

## Limits

- The glimpse's floor and the relay's values were set by hand on twelve tuning seeds (L84.1), nothing searched.
- A trait that flickers under the floor at the one look a thing gets is lost (tuning seed 7: a key's trait); the
  network does not look again. Noisy images are an extra of L84.1 only.
- The eye is L82's: trained offline as rates, on these parts, no Dale's law.
- The parts below the eye are copied from L83, which copies L81.2's (`docs/tech_debt.md`).
- Even wiring is a modelling choice (`docs/modelling-choices.md`): each neuron has exactly the mean number of
  synapses, where a brain has neither that nor independent draws. L81 to L83's reports were made with drawn
  wiring and the runner's defect; they are to be run again.
- The three timings above are the protocol's ticks (as in L81.2 and L83).
- Checked on Brian2 on one tuning seed only (seed 0, "seen", every population recorded; `crosscheck_seed.py`,
  2026-12-12): the same sortings, goals, things picked, rule read (DOOR `opened by` KEY) and attempts (3, 5, 3) as on
  the GPU, the three doors opened on both. Of the 53 values the protocol read or scored, 44 are identical; the 9
  others are times, 8 of them 50 or 100 ms apart and one 500 ms (the first `not known`, 2050 against 2550 ms). Over
  all the time recorded the rates of the 6,309 active populations correlate at 1.000 (mean 78.6 Hz on both); in the
  windows of the 19 reads, at 0.995, with 66 pairs of population and window of 89,873 firing above 20 Hz on one
  simulator only. One seed compares two draws of the noise and gives no rate of success: the statistical check, on
  about 8 report seeds, is still owed before this is shown (`docs/tech_debt.md`).
