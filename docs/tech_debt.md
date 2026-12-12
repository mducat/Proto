# Technical debt

Code-side shortcuts, known defects and checks owed, kept apart from the scientific limits (`docs/limits.md`). Each
item says where it is, why it matters, and what would pay it off. Remove an item when it is paid, and say so in the
commit.

## Circuits

- **L65 and L66 keep two leaks whose fixes change nothing measurable.** `taken`'s write took a token about 50 ms
  before the gap (fixed in `experiments/lib/tokens`, archived at dda4415: hold 90, release 45), and `done_copy`'s leak set `moved` (fixed by
  a hold of 90, release 45, in L65's values). With both, L65's report gives before 0.65 ± 0.07 and past 0.17 ± 0.05,
  against 0.69 ± 0.06 and 0.25 ± 0.06 as published; each fix alone is within noise on the tuning seeds
  (`results/l65_lif_tour_walk_tuning.txt`, `results/l65_lif_tour_walk_fixed_gpu.txt`, `results/tokens_fixed_taken.txt`).
  So L65 and L66 stay pinned at the lib before the fix (their copies in `experiments/.pins`), their results stand, and
  the long walks' failures are not these leaks. Pay off: nothing owed for L65; a new experiment on the tokens pins the
  lib as it is (`@ 9c6a8ccc04c3` for the net, `@ 65078b7d7914` for the params) and takes `done_copy`'s hold if it
  uses L65's loop.
- **Other leaks the rates tool reports in L65's loop.** `done_ask` relays 65 to 156 Hz while `ch_ask` is shut;
  `want_clear` 98 Hz while `ag_on` is shut; `step_*_w0` and `ask_by_*` 20 to 30 Hz (source `ch_ask` at about 400 Hz
  against a hold of 220); `heading_in_*` gates have a hold of 4, so all four `heading` units light at each answer.
  L66 works around `done_ask` by reading `act` as a register. Pay off: stronger holds, or brief signals on the left of
  the gates (the compiler's warning: `want_copy`'s source `fresh` is a state).
- **L65's knobs are more than it needs.** Its values were set by hand on eight seeds, which flattered it (before 0.88
  there, 0.57 ± 0.11 on tuning seeds 8 to 19, 0.69 on the report's). Searched since with `proto.lif.lang.runner.tune` on the
  twelve search seeds (six knobs, twelve settings, on the circuit with its leaks fixed): no setting gains, five lose
  over 2 standard errors, `L65_BIAS` changes nothing from 19 to 23 (`results/l65_lif_tour_walk_tuning.txt`). The
  values stay. Pay off: remove the knobs that change nothing when L65's values are next touched.
- **States that fade or let go during a long step.** L62's `last` fades within 2 s, the current token sometimes lets
  go after an answer, `at` needs 400 ms to let go. L66's exploration works around each in its protocol (`resume`,
  `here` held, a long `unmark`). Pay off: holds that last (`HOLD` values) in the shared tokens code.
- **The match of a place seen again is marginal** (`seen_again` floor 50 in `lib/tokens`, archived at dda4415, 42 in `l66_explore`):
  set on seed 0's trace. Pay off: a floor tuned on the tuning seeds for both false matches and misses.
- **The map's fixes are not searched.** The tour's map as L65 writes it is wrong in ways its short walks tolerate
  (half-written links, half-lit units, a token found again by two shared units, links to itself); `lib/map` fixes
  each by a value or a line (identities of 5 units in 48, `taken`, `unit`, `link`, `coming`, `prev`, `other`,
  `unasked`), first set in L67 on traces of tuning seeds 0 and 1. L65, L66 and L67 run on it do much better (their
  docs). Pay off: the values that trade off searched with `proto.lif.lang tune`.
- **L65 and L66 on `lib/map` have no folder.** They are run from copies of their folders whose files `use
  "lib/map"` and whose `show` is the library's (`SEE`, `LOOK`, `GAP`), not kept; the tables are in `results/` and the
  recipe in their docs. Two of the copies carry a value of their own that the recipe must repeat: L66.2's check
  (`mismatch : w=WANT, veto=120`; at 30 it called lost walks whose place agreed) and L66.3's relighting of the last
  written (`last.resumed : w=80`, against that latch's floor). Pay off: experiments of their own on `lib/map` if these
  numbers are to be shown.
- **`lib/map`'s new values are set on the stored map, not searched.** A stored unit whole or not written, the write's
  threshold, the last written held and its gap (`WHOLE`, `MAP_LINK_SET`, `MAP_LINK_RELAY`, `MAP_UNIT_SET`,
  `MAP_LAST_*`, `GAP`) were set on the map decoded after the tour on the 20 tuning seeds (no unit off on any, and the
  same one step either side of each value), the walk's three leaks on the triage of L66.2 on the 12 search seeds,
  confirmed on the 8 validation seeds; none by `proto.lif.lang tune`. The last written is the narrow one: the tour
  wants it cleared within its gap, L66.3's exploration wants it held over a second, and a latch that fades (with a
  floor against its coming back) broke one or the other; holding by itself (a recurrence of 1.2: at 1.0 it went out in
  0.8 s and L66.3 fell to 0.89) it needs a gap of 250 ms between places. Pay
  off: a clear of the last written that does not depend on the protocol's gap (a state of its own, set when the
  next token is written).
- **The plan's values were not set again on the map as it is now.** L67's two steps are built on `lib/map_plan`
  (pinned on the new `lib/map`) and reported on it (2026-12-06), with the plan's values as set on the first version
  of the map; the check's veto (`mismatch`, 120) is now the library's. On the report seeds 2 questions of 200 of L65
  and of L66.2 still find no way on the stored map. Pay off: the triage of those seeds.
- **L67's two protocols share their world, wave and walk by copy** (`turned`, `reach`, `moves_between`, `stand`,
  `wave`, `walk`): the circuits share `lib/map_plan`, the protocols do not yet. Pay off: these functions in
  `lib/map_plan/circuit.protocol` when L68 needs them.
- **L73 and L72's count do not go together**: under the count, a name asked on a token that holds no link under it read a token (two units at a high rate passing for four), so the definition was never called; L73 uses lib/map's veto. `expanding` lights again weakly after its first step (56 to 168 Hz, a few hundred ms) without effect seen. The slots' part is now copied in L70 to L73: to move into a library.
- **The decoding by a count is in L72 only** (four of five units against a floor of 100; lib/map's veto silences a token of four links: 0.33 against 0.85). It costs the climbs (0.78 against 0.88, an inherited fact after a writing 0.62 against 0.93: a relation a token lacks reads a token more often). Before it goes into lib/map: its limit in links, a floor and a light veto together, and the tour, L66.3 and L68.1 checked with it. L72's writing lasts until the protocol's next clear, and a wrong answer is stored like a right one.
- **L71's question of one relation is lost 6 times in 40 with the filing, 1 in 40 without** (`one slot`, the same seeds), not traced; none lost on the twelve tuning seeds. L71's firmer `due` (a veto, not a gate that leaked the next slot's relation) is not in L70, whose table was not run again. L70, L71 and L72 each copy the slots' part: to move into a library (`lib/held_question`) before a fourth use.
- **Two losses of the walks are corrected in L77 and in `lib/held_question` (as it is now; L75 to L77 pin it as it was), not in `lib/map` nor `lib/tour_walk`**: lib/map's decoding has no floor (one unit of an address reached a token: a move asked at a wall of a token whose store holds three links), and lib/tour_walk asks the clearing again just after a copy (`fresh` outlasts it; the new current token let go at times). L77 adds a floor under `reached_in` and shuts `ch_clear` while `moved` holds; L76 was reported without them, and L65 to L75 were not rerun. They belong in `lib/map` and `lib/tour_walk` once checked on the tour and on L66.3.
- **L77's `barring` is cleared by `blocked` alone**: its line names `got` too, which inside a token is the wave's `got` of that token (a name taken twice: the world's input and lib/map_plan's item), so the barring token outlasts the key taken. Harmless as it is used (read only while `need` holds, and `blocked` clears it before the next one), found on the replay. The input should be renamed.
- **L76 and L77's `no goal kept` loses the first attempt too** (nothing is asked), so it does not show what taking the goal up again adds on its own.
- **L79 was tuned by hand on eight tuning seeds** (three keys; one seed of each other condition), its two values (the veto that makes one key the first, `doubt` read by a veto) set after one trace each, not searched. `lib/puzzle` holds the parts L76 to L78 copied, on `lib/held_question` as it is now; L76 to L78 keep their own copies and were not rerun on it. L79's report ran from a copy of the committed sources (`git checkout-index`), because another thread was changing the simulator in the same checkout: two threads in one checkout need a way to run from a commit.
- **`lib/puzzle` and `lib/puzzle_synaptic` are two libraries for one thing.** L79.synaptic is level with L79 on the report seeds once two losses were traced (docs/experiments/lif/08_tokens/l79_lif_facts_by_trying.md); L76 to L78 were not run on `lib/puzzle_synaptic`, and `lib/puzzle` stays until they are. The guard on `done_copy` (a gate of `lib/tour_walk` that leaks with the agent held, and loses a step) is in `lib/puzzle_synaptic` only: the libraries on latches do not have it, and what it would give L76 to L79 was not measured. On synapses a question with no fact is taken as answered on 3 to 10 % of the cases (1.00 said not known on latches), not traced.
- **The language's conjunction with its default values leaks for a held left operand** (its NOT fires near 50 Hz: a state at 200 Hz passed at 26 to 57 Hz in L79.synaptic). `lib/puzzle_synaptic` sets `default and` with a NOT at 40 and 120; the language's own default (`DETECT`'s 12 and 8) is unchanged, so that the circuits written keep their fingerprint, and `docs/netlang.md` still says it holds up to 400 Hz in isolation (`--check`).
- **L81 was tuned by hand** on eight (L81.1) and twenty (L81.2) tuning seeds, nothing searched (`ANSWER`, its floor, the hold of `taken`, the reach floor of three units); its report seeds were run three times (once by mistake before tuning, a first report, the report after its losses were traced on tuning seeds: stated in its doc). L81.2 `by kind` solves 0.75 against 0.88 for L79's rule: 7 episodes of 40 are a call of the kind no key answers, not traced (none on the tuning seeds). `taken` held harder, the pick as a tick of its own and the fact's port waiting for the read to end are in L81.2 only, not in `lib/map`, `lib/puzzle_synaptic` nor L79 (where two keys that look alike can recruit two tokens the same way); the reach floor of three units is in `lib/kinds` only. Not checked on Brian2.
- **L83 copies L81.2's parts** (the things of a kind, what can be taken, the thing to try, the fact found) instead of taking them from a library: two experiments share them now, they belong in `lib/kinds` or a library over it. Its two identities more (`circuit.consts`) are fitted to the links it stores and the keys it reads them with, not far apart in general: another experiment with eighteen tokens needs its own, or more identity units. Nothing in it was searched; its report (20 report seeds, run once) shows the base losing an episode in four to five in every condition (walks that do not stop, calls of the kind nothing answers, three seeds with a wrong pick everywhere), more than on its twelve tuning seeds, not traced; one loss seen on a tuning seed is not traced either (a slot holding the definition's relation again beside the name). A question asked outside an episode must be let go (`again`, `clear_q`) before anything is shown: left ended, the token it started from keeps writing. Not checked on Brian2.
- **L84.2 copies L83's parts** in turn (and L84.1 the eye's wiring of L82.2): three experiments share the things of a kind, the thing to try and the rule; the clean-up stage between the eye and the traits (`glimpse`, `in_view`) belongs in a library with the eye once a `.consts` matrix can live in one.
- **`sought` cleared by `recall` alone lights again** (L83, L84.2, L81.2: found in L85, seed 0): 200 ms of clear silence the latch and it comes back 150 ms later by its slow recurrence. Harmless where one kind only is ever sought; L85 clears it by `clear_wave` too. Other latches cleared by a pulse of 200 ms may do the same: not looked for.
- **L85 copies L83's parts too** (the things of a kind, the thing to try, where a question ended), with its own changes (no `used`, `provided`, the kinds read back together): a fourth copy. The library these belong in should take L85's forms where they are the general ones (several kinds read back at once holds L83's one).
- **L86 copies L85's parts** (and adds the rule contradicted): a library for the rule on kinds (L83, L85, L86) is owed.
- **L87 copies them again** (and adds a thing gone, a kind that cannot be had, the alternative). A population only a protocol reads is not seen by `wait until` (L87's `none_left`): the compiler or the lint should say so.
- **L88 copies them too** (and adds a thing put down, the kinds not to hold). Three experiments (L86, L87, L88) each give DOOR a second link under a key picked by hand against the identities; a library should hold the rule on kinds with its second links, and the choice of a key should be checked by a tool (the overlap of two links of one token read under each other's key).
- **L89 copies them once more**, all of them together. Its first run lost the rule because three links in one store put 18 units on the address at a read: no tool says how many units a token's store will hold once an experiment's links are written (the linter could count them from the protocol's expectations).
- **L90 copies L87's circuit** and adds the places not stood on. Its protocol decides that a thing is seen only where the agent stops (the walk of `lib/puzzle` shows a place's object at each step, not what the place holds), and skips the walk when the agent already stands where it is to go (a walk asked to go nowhere ends on no token, as in L88).
- **L91 copies L90's circuit and L67.2's exploration.** The exploration has a fixed length set by the protocol and comes before the episodes; the walls seen while exploring are not kept, and a wave still reads a walled move as a link on a place that holds three (traced on tuning seed 0). Pay off: a library for the exploration once a second experiment uses it; the walls kept by the token.
- **L92 copies L91's circuit**, and its protocol keeps the world's account in two dictionaries passed to its helpers (`W`, `C`), unlike the earlier protocols. The protocol paces the exploring (`roam`, `settle`, when to stop). Pay off: with L91, a library for exploring (`look_round`, `step_out`, the places to finish) once a third experiment needs it.
- **L85 lets go of `opened` before the kinds in hand are read** (found in L86, seed 0): in the gap the token the agent stands on is read
  again and its links come among the kinds. L85's rule needs a kind at two openings, which hides it; L86's protocol holds `opened`
  until `consider` ends. L85's protocol is left as run (its report stands); to change with its next run.
- **Three fixes found in L84 live in L83's and L84's files, not in the libraries**: `WIRING = "even"`, the call of the kind (`CALL`, the take 250 ms into a call of 400 ms) and `DECIDE` = 150. L81.1, L81.2 and L82.2 set them in their own files too since 2026-12-11 (their reports run again); `lib/kinds` and `lib/puzzle` still hold the old values, so each experiment over them repeats the lines.
- **L78 was reported on twenty report seeds**, tuned by hand on eight tuning seeds, and its gain in puzzles solved over L77 (0.95 against 0.75) is not paired nor explained beyond one attempt less; its three unexplained failures (`no cause found`: the goal twice, the puzzle once) are not traced.
- **L77 was reported on twenty report seeds**, tuned on six tuning seeds; its values (the floor, the read's veto) were tried by hand, not searched.
- **L70 to L74 keep the read of a store that leaks** (traced in L75: `reading` and `stored` as gates; an empty store lets two units through and a token is reached). `lib/held_question` has it by vetoes; the older experiments were not rerun on it, and `lib/map_plan_shared` still has the gates (L68 reads through them).
- **L70 loses one question in eight, not traced** (28 of 240; 6 are loops that did not end; mostly the questions with a climb in each step, 0.82). Its
  report seeds were run three times (two leaks fixed on tuning seeds in between). Its `dictated` control does not work
  (the loop started again for each relation loses the thread), so what holding the question costs is not measured.
  Leaks were fixed one by one with stronger holds (220 on the emptying gates, 150 on the slots' write), not searched.
- **L69's losses are not traced.** One question in ten that needs a climb fails (15 of 27 failures: the loop gave
  up; 12 with no cause named), "none" falls to 0.80 with the climb allowed, and `tried[r] until moved` is L69's own
  line though the defect is lib/tour_walk's. It is pinned on a version of `lib/map_plan_shared` that held a veto on
  the wave's pointers, rejected since (no wave in L69: without effect there).
- **L68.1's main loss is traced, not fixed.** During the wave a wall is sometimes read as a weak link (30 Hz over
  100 ms where a link reads at 130 to 250: the links a token stores, read through a relation it does not hold, cover
  three of the five units of another identity); the survey does not count it as a token reached, but the pointer is
  written, and the walk stops on a token with no pointer. Tried on the 12 search seeds, paired, and rejected: a
  stronger veto in the decode (`MAP_VETO` 3, 4, 6: true links die first, far 0.75 to 0.17 and 0.00); a veto on the
  pointer until the survey's `hop` (the wave no longer completes, planned 0.08); the pointer's gate fed by `hop`
  (fetches 0.42). Left: a longer, firmer mark of "reached" in the survey to feed the pointer, or identities whose
  triple overlaps are bounded too. As a law: false links grow with the links a token holds. The two links that give
  a fetch's goal also miss one time in ten; the shared binding's values are the bench's first that worked. The per-token gates
  were not run on the report seeds (their report was stopped half way), so what the shared binding costs in L68 is
  not known. Its protocol copies L67's world, wave and walk again, has no causes for the triage, and counts each
  fetch's `lost` score (expected false) as a failed question in the triage's line. Pay off: `triage` causes, traces
  of the failed seeds, then `tune` on the search seeds if a value trades.
- **`use ... without` matches names as words.** A line of the library that names a removed population in any way is
  taken out, shown only by `--expanded`; roles left without a population in the params are not reported.
- **L67 has no causes for the triage.** A report lists every failed question under "no cause found": its protocol
  defines no `cause` of its own (the wave not reaching, a pointer missing, the walk stopping short). Pay off:
  causes written when the far walks are traced.
- **The wave is paced by the protocol.** Its phases (seed, expand, spread, advance, seal, probe) are pulses the
  protocol sends, each after a fixed wait or a `wait until`; a survey lasts until `dead`, and a wave 12 to 30 s of
  simulated time. Pay off: a clock or a sequencer in the network, and a survey that ends when its four moves are
  asked.
- **L67's far walks are not traced.** In step 1 one far goal in six is missed after a complete plan (a third before
  the map's rewrite); in step 2, since the walls are seen (2026-12-12), one near goal in eight and one far in five.
  Curiosity is local: on a place whose open moves are all made the protocol draws the move (a quarter of the steps).
  Pay off: trace them on tuning seeds; send the agent to a place where a move is left (a wave from it), as L90 sends
  it to a place not stood on.
- **Lesions are per condition.** L65's `tokens` and `types` conditions cut `ask.ch_ask` (otherwise every move is
  asked: the `no search` behaviour). A new condition in a folder built on L65 must repeat that cut (L66's `no check`
  does), or it silently runs without the search. Pay off: a default lesion set, or conditions that inherit one.

## Runner and language

- **Every report made with a protocol that waits on the network was run with a wait that looked back too far**
  (fixed 2026-12-10, `proto.lif.live`: a wait on other populations than the wait before ended at once on a signal
  fired earlier, and set the protocol's clock back). Concerned: protocols where a wait follows a wait on other
  populations (L67, L76 to L79, L81.2, L83). L81, L82.2 and L83 were run again on 2026-12-11 with L84's fixes; L67 and
  L76 to L79 are owed. The tour (L65, no wait) and L66 (one kind of wait a protocol) are not concerned.
- **Wiring drawn link by link leaves neurons that one input does not reach** (one pair of a neuron and a population
  in a million has no synapse, one in 770 has 3 or fewer of 20: L84's doc). `WIRING = "even"` in a circuit's params
  cures it for that circuit; every circuit written before keeps the drawn wiring, so that its results stand as they
  were, and holds these faults in proportion to its size. The default is not changed.

- **`weights(xs, M)` keeps its matrices in `.matrices/`** (each by the hash of its values, so that a worker process
  finds it; ignored by git, rebuilt from the `.npz` of the folder at each compile). A matrix is a `.consts` value read
  from a file of the folder by `matrix()`, so a library cannot carry one yet (L82's eye lives in the experiment).
- **Every protocol has `glyphs` (`proto.perception.glyphs`) in its scope**, put there by the compiler for L82's
  images: the world's images belong with the world's other parts in the protocol, and a second kind of image would
  want a general way for a protocol to bring in a generator.
- **A store in synapses is not read by the tools that read a store of latches.** `stored_map` (the triage's decoding
  of what the tokens hold, `lib/tour_walk`) reads the rates of `link_k_u`; on `lib/held_question_synaptic` there is
  no such population, the links are weights (`Bench.weights`, `bound_weights()` on the GPU). Pay off: a decoding
  from the weights of `port_k` onto the layers, when a walk on that library is triaged.
- **A bound synapse hears one neuron of its write signal and one of its clear** (chosen by its two ends,
  `motifs.third`), not the population: a write signal under 50 Hz in that neuron writes nothing. Sparse signals
  would need the population's rate (a trace per target on the GPU, a summed variable in Brian2).
- **`lib/held_question_synaptic` keeps a population it does not use**: `idle` (a NOT per token, lib/held_question's
  read), since `without idle` would also take out the walk's lines that name its own `idle`.

- **Early stop: one clock per GPU batch.** `proto.lif.live` ends each question when the walk ends, but the copies of a
  batch share the clock, so a batch lasts as long as its slowest copy; and failed walks seldom signal `dead`, so they
  run to the end of their window. L66 step 1 saved 15 %, not the 40 to 50 % hoped. Pay off: a walk that gives up when
  its moves are exhausted, and/or batches refilled with new jobs as copies finish.
- **The world's answer is late.** A protocol sees a population only once it has held 100 ms, read on 50 ms ticks, so
  the world answers a move 100 to 200 ms after it. L66 compares what is seen with the token reached only while that
  token is still read (`checking = seen & ans_on`). Pay off: shorter ticks, or a reading of onsets that does not need
  100 ms, if the protocols come to need it.
- **Wait semantics are subtle.** After a wait ends, the next counts a population only once it starts to hold, and the
  one that ended the wait only once it has let go (under 25 Hz over 50 ms). The window looks back to the last onset,
  possibly in the question before. This took four attempts to get right (`docs/experiments/lif/08_tokens/
  l66_lif_closed_loop.md`) and is tested only on a toy circuit (`tests/test_lang_protocol.py`). Pay off: tests of the
  cases met in L66 (a register that fades across the threshold, `found` rising just after the move, a population held
  from the question before).
- **Private access in the live GPU runner.** `Experiment._run_gpu_live` uses `_Copy._global` and `_Network._flush`,
  and tags neurons through `_Network.tag`/`tap`. Pay off: public methods on `GpuBatch` for a tap on some populations.
- **A read cannot record the past in a live protocol.** Its spikes are recorded only over the waits, or where the
  protocol turns `recording` on itself. A plain `read x over 100` after a fixed `wait` records nothing. Pay off:
  record ahead, or raise an error when a read's window was not recorded. The same holds for an `expect`: in a live
  protocol a window not recorded reads as silent.
- **Checkpoints: GPU only, no spikes, fixed schedules.** `--checkpoint T` (`runner.checkpoint`) saves the GPU's state
  at T without the spikes before it (L65's first 38 s gave 223 million, 0.9 GB), so the tools read from T on; Brian2
  and protocols that wait on the network refuse it. On L65 the last question (from 38.5 s) takes 31 s resumed against
  42 s in one go: most of what is left is building the circuit and the GPU network. Pay off: a cache of the compiled
  circuit and of the GPU network's arrays; Brian2's `Network.store(filename)` if a Brian2 run needs it.
- **A protocol's names are global.** A name assigned anywhere in a protocol, a function's argument included, is a
  Python name everywhere, not a population: L65's `ask_goal(at, ...)` makes `at` (the populations `at_0`, ...) a
  NameError in its schedule, so its expectation writes `expect "at" fires`. The libraries' protocols
  (`lib/tour_walk`'s triage causes) start their locals with `_` for this reason: `start` or `goal` as a local made
  `pulse start` and `on goal[o]` NameErrors in L65's schedule. Pay off: scope the names by function (the `_Names`
  transformer per `def`).
- **The triage's map reading is set on one map.** `stored_map` (`runner.triage`) counts a stored unit lit at 30 Hz,
  half lit under 150, from L65 on `lib/map`, where units are under 5 Hz or over 200; it reads a link whole only if
  every unit of one identity is lit, which the circuit's decode (with its veto) need not agree with: a link of 3
  units in 5 is "half written" for the triage and taken by the walk. `walk_causes` names the walk's populations
  (`at`, `current`, `dead`, `found`, the timers): a walk with other names needs causes of its own. A cause's
  condition is evaluated after the run, from the spikes recorded: in a protocol that does not record a span (the
  tour, in L65), a cause cannot read it. Pay off: when a new map or walk is triaged.
- **A protocol's `use` is not pinned.** `lib/map`'s protocol uses `lib/tour_walk`'s (the walk's triage causes) as
  it stands: a change there reaches every protocol that uses it at once. Protocols hold functions and constants,
  not circuits, so no fingerprint changes. Pay off: pins for protocols (`use "lib/x" @ print`), with copies in
  `.pins`, if a library's protocol comes to change what is shown.
- **Expectations are checked after the run.** `expect` is not a stop: a run whose first expectation fails still runs
  to its end (seconds to minutes). Pay off, with the checkpoints planned: stop a seed at its first failure when asked
  (`--fail-fast`), which needs the check on the live runner's ticks.
- **`lint` reads one branch of a waiting protocol.** A protocol that waits on the network is read with each wait run
  to its end, so inputs it would turn on only after a population held (L67.2's `see_*`, `advance`, `seal`) count as
  never on, and what they open as dead. Its reachability is an upper bound (a population reached may stay silent).
  Pay off: the inputs of a recorded run (`rates`' events) as the start, when one is at hand.
- **A bench's inputs are steady.** The protocol drives each at one rate (a latch about 200 Hz, a detector about
  50 Hz, from L65's traces by eye), where the real population has an onset burst, a fade, and noise of its own.
  Pay off: inputs replayed from a run of the experiment (each input's rate in bins, `rates --trace`).
- **A set's knob moves every role that uses the set.** `sensitivity` moves `L53_GATE.w_hold` in every gate at once;
  a weight that matters in one gate and not in another shows as their sum. Pay off: knobs per role, generated, if a
  search ever needs them.

- **A job started hidden runs Brian2 on NumPy.** In a process started with `Start-Process -WindowStyle Hidden`, the
  lookup of MSVC's environment (`_compiler_works`, `src/proto/lif/core.py`) comes back empty and Brian2 falls back to
  NumPy, about 1.7 times slower, with no error. Worked around by loading the variables saved from a working shell,
  with `DISTUTILS_USE_SDK=1`, in the launcher. Pay off: the core saves and reuses them itself, or says which target
  it took.

## Checks owed

Brian2 checks are run only before a result is shown to a supervisor or written into the essay, and when the GPU
simulator's dynamics change (`CLAUDE.md`, `docs/tools.md`). Decided on 2026-12-05: the checks owed below are run together, when
the project is summed up and the simplified repository is made, not before. Not checked yet:

- **L66** (the first experiment run as it goes, `proto.lif.live`, on both simulators): tokens against types, and
  against no check, on about 8 report seeds (`experiments/lif/08_tokens/crosscheck.py`, which runs Brian2 first);
  step 3, curiosity against random and no known (coverage).
- **L67** (on `lib/map_plan` since 2026-12-06): step 1, the wave against the search alone (near, far, lost), on about 8 report seeds: `crosscheck.py
  l67_explored_map/1_wave wave search near,far,lost`. Started on 2026-12-05 and stopped (decided: no check for
  now, it is not being shown yet): 16 runs at once hold about 9 GB and would take 6 to 9 h, since a question
  simulates a wave of 15 s. Step 2 is not to be shown as it is, so no check is owed for it.
- **Bound synapses** (2026-12-08, `motifs.bind`; `lib/held_question_synaptic`, L80, `bench/map_link_synapses`): the
  rule is the same on both simulators without noise (`tests/test_gpu.py`), and the GPU's dynamics changed only for
  circuits that hold such synapses, so L80 is owed a statistical check on about 8 seeds before it is shown.
- **L84** (the integrated puzzle): one tuning seed agrees (`crosscheck_seed.py`, its doc), which is not a statistical
  check. "seen" on about 8 report seeds is owed before it is shown. One run took 16 h 11 on Brian2 (6 min on the GPU)
  and holds about 1 GB with `crosscheck_seed.py`, which empties Brian2's monitor at each tick; `crosscheck.py` goes
  through `Experiment.run`, which keeps every spike recorded (28 GB when a first run was stopped), so it cannot do it as it is. Pay
  off: the emptied monitor moved into `Experiment.run`, then 8 runs at once.
- The GPU changes of 2026-12-04 (the spike tap; the faster neurons' kernel, b353b3d) are bit-identical on the GPU's own
  tests, so they need no check of their own.

## Repository

- **Three folders for L66.** `l66_closed_loop/1_wait/`, `2_world/` and `3_explore/`, each on L65: step 2's check is not in
  step 3's circuit. L67 joins them (exploration, check, walk) in its own two folders; L66's stay apart. Pay off:
  nothing owed unless L66 is run again.
- **PowerShell's `Set-Content -Encoding utf8` writes a BOM**, which the protocol's parser rejects (met twice). Pay
  off: read the text files of a circuit as `utf-8-sig`.
- **Scratch outputs.** `results/l66_tuning_scratch.txt` is overwritten by each tuning run (ignored by git, like the
  other scratch outputs named in `.gitignore`); traces are read by ad hoc
  scripts from wrapped text. Pay off: `--trace` writing JSON.
