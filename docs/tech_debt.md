# Technical debt

Code-side shortcuts, known defects and checks owed, kept apart from the scientific limits (`docs/limits.md`). Each
item says where it is, why it matters, and what would pay it off. Remove an item when it is paid, and say so in the
commit.

## What to pay first

Reviewed on 2026-12-13, after L92 (L93 was being written and is not covered). The order is by what it gives the next
proofs of concept (`docs/methodology.md`), not by how wrong the code is. Paid since: a
run keeps its rows, so that a failure in a report is looked at without running it again; what L85 to L94 copied from
each other is in a library, `lib/kinds/kind_rules`.

| | Debt | What it costs now | Size |
|---|---|---|---|
| 1 | A wall read as a link (L68.1, L90, L91, L92) | the one loss of these experiments that is traced and comes back | small to try, on tuning seeds |
| 2 | Eighteen tokens, three links a store, keys picked by hand | worlds made smaller to fit (L89); abilities that stay in separate experiments | a tool: small; more identities: medium |
| 3 | No way to run from a commit | a long report can pick up another thread's edits | small |

Before anything is shown to a supervisor, and not before: the Brian2 checks ("Checks owed"), and the reports of L67.1
and L76 to L79 run again if their numbers are quoted. The items on L65 to L74 slow nothing that is being built: leave
them until one of those experiments is taken up again.

## Circuits

- **S09's bench copies S08's bench line by line** (`experiments/emergent/s09_recruited_memory/1_bench`, 2026-12-28), as S08's copied S07's, and as S13's, S16's, S17's and S18's have since: an experiment uses `lib/` only. Paid by a library
  of the errand's bench (senses, units, wants, worth, act), which S07, S08 and S09 would share.
- **The race that finds a unit keeps a fixed push on its brake in every circuit but S18's bench** (`pick`, `w_ei=4`; 2027-01-01): right up to 64 free units, never over with 160 (S18's page, `race.py`). S08 to S17, S19
  and the one agent have 16, 40 or 64. Pay off where the units pass 64: S18's line (`w_ei=4 * min(1, 64 / UNITS)`). The number is given from outside; a brake that finds its own strength would be the real cure.
- **Every NOT of a circuit is built on the population `tonic`, whatever library wrote it** (found in S09, 2026-12-28). Two libraries set for two rates of it cannot both have theirs: S09 keeps the agent's
  (47 Hz), takes the store's out (`without tonic`) and gives the store's floor its own input; the store's three NOTs then run at 47 Hz, measured harmless there. Pay off: a steady signal a library names for its own NOTs.
- **`lib/emergent/recruited_tokens` does not work with `WIRING = "even"`** (0.17 named right against 0.92; S09). `WIRING_BY_LOT` in the experiment's params leaves its pools drawn by lot; the pattern names the
- **A bound synapse that inhibits once written (`inhibit`, S10, 2026-12-29) is known to the GPU and Brian2 only.** `--lite` counts it as unsupported; the gates simulator was not looked at. Paid when a gate experiment needs a mark.
- **S10.4's lost life and keys sought again are not traced** (2026-12-30, report seeds 246 and 247, tuning seed 18): on seed 246 the store names a thing for the first store before any fact of opened by is written, and key 6 is proposed 258 times with no trial that ends. Start: `timeline experiments/emergent/s10_recruited_marks/4_errand --gpu --condition marked --seed 246`.
- **S10.4's showing opens the pool before the look by a constant of the protocol** (AHEAD, 100 ms): the network does not order the two itself.
- **Two things can stand lit together where the network stands, in S10.4 and S12.2; the pool S12.2 adds against it is not a repair** (2026-12-30): when the last keys are recruited an early thing's cells come on beside them in `current`, and the kind is written onto both (S12's doc, step 2; 6 things of 144 over tuning and unread seeds, each a key recruited last with one of the first four things). S12.2's second pool on `current` (`one_stands`, 0.3 mV) removes the pairs (0 of 144) and leaves a store's place unwritten more often (5 of 72 against 1): on the unread seeds the lives with it meet no more needs than those without (263 against 268 of 288). The weight was chosen on 12 tuning lives, not searched as a value that trades two things (`tune`, search and validation seeds). S10.4 stays as reported, without the pool; its seed 246 and its keys sought again may be this fault: not looked at. Paid by that search, or by a writing of the place that more inhibition does not weaken; then the pool and the 2-minute check (`at`, `stands`, `seen`, `apart`) move into `lib/emergent` beside the store.
- **A store's place is not written at the showing in 3 lives of 12 of S12.2's report** (seeds 260, 268, 271; 2 of 12 on tuning seeds 4 to 15: 11 and 14), the same lives with the acts shown: asked just after, the store names nothing. It comes with the second pool on `current` (entry above): without the pool, 0 of 36 stores on the report seeds and 1 of 36 on the tuning seeds. In three of the five lives the store names the place during the life all the same (2 or 3 silences a life) and nothing is lost; in seeds 260 and 268 it stays silent (21 and 12 times) and 12 and 4 needs are lost in those lives (8 and 3 of them that store's). Not traced: a link written in part, which the store's floor lets through or not (S09.3), is the first thing to look at. Start: `timeline experiments/emergent/s12_learned_acts/2_agent --gpu --seed 260 --window 0:19500` with `NEEDS_MET=0`, beside the same with the condition `one pool`.
- **The agent's circuit and protocol are copied a third and a fourth time** (S12.2's `2_agent` from S10.4's `4_errand`, S11.3's `3_agent` from S12.2's; 2026-12-30), each some 400 lines of circuit and 470 of protocol with a few lines changed. Paid by a library of the agent (the errand's senses, wants, acts, store and marks) once its parts stop moving.
- **S10's area of the things of a kind is written in the experiment**, with S03's `area` macro; it belongs in `lib/emergent` beside the store once the errand uses it too.
- **S09's step 2 copies its step 1** (`2_paced` from `1_bench`, 2026-12-28), and drives the store through relays of 20 neurons with links weighed by hand (`NEED_IN`, `REL_BY` times 4 and 2, a lead `LAG` of 150 ms at the showing): a relay the size of the source it stands for needs a population that a part of the circuit can switch.
- **A `size=` given to a conjunction by a veto or to an `any(...)` is not taken** (found on 2026-12-30 in S10.3 and S10.4, whose relays `relation`, `inverse`, `new_link`, `write_link` and `listing` have 20 neurons where their values say 40). The compiler now warns of it; it does not make the size, which would change those two circuits. Their values and page are to be corrected.
- **The decoder's recorder cannot follow a protocol that waits on the network** (`proto.lif.decode.record`, found with S09.2, 2026-12-29): it plays a schedule fixed in advance. S09's link cells were read by a script of the same lines on a run as it goes (`play_live`, every population recorded), not kept in the repository. Paid by a `record` that takes a live protocol.
- **`use ... without X` removes every line of the library that mentions X, not only its definition** (found in S09.2, 2026-12-28): the store's links from `relation` went with it, silently, and an override of their weight changed nothing. A lint line for a `without` that removes links would have said so.
  library's populations from outside. Pay off: the library says it itself (which changes its pin for S03 and S05).
- **The senses can disagree with the body after a lost need, in the agents of S07 and S08** (`2_agent`, `3_agent`; found on 2026-12-28). A need's start clears the hand and the senses and leaves
  the body where it is. After a need lost at the thing's place the next one begins there sensing `nowhere`; `take` then works, and the senses say `holding, at no place` until the next walk. In S08 a
  found unit of the way back is then chosen on. Both keep the same rule, since one is compared with the other. Pay off: at a need's start sense the place the body is at, in both together, checked again.
- **The pause that ends an act is a race, in S07's circuits and S08's** (`lull`, `wait_over`; found on 2026-12-27, S08's doc). What lights `lull` is put out by it, so it can hold in
  part of its cells (some 50 Hz); the network goes on, but a protocol that waits for `lull` alone sees nothing and gives the need up: 2 needs of 1,248 on S08's bench, 2 of some 3,200 in the lives of S07's
  agent kept so far (one in the second report, in a life that had already lost its order). And it can come before the body sets off, when the world is slow to answer: the arrival is then lost. S08's step 2 waits for
  the next stage too and sets off first; S07 is left as reported. L127 to L131 have a pause of the same kind (`lull <- wait_over`), not looked at. S13's bench, S17's and S18's
  have it still, in 1 walk back of some 330 (16 of 5,357 in their kept lives): the protocol reads what is wanted on `aims`, whose cells hold at some 65 Hz, hardly over the 50 its wait asks for, and after a weak
  burst it sees the want 200 ms late (S18's page, seen on spikes). It costs a choice made in the wrong place, and in S18 demands lost for good. Paid in
  S18's repaired circuit alone (`patient`: `lull` cleared by `moving` too; none in its first eight lives); the others keep it, as reported. Pay off there: the same line, a pause lit all or none, or a protocol that waits on `fired`,
  the act itself.
- **The pause that ends an act can be undone by the first spikes of the stage it lights** (`state lull cleared by renewed`; found on 2027-01-01 on the spikes of S18's seed 330; S18's page, `pause_alone`). Neither stage holds and what the act kept
  comes back in part. None in 768 at the normal values, 14 of 779 with the slow relay a tenth weaker. In every circuit with that chain: S07 to S18, the one agent's first version (S14, S15). They keep it, as reported. Paid in S19's condition `sure`: `ended = tonic & renewed`, `lull` cleared by `ended`.
- **A success felt as the wait for it ends is kept in part or not at all** (S18's rule, `find_needed`; found on 2027-01-01 on S19's `rule_alone`, `LATE=.6`): comparing takes 250 ms and the pause, lit by then, leaves some 340; an act can then give up a sense it needs, which S19's rule asks for again at its next failure and S18's does not. Pay off: a pause that waits for `compared` after `brought`, or a longer wait (`WAIT` 1.2 holds, S18's step 5).
- **A unit found just as the body leaves is written with the senses of two places** (S08's recruiting, S18's seed 325; 2027-01-01): 1 life of 66 in S18's report. Maybe the same in S19's seed 350, 1 life of 12 (a unit at the store for both sides of the light; read on the rows, not on the spikes). The choice does not wait for the race that finds the unit (1.0 to 1.15 s with 64 free). Pay off: write only while the senses stay as they are.

- **L122's part is written twice**: in the experiment and in `experiments/bench/ways_taken` (a bench `use`s only
  libraries). Its values (`STRANGE`, `TEACH`, `KNOWN`, the floor) are the first tried, set on four tuning seeds of
  the bench on Brian2, none searched (the report loses nothing, so there is nothing to search for yet). Pay off: `lib/ways` once L123
  builds on it, the bench then on the library; `tune` on `L122_KNOWN` and `L122_STRANGE` when a harder world loses questions.
  Its protocol's `tell` and `ask_of` are L80's, copied a further time.

- **`lib/kinds/kind_rules`: L95 and L96 are its first experiments, and each adds parts and steps of its own.** L95 keeps
  the place aimed at, the door's synapses from it and the door expected in its own `circuit.net`, with five ticks in
  its protocol; L96 keeps a thing's own traits, the agreement with the door and the tie, and copies `next_place` to
  hold the call 300 ms longer (`place_to_go`, `call_agreeing`). L98's signs and model and L99's clock are in `lib/kinds/cycle_clock` since L100 (L99's circuit, by `shape`; L98 and L99 keep their own files); its ring is still restarted by a latch and a delay set by hand (`turning`, `turn_due`). L101's schedule (the map, the kinds and the things of L93's world) is copied from L95's protocol: a fourth copy; its steps are in `lib/kinds/rule_told` since L102, the copies stay. L102's words said and heard are in `lib/kinds/spoken_names` since L103; L102 keeps its copy so as to keep its reported fingerprint. `OWN_RULE` and `STRAY_STEP` correct two faults of the library (L101) and are off by default, so that L93 to L100 keep their circuits: to turn on for good when one of those is run again. L97 copies L96's parts whole (the tie by contrast): the third experiment, so the move is due. L96 runs `REVISE` with `CHAINED`, not run together
  before (its control alone uses the revision; 9 episodes of 9 on tuning seeds). Pay off when a third experiment
  needs either: the parts under a constant of the library (`FORESEE`, `TIE`), the call's length as a parameter of
  `call_thing`. The library
  holds what L85 to L94 copied from each other, and gives
  their circuits with their constants (compared by `shape`, without a run: all of L85 to L87, L89, L92, L93 and L94;
  L88's but for L89's fix, nothing added to a rule when a thing put down opened the door). Its protocol's steps were
  checked by playing L89, L92, L93 and L94 written with them against the originals, the waits answered by the same
  draws: the same inputs at the same times. Left out: L83's and L84's own forms, L85's control `one kind`, and the
  places marked by standing on them (L90, L91), which L92's form replaced. Not run together: `PUT_DOWN` with `CHAINED`
  (the two say differently what is in hand), and `PLACES` with either. L93 and L94 were compared again once
  final (562447b): the same circuits, the same inputs at the same times.
- **A wall read as a link sends the walk the wrong way** (traced in L68.1 and on L91's tuning seed 0; L90's seed 1 and
  L92's seed 0 are the same loss): a place that holds three links, asked for a move that is walled, gives enough units
  of another place's identity; the wave writes a pointer through the wall. Stronger vetoes were tried in L68.1 and
  rejected (below). Not tried: the walls, seen while exploring, kept by the token, so that the wave asks only the
  moves found open. Pay off: that, on L92's tuning seeds, seed 0 first.
- **Eighteen tokens and three links a store are a ceiling, and the fit is made by hand.** `ALL_IDS` (`lib/puzzles/puzzle`)
  holds sixteen identities far enough apart under every key; L83 added two fitted to its own links, and L85 to L92 use
  the same eighteen. L89 cut its world to seven places and two doors to fit. A second link under a token needs a key
  no relation uses, picked by hand against the identities (L86 to L89: a bad key gave two units of KEY's identity in
  L88), and three links in one store put 18 units on the address and lost L89's rule. Pay off: first a tool that takes
  a protocol's links (who stores what, under which key) and prints, for each read, the units lit and the largest
  overlap with another identity; then more identity units, searched as the sixteen were, when a world needs a
  nineteenth token.
- **Three fixes found in L84 are in `lib/kinds/kind_rules`, not under it**: `WIRING = "even"`, the call of the kind (`CALL`,
  the take 250 ms into a call of 400 ms) and `DECIDE` = 150; with them `taken` held harder (260, 14) and the pick as a
  tick of its own, from L81.2. An experiment over `lib/kinds/kinds` or `lib/puzzles/puzzle` alone still has to repeat the lines.
  Pay off: build on `lib/kinds/kind_rules`.
- **What the protocol still decides in L90 to L92.** A thing is seen only where the agent stops, not on a place a walk
  passes; the walk is skipped when the agent already stands where it is to go (it ends on no token); L92's protocol
  says when to explore for a door not known (`roam`), when the moves are all asked (`settle`) and when what was
  lacking is met. These are limits of the results as much as debt (their docs). Pay off: when an experiment moves one
  of them into the network.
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
  (half-written links, half-lit units, a token found again by two shared units, links to itself); `lib/map/map` fixes
  each by a value or a line (identities of 5 units in 48, `taken`, `unit`, `link`, `coming`, `prev`, `other`,
  `unasked`), first set in L67 on traces of tuning seeds 0 and 1. L65, L66 and L67 run on it do much better (their
  docs). Pay off: the values that trade off searched with `proto.lif.lang tune`.
- **L65 and L66 on `lib/map/map` have no folder.** They are run from copies of their folders whose files `use
  "lib/map/map"` and whose `show` is the library's (`SEE`, `LOOK`, `GAP`), not kept; the tables are in `results/` and the
  recipe in their docs. Two of the copies carry a value of their own that the recipe must repeat: L66.2's check
  (`mismatch : w=WANT, veto=120`; at 30 it called lost walks whose place agreed) and L66.3's relighting of the last
  written (`last.resumed : w=80`, against that latch's floor). Pay off: experiments of their own on `lib/map/map` if these
  numbers are to be shown.
- **`lib/map/map`'s new values are set on the stored map, not searched.** A stored unit whole or not written, the write's
  threshold, the last written held and its gap (`WHOLE`, `MAP_LINK_SET`, `MAP_LINK_RELAY`, `MAP_UNIT_SET`,
  `MAP_LAST_*`, `GAP`) were set on the map decoded after the tour on the 20 tuning seeds (no unit off on any, and the
  same one step either side of each value), the walk's three leaks on the triage of L66.2 on the 12 search seeds,
  confirmed on the 8 validation seeds; none by `proto.lif.lang tune`. The last written is the narrow one: the tour
  wants it cleared within its gap, L66.3's exploration wants it held over a second, and a latch that fades (with a
  floor against its coming back) broke one or the other; holding by itself (a recurrence of 1.2: at 1.0 it went out in
  0.8 s and L66.3 fell to 0.89) it needs a gap of 250 ms between places. Pay
  off: a clear of the last written that does not depend on the protocol's gap (a state of its own, set when the
  next token is written).
- **The plan's values were not set again on the map as it is now.** L67's two steps are built on `lib/map/map_plan`
  (pinned on the new `lib/map/map`) and reported on it (2026-12-06), with the plan's values as set on the first version
  of the map; the check's veto (`mismatch`, 120) is now the library's. On the report seeds 2 questions of 200 of L65
  and of L66.2 still find no way on the stored map. Pay off: the triage of those seeds.
- **L73 and L72's count do not go together**: under the count, a name asked on a token that holds no link under it read a token (two units at a high rate passing for four), so the definition was never called; L73 uses lib/map/map's veto. `expanding` lights again weakly after its first step (56 to 168 Hz, a few hundred ms) without effect seen.
- **The decoding by a count is in L72 only** (four of five units against a floor of 100; lib/map/map's veto silences a token of four links: 0.33 against 0.85). It costs the climbs (0.78 against 0.88, an inherited fact after a writing 0.62 against 0.93: a relation a token lacks reads a token more often). Before it goes into lib/map/map: its limit in links, a floor and a light veto together, and the tour, L66.3 and L68.1 checked with it. L72's writing lasts until the protocol's next clear, and a wrong answer is stored like a right one.
- **L71's question of one relation is lost 6 times in 40 with the filing, 1 in 40 without** (`one slot`, the same seeds), not traced; none lost on the twelve tuning seeds. L71's firmer `due` (a veto, not a gate that leaked the next slot's relation) is not in L70, whose table was not run again.
- **Two losses of the walks are corrected in L77 and in `lib/questions/held_question` (as it is now; L75 to L77 pin it as it was), not in `lib/map/map` nor `lib/map/tour_walk`**: lib/map/map's decoding has no floor (one unit of an address reached a token: a move asked at a wall of a token whose store holds three links), and lib/map/tour_walk asks the clearing again just after a copy (`fresh` outlasts it; the new current token let go at times). L77 adds a floor under `reached_in` and shuts `ch_clear` while `moved` holds; L76 was reported without them, and L65 to L75 were not rerun. They belong in `lib/map/map` and `lib/map/tour_walk` once checked on the tour and on L66.3.
- **L77's `barring` is cleared by `blocked` alone**: its line names `got` too, which inside a token is the wave's `got` of that token (a name taken twice: the world's input and lib/map/map_plan's item), so the barring token outlasts the key taken. Harmless as it is used (read only while `need` holds, and `blocked` clears it before the next one), found on the replay. The input should be renamed.
- **L76 and L77's `no goal kept` loses the first attempt too** (nothing is asked), so it does not show what taking the goal up again adds on its own.
- **L79 was tuned by hand on eight tuning seeds** (three keys; one seed of each other condition), its two values (the veto that makes one key the first, `doubt` read by a veto) set after one trace each, not searched. `lib/puzzles/puzzle` holds the parts L76 to L78 copied, on `lib/questions/held_question` as it is now; L76 to L78 keep their own copies and were not rerun on it.
- **`lib/puzzles/puzzle` and `lib/puzzles/puzzle_synaptic` are two libraries for one thing.** L79.synaptic is level with L79 on the report seeds once two losses were traced (docs/experiments/lif/11_puzzles/l79_lif_facts_by_trying.md); L76 to L78 were not run on `lib/puzzles/puzzle_synaptic`, and `lib/puzzles/puzzle` stays until they are. The guard on `done_copy` (a gate of `lib/map/tour_walk` that leaks with the agent held, and loses a step) is in `lib/puzzles/puzzle_synaptic` only: the libraries on latches do not have it, and what it would give L76 to L79 was not measured. On synapses a question with no fact is taken as answered on 3 to 10 % of the cases (1.00 said not known on latches), not traced.
- **The language's conjunction with its default values leaks for a held left operand** (its NOT fires near 50 Hz: a state at 200 Hz passed at 26 to 57 Hz in L79.synaptic). `lib/puzzles/puzzle_synaptic` sets `default and` with a NOT at 40 and 120; the language's own default (`DETECT`'s 12 and 8) is unchanged, so that the circuits written keep their fingerprint, and `docs/netlang.md` still says it holds up to 400 Hz in isolation (`--check`).
- **L81 was tuned by hand** on eight (L81.1) and twenty (L81.2) tuning seeds, nothing searched (`ANSWER`, its floor,
  the hold of `taken`, the reach floor of three units). Its report seeds were run four times, the last on 2026-12-11
  with L84's fixes (its doc). In L79 two keys that look alike can recruit two tokens the same way.
- **A question asked outside an episode must be let go** (`again`, `clear_q`) before anything is shown: left ended, the
  token it started from keeps writing (L83). Nothing checks it.
  The same with a token left in view: L96 showed a gate and a key with the gate just opened still the current
  token, and the place storing `holds` took three units of that gate's `is a` link (first store, the key of E): the
  wave or the walk failed there on six third episodes of its first report. Corrected in L96's protocol
  (`forget_door`, `quiet` before showing). Pay off: `show_thing` checks that no token is chosen (an `expect`), or
  the write waits for the read to stop in `lib/puzzles/puzzle_synaptic`.
- **A kind's traits can come back too late for the look** (L96, report seed 108): GATE's `typical` traits lit 150
  to 200 ms into `examine`, the kind was resembled for the last 50 ms of `decide` and its `is a` link written for
  150 ms, not whole: the gate had no kind, and no rule applied to it. One thing of 72 shown in that report.
  Pay off: `decide` given once `complete` has held, not at a fixed time (`lib/kinds/kinds`, `SETTLE`).
- **The clean-up stage between the eye and the traits** (`glimpse`, `in_view`) is written in L84.1 and L84.2. It
  belongs in a library with the eye, once a `.consts` matrix can live in one ("Runner and language").
- **`sought` cleared by `recall` alone lights again** (L83, L84.2, L81.2: found in L85, seed 0): 200 ms of clear silence the latch and it comes back 150 ms later by its slow recurrence. Harmless where one kind only is ever sought; L85 clears it by `clear_wave` too. Other latches cleared by a pulse of 200 ms may do the same: not looked for.
- **L85 lets go of `opened` before the kinds in hand are read** (found in L86, seed 0): in the gap the token the agent stands on is read
  again and its links come among the kinds. L85's rule needs a kind at two openings, which hides it; L86's protocol holds `opened`
  until `consider` ends. L85's protocol is left as run (its report stands); to change with its next run.
- **L78 was reported on twenty report seeds**, tuned by hand on eight tuning seeds, and its gain in puzzles solved over L77 (0.95 against 0.75) is not paired nor explained beyond one attempt less; its three unexplained failures (`no cause found`: the goal twice, the puzzle once) are not traced.
- **L77 was reported on twenty report seeds**, tuned on six tuning seeds; its values (the floor, the read's veto) were tried by hand, not searched.
- **L70 to L74 keep the read of a store that leaks** (traced in L75: `reading` and `stored` as gates; an empty store lets two units through and a token is reached). `lib/questions/held_question` has it by vetoes; the older experiments were not rerun on it, and `lib/map/map_plan_shared` still has the gates (L68 reads through them).
- **L70 loses one question in eight, not traced** (28 of 240; 6 are loops that did not end; mostly the questions with a climb in each step, 0.82). Its
  report seeds were run three times (two leaks fixed on tuning seeds in between). Its `dictated` control does not work
  (the loop started again for each relation loses the thread), so what holding the question costs is not measured.
  Leaks were fixed one by one with stronger holds (220 on the emptying gates, 150 on the slots' write), not searched.
- **L69's losses are not traced.** One question in ten that needs a climb fails (15 of 27 failures: the loop gave
  up; 12 with no cause named), "none" falls to 0.80 with the climb allowed, and `tried[r] until moved` is L69's own
  line though the defect is lib/map/tour_walk's. It is pinned on a version of `lib/map/map_plan_shared` that held a veto on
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

- **`until` does not take a weight of 0** (found on 2026-12-30 with S12.2's lesion `one pool`): `x until y : w=0` fails at compile with `KeyError: 'clear'` (`compile.py`, `w = o.pop("w", None) or o.pop("clear")`: a zero counts as no weight). A lesion that silences such a line writes 1e-6. Paid by testing for `None`.
- **S04.3 and S04.5 are copies of S04.2's circuit and protocol, S04.4 of S04.1's** (`experiments/emergent/s04_learned_order`, 2026-12-24): only the
  rule's values, a line that punishes, the step time and the conditions differ. Paid by moving the common part to `lib/`.
- **S06's learned value has two sets of values** (2026-12-25; `experiments/lib/emergent/learned_value`): the benches' and, in `3_types`, smaller steps, because a choice lasts longer in
  L69's circuit and leaves more marks. A rule that normalised its marks would need one.
- **`use ... without tonic` also takes out the lines that drive S06's value cells** (2026-12-25): `3_types` writes them again. Forgotten, the cells stay silent and nothing warns.
- **S06's value cells see a rise at every change of situation** (2026-12-25; `experiments/lib/emergent/learned_value`): the new situation's depressing synapses begin with a burst while the old one is still on, some 60 ms.
  The repair (`MASKED` in S06's `1_bench`, and S07) is not in the library: `2_order` and `3_types` still have the leak, and were never run with the reward withheld. Validated and reported on S06's bench (2026-12-26). Paid by moving it to the library, with the stronger hold on `better` (`BEFORE` 12, S07) once that is run on S06's tasks.
- **An f-string that is a bare value makes a run keep every spike** (2026-12-25): `cause f"{why}"` reads as the pattern `*`, so `Experiment.reads` is the whole circuit, and nothing says so. S07 held over 15 GB that way (6 lives of 264,354
  neurons; 8,260 a life once the text was `f"lost: {why}"`). Paid by a run that prints how many neurons it keeps, or a lint line.
- **S05's times of arrival come from a scratch script** (2026-12-25; `results/scratch/`, not kept by git): the protocol cannot measure when an
  assembly chosen during the run lights. Paid by such a measure in the language.
- **Checks owed on Brian2:** S07's agent (a life is over 5 h; its bench is done); L75 on more seeds (one done, 3.2 h; one question lost on Brian2 only, `up`, its loop did not end: not traced); S04's life in L69's circuit (223,760 neurons, over 5 h).

- **S04's sweep is a script of its own** (`experiments/emergent/s04_learned_order/1_bench/sweep.py`, 2026-12-24): it makes one
  GPU batch of many settings, which `run` and `sensitivity` do not do for two conditions at once. Paid by a `sensitivity` that
  takes conditions and batches the settings.

- **`--gpu` alone can size a batch past what the host memory pins** (S03's sweep, 47 conditions, 2026-12-24): the run died
  in the transfer (`cudaErrorAlreadyMapped` in `hostAlloc`, most likely memory) at its first batch. `--gpu 36` ran it. Paid by counting the
  pinned memory of the transfer in the batch's size.

- **A matrix file is not covered by a library's pin** (`lib/emergent/lottery_tokens/lots.npz`, 2026-12-24): changed, the pinned circuit
  would change with no warning but its fingerprint. Paid by pinning a hash of the files a `.consts` reads.

- **A protocol sees the `.params` of its first condition only** (and the `.consts`, and the populations it can read: S17, 2026-12-31, whose switch read as off and whose reads of the pools failed until its largest condition was put first). A value the protocol uses and a condition moves is
  silently left as it is: S01's sweep of its drives first gave seven identical rows, found because they were identical.
  S01 works its drives out itself (`regime`). Paid by evaluating `.params` for each condition when the schedule is
  built, or by refusing a condition that changes a value the protocol reads.

- **A wait on the network after a question that was not waited on sets the clock back** (L110, 2026-12-15). A
  protocol whose questions end on fixed windows, followed by one that waits on the same population (`wait until
  dead`), had the wait look back to an earlier onset of `dead`: the schedule's clock went back by several seconds and
  the events that followed fell on top of earlier ones (the rows' question windows end before they start). Not
  traced in the runner; L110 uses fixed windows from its overlaps on. The fix of 2026-12-10 covers a wait on other
  populations than the wait before, not this case. Traced with L113 (2026-12-16): a wait is looked at from the
  moment the schedule reaches it, which is before the time it starts (the schedule runs ahead of the simulation by
  what it has queued), and a wait on the populations of the wait before looks back to that wait's end: a population
  that holds in between (L113's `declined`, set at the offer a second before the wait) ends the wait there, and the
  clock is set to that time, earlier than the events already queued. A walk's loop of moves relies on the look back
  (a `found` that rises while the world carries a move out), so it is kept; `wait until ... within ... from now`
  (L113, with a test) looks at nothing earlier. Pay off: a wait that looks back still never ends before the time it
  is called; to check on L66 and the walks before changing it.
- **L113 copies L110's line** (`timer_ask until writing_now`, with its value). Pay off: into
  `lib/questions/held_question_synaptic`, pinned again by L80, L110 and L113 (another fingerprint for L80: to run again).
- **`lib/kinds/kind_rules` still `use`s `lib/kinds` by the path it had before the groups** (2026-12-24): its pin covers its
  statements, the `use` line too, so the line written with the new path would unpin every experiment on it. Pay off: with
  the library's next change.
- **A constant of an experiment replaces a library's of the same name without a word** (2026-12-27): the guard on names covers
  populations, not `.consts`. S08's `UNITS` changed the size of a part of the agent's libraries; one condition of three failed to
  compile, the others built a wrong circuit. Setting a library's constant on purpose is allowed and used, so an error is too much.
  Pay off: a warning that names the library, silenced by a word on the line.
  It cost again on 2026-12-30: S11.3's `BRAKE` (caution's brake on the choice of a want) replaced `BRAKE` of
  `lib/emergent/recruited_tokens` (the brake of the store's cells). The circuit compiled, the lint said nothing, the
  store wrote nothing, and a batch and a morning's reading were void before the showing was looked at. The same holds
  for a `.params` value. Until the warning exists: after copying or adding a value to an experiment on the agent's
  libraries, run the showing alone (`NEEDS_MET=0`) and read `taught`.
- **A synapse takes one punisher** (2026-12-30, S11.3): `go += fact punished by worse` could not also be `punished by
  nothing_came`, so the fixed step for an act that brought nothing is on a second set of synapses from the same marks
  (`tested`, a copy of `fact`), and a want's weight in a situation is in two parts with two reads. Paid by a list of
  punishers on a `punished by` line, each with its dip.
- **A protocol reads `circuit.params` with no condition** (2026-12-30, S11.3): a value a condition's name sets
  (`fee 3`, `caution 2.5`) is seen by the protocol at its default; a measure that needs it reads the name again.
- **The memory of a GPU batch is not foretold by the tools** (2026-12-30): about 1.2 GB of the host's memory for
  each condition built and 0.6 to 0.75 GB a life (two conditions of one life of S11.3's agent: 3.2 GB; four: 7.2 GB;
  six passed 8 GB), so the conditions of a batch count as much as its lives. Six lives of 24 needs of one condition
  hold 7.1 GB at their peak (23 min): a batch declared `--ram 7` was stopped by its watch two minutes from its end, and
  the 21 minutes of the card were lost. Until the estimate exists, declare a batch one GB over the last peak read.
  Paid by an estimate printed before the batch starts, from the circuit's size and the jobs.
  What grows as a batch runs is its spikes: 4 bytes a spike of every population the protocol names, kept on the host
  to the end, then 8 bytes a spike of each population a read asks for while the rows are measured. S11.3's agent
  records 10,152 of its 31,882 neurons (272 populations named): 0.024 GB a minute and a life (0.10 GB a minute with
  four lives, 0.19 with eight), so 1.2 GB, and about 1 GB a life of 24 needs (six lives: 6.9 to 7.1 GB; eight would
  end near 10). A ceiling cannot be raised once a job is queued or runs (its wrapper read it at its launch): two
  batches of eight lives and four of four were stopped by hand for that, and a trace of three lives by its watch
  while it saved (150 masks of 4.6 M synapses in a scratch script). Declare 1.5 GB over the estimate.
- **A population named anywhere in a protocol is recorded in every run** (2026-12-30, S11.3): what a batch watches
  is read from the protocol's text (`referenced`), so a read under a flag that is off (`if int(LIT): read rate of
  link_on ...`) still has the area's spikes kept in the runs without the flag. Paid by a trace's reads in a file of
  their own, or by `referenced` following the flags it can evaluate.
- **`nothing_came` off `lull_due` missed acts** (2026-12-30, S11.3): read off `lull_due` (100 ms) the end of an act
  with nothing felt was missed in 6 acts of 17; it is read off `lull` for the pause's first part. The same margin
  holds for any signal taken from a stage that lasts 100 ms.
- **`arrived` is given when the body is already there** (2026-12-30, S11.3): a want of a place the body stands at ends
  as an arrival (the protocol pulses `arrived` whether or not the body moved), so the act counts as felt and neither
  the caution nor the step sees it. S12.2's agent has the same script. Paid in the world's script (no arrival without
  a move), on both.
- **A paid want repeated where it brings nothing does not always lose its weight** (2026-12-30, S11.3; S12.2's agent
  has the same lines): in four runs of `hold` at a store, 109 to 138 acts with nothing felt, the paid weight stays at
  7.0 to 7.6 mV, raised in about half the acts as much as the wear lowers it; in a fifth (seed 4) nothing raises it
  and the wear ends the run in 72 acts. Read on the signal's spikes (three lives kept cell by cell): `better` fires at
  0.85 to 1.05 Hz a cell all through the four runs, with `worth` at 145 Hz and `before` at 105, and not once in the
  fifth (`worth` at 37 Hz, `before` at 30). The run costs the need its time limit. Paid by S13's signal held shut at
  rest, once it is in the agent; a step for an act with nothing felt cannot reach a paid synapse.
- **A later writing takes cells of an older fact, and the fact can then answer the older one's** (2026-12-30, S11.3;
  the library's store, `lib/emergent/recruited_tokens`): at the end of a life of 24 needs, 124 to 209 of `link_on`'s
  800 cells hold written synapses from both relations; a fact written a second time is driven in 67 to 94 cells of
  which up to 21 are those of one fact of the showing. When 10 or more of them stand after the hop the older fact's
  store is named in 4 asks of 15, and in none of the 29 where 4 or fewer stand (three lives, 57 second hops). The
  body is then taken to a store, where the line above keeps it. The protection of a taken cell is an inhibition that
  grows when it fires in a recruitment and falls at every recruitment it is not in (`cells until used balanced`):
  not read on its weights, which the trace did not keep. Not paid; a protection that does not fall, or fewer second
  writings (the line below), would be the places to start.
- **One beat is short for a hop of a question** (2026-12-30, S11.3; the clock of beats is S03's and S09's too): a
  relation named for one beat fires for 250 ms and the tokens are emptied 285 ms after it comes; the 126 hops that
  hold light within 180 ms, and the 7 that fail by themselves were still filling when the relation went. The fact is
  then sought by trying and written again, which is where the line above starts. Paid in part in S11.3's agent on
  2026-12-31 (`NAMED = 2`, `LONGER = 1`: on eight tuning lives 9 first hops of 193 fail as it was and none of 202
  with the beat more; on report seeds 300 to 311, 28 of 291 and 7 of 300). In part: five facts of the 36 shown there
  are slow to light and still fail 1 ask in 4 with the beat more (24 of 97; 2 in 3 as it was); what makes a fact
  slow is the line below, and a third beat was not tried. Not paid where the clock came from: S12.2's, S10.4's and
  S09's agents and S03's bench name a relation for one beat still, and their reports stand as run.
- **A token stands alone on other cells than those a question lights** (2026-12-31, S11.3;
  `lib/emergent/recruited_tokens`, so S09 to S14): when a thing is first seen 66 ± 1 cells of `current` fire while the pool is open and all are
  written; its twin then lights 29 of them at an ask, 26 stand once the twin is gone, and the two sets share 15.7 ± 0.7
  cells (8 to 22; two blind draws would share 11.6). A fact told about a thing no longer looked at is written from
  the second set and driven at an ask by the first, so by their overlap: under 13 cells it fails most asks with a
  hop of one beat (60 of 82 on report seeds 305, 307 and 308) and 1 in 4 with the beat more. Read on 18 tokens and
  on three report lives kept cell by cell (`slow_facts.py` beside S11's circuit; S11's doc). Not paid in the agents.
  On a bench of its own (S15, tuning seeds) the two ways named here first do not do it: recruiting on fewer cells
  (a weaker `MIX`) shrinks the facts with the tokens and gains nothing, and the two sets cannot be made one, since
  two calls of one token share only 22 cells of 32. What is confirmed there changes no file of the library: the
  token called again by a look before its fact is told, and the fact told a second time (fresh facts at the
  library's hop +0.117 ± 0.023 on seeds 12 to 19). In the agent's showing (S15.2, sixteen tuning lives at two hops)
  it ends the failing questions for a store (0 of 972 for 40 of 928) and gains no need, so it is not taken; the
  keys' facts, which the network writes itself, are as slow as they were (136 to 159 ms).
- **A key's fact written a second time can name a store, and the need is then lost** (2026-12-30, S11.3, read
  cell by cell; counted 2026-12-31, S15.2; S11.3's agent and S14): a fact a question does not find is sought by
  trying and written again, on cells some of which an older fact of the showing holds; when ten or more of them
  stand after the second hop the answer is that fact's store. The body goes there as to a key, no key is tried,
  and the need is given up after 58 to 143 acts (met once in 8; a need where the question names nothing is met
  18 times of 19). 3 facts of 31 written a second time over every kept life of the agent, 3 of 8 with S15's
  repair of the showing (not enough to say it adds to it). Rare at the agent's hop because second writings are
  (1 in eight tuning lives, 3 in twelve report lives, 2 in S14's eight lives of 48 needs). Not repaired: a fact
  found again should be written on the cells it already holds.
- **A kind left open can hold one of its things where the network stands** (2026-12-31, S15.2; the agents'
  showing since S10.4): the kind's cells are held silent by a floor once its things are filed, and in 1 showing of
  80 (seed 17, with S15's look before each fact) they went on firing at 7 to 8 Hz, calling the first key filed into
  `current`; the three facts then told about the stores (the check `told` of S11.3 and S15.2) were written from that
  key and no key was named. Letting the kind go first (`cleared`) removes it (0 of 40). The lives are not touched
  (the showing lets the kind go before a life starts). Owed: `told` run with `cleared` wherever it is used again;
  not read: whether a kind stays lit this way after its things are asked for within a life.
- **S15.2's trace `plainly` scores nothing** (2026-12-31): its `plain` score reads what is named while the thing
  called still fills `shown`, so it always names that thing; only its `plain pool` (Hz) is a read. Left as it is
  so that the lives run with one protocol; to mend (empty `shown` before the relation is named) if used again.
- **A text made of one value keeps every population's spikes, and nothing says so** (2026-12-31, S15.2): a protocol's
  f-strings are taken as patterns of names, their values as `*` (`runner/protocol.py`, `referenced`), so a label
  written `f"{n}"` is the pattern `*` and a run on the GPU keeps the spikes of all 1100 populations of the agent
  where 272 are read. Nothing is wrong in the rows; the host's memory is: six lives grew by 0.8 GB a minute and two
  local runs were stopped by their ceiling (10 GB after 8 minutes). Mended there by `str(n)`. Owed: a line of `lint`
  when a protocol keeps every population (or leave out a pattern that is only `*`, once checked that no protocol
  written counts on it).
- **A name set from the environment is set wherever `?NAME` stands, and nothing says so** (2026-12-31, S11.3): a new
  knob named `LATE` shared its name with the weight by which the progress signal's copies follow `worth`
  (`lately.worth`, `before.lately`, 0.064 in every agent since S07), so `LATE=1` for the hop also made `better`
  silent: two lives of a repair were lives with nothing paid, seen only because the paid weights are traced. The knob
  is renamed. Not paid in the language: a lint line for a name read with two different defaults (0 and 0.064 here)
  would have said it; until then `results/scratch/s11c_tools/envnames.py FOLDER` lists a circuit's names and those
  read at more than one place (S11.3 has 88, four read twice on purpose).
- **`weights()` on the GPU finds its synapses once a question** (2026-12-30): a read of a want's weights searched
  every synapse of the copy each time (a third of a second a read, two thirds of a life's time in S11.3); the places
  are now kept by question (`_Copy._found`, `tests/test_gpu.py`). The cache is by copy and never emptied: a circuit
  whose synapses change after the build would need it cleared.
- **43 files keep `shared names`** (2026-12-24): since then the compiler refuses a name two files of a circuit define
  (`docs/netlang.md`, "One name, one file"), which paid "a circuit's name can replace a library's population in
  silence" (L118's `kept`, G03's `landing`). The circuits already written with such a clash (`idle`, `home` in
  lib/questions/held_question, `taken` in the puzzles and the gate experiments, `lost` in lib/kinds/kind_rules, ...) are kept as they were
  by that line, two of them with an effect on the circuit (the next two items). Pay off: rename when a library is
  next changed and pinned again.
- **L128's `committed : w=9` replaces lib/agent/needs_suppose's `committed : SHUT`** (found 2026-12-24 by compiling, not
  corrected): `committed_0` to `committed_3` go from a weight of 20 to 9, and the NOT they are made with from tonic 40 and
  silence 120 to 12 and 8, at which a state may get through at times. The effect on L128's results is not measured. Pay
  off: L128's own renamed, `shared names` taken out, L128 reported again (its fingerprint changes).
- **L130's `token.gone` is read by lib/agent/needs_suppose's `spent = any(slot.gone)`** (found 2026-12-24 by compiling, not
  corrected): 40 populations more reach `spent`, which so fires when a move has been made from the place where the agent stands,
  not only when a slot's step is taken. The effect on L130's results is not measured. Pay off: L130's renamed,
  `shared names` taken out, L130 reported again (its fingerprint changes).
- **A token goes on writing after its question** (`closing` holds as long as `dead`, until the question is cleared):
  a fact shown after a question with no clear in between is written on the question's first token too (traced in
  L116 and L117, whose protocols clear before `suppose`). Pay off: `closing` ended by its own write in
  `lib/questions/held_question` (another fingerprint for L80 and what pins it).
- **L119 copies L116's and L117's lines, and L118's echo; L121 copies L119's.** Pay off before a third:
  `lib/supposed` (L119's parts, `picked` left to the user).
- **The walk gives up a step as its read comes** (`lib/map/tour_walk`, found in L119). After a relation that reaches
  nothing, the ask's timer is still firing when the next relation is asked, and that one is marked tried within
  100 ms, as its read arrives; the relation given up is also asked for 100 to 150 ms more. 5 loops of 24 on L119's
  first eight seeds with the default wiring; none with `WIRING = "even"` and `ask[r] until tried[r]`. L116 to
  L118 have the default wiring and the same margin. Pay off: the timer reset between two asks and the line above
  in `lib/map/tour_walk` (other fingerprints for what pins it), the essay family wired evenly.
- **A latch cleared for 100 to 250 ms comes back**, and a slow relay fed by a latch fires at once or never (L119's
  stages, `docs/experiments/lif/15_essay/l119_lif_supposition_proposed.md`). Pay off: a `stage` statement in the
  language (latches that hand over in turn), with a clear that lasts.
- **L117 copies L116's lines**, and both L110's. Pay off: the supposed layers into a library (`lib/supposed`).
  Neither protocol is linted.
- **L120 copies L110's line**, and writes its own sequence of stages (wipe, present, launch), which any network
  that asks its own questions needs (L108 has another for its rounds). Pay off: the stages into a library
  (`lib/own_question`) once a second experiment uses them, with the dwells searched (`tune`) rather than set by
  eye. Its protocol is not linted. On report seeds 100 and 109 the needs stop being served from the middle of the
  session: not traced.
- **A library's inputs driven from inside the network take whatever rate their source has.** `start += launching`
  (a latch, 300 Hz) leaked through `home <- start & chosen[k]`, made for an input at 47 Hz, and tokens took each
  other's links (L120, traced). Pay off: lint warns when a `+=` onto an input comes from a state or a wta, or the
  library's gates on its inputs are made conjunctions that cannot leak (another fingerprint).
- **L114 copies L113's and L110's lines, and L115 copies L114's** (two agents, the same network). L115 carries two
  fixes L114 lacks (`to_note` at a veto of 500; no token notes while any other port fires), found after L114's
  report: L114 as reported cuts some notes short. Pay off: the monitor and the note into a library
  (`lib/doubt_noted`), pinned by both, and L114 run again. Neither protocol is linted.
- **An object can take two tokens at the facts** (seen in L114 on tuning seed 13 and L115 on seed 5: two tokens
  recruited in one show, the later objects shifted by one). A loss of `lib/questions/held_question_synaptic`, not traced.
- **L113's `CRITERION` was not searched** (the first value tried on the bench was kept), and its protocol is not
  linted (lint plays a protocol 1,020 times; a protocol that waits and loops on looks).
- **L110's lesion of the broadcast is missing**, and its protocol is not linted (lint plays a protocol 1,020 times).
- **`--lite` (`proto.lif.sim.lite`) is checked on a few circuits only, and misses what rates decide.** Its rules and
  constants were set on the playground, L62, L65, L66.3, L83 and L101 (2026-12-15), and L77, L93, L99, L100 compared
  on 2 to 4 seeds (`docs/tools.md`). L99 and L100 (timing by rates) are out of its reach. Floors are compared to the
  excitation in w p N, with the rate of an input (or of a gate's source) and no other, so a floor tuned against a
  population that fires slowly or fast can be wrong here. Its step's rules are written twice, in NumPy and in
  Cython (`_lite_step.pyx`), a test holding them to the same toggles: a change of a rule goes into both, and into
  `--gates` (`sim/_gates_kernel.pyx`, the same rules on the gates, held to `--lite`'s rows by `tests/test_gates.py`).
  A ring's phase lasts what its hold gives by
  a table of two points. Pay off: a row per family in a test comparing lite with the last LIF report, and the
  compiled net kept for both.
- **A strong slow timer is too fast as gates** (2026-12-18): a slow projection fires once it has gathered `CHARGE`,
  in a time against its weight that fits L65's weak timers (w 0.07, some 350 ms) but not the strong ones of the
  agent family (w 0.7 to 0.8, "some 250 to 300 ms" in LIF, some 60 here): L124 to L129 end a look before their
  protocol waits for it and lose their needs as gates. A floor of 250 ms on every timer breaks L65's and L66.3's
  walks. Pay off: a timer's time against its weight read on the GPU (a bench of `slow` at a few weights), and the
  curve put in `GateCopy`. L125 on cannot see as gates anyway (pixels are rates): a gate agent is told its kinds.
- **The reports of L85 to L92 kept no rows**, so the 15 questions lost in their main conditions are not traced. Since
  2026-12-13 `run` keeps them (`runner.rows`) and a question that ends wrong has a cause (`ending_causes` in `lib/kinds/kinds`'s
  protocol), but only L92's protocol calls it. Pay off: the library's episode calls it for all; a lost door of L92 is
  traced from its rows at its next run.
- **No way to run from a commit.** Several threads share the checkout, and a report of two to three and a half hours
  compiles files another thread may be editing. L79's ran from a copy made by hand (`git checkout-index`). Pay off: a
  `--at COMMIT` for `run` that exports the sources to a scratch folder and runs there, its commit in the table's
  header.
- **A wait on a population the circuit does not use never ends** (L87's `none_left`, read by the protocol alone), with
  no message. Pay off: an error at compile time, or the population kept because the protocol names it.
- **Every report made with a protocol that waits on the network was run with a wait that looked back too far** (fixed
  2026-12-10, `proto.lif.live`: a wait on other populations than the wait before ended at once on a signal fired
  earlier, and set the protocol's clock back). Concerned: protocols where a wait follows a wait on other populations
  (L67, L76 to L79, L81.2, L83). L81, L82.2 and L83 were run again on 2026-12-11 with L84's fixes; L67.2 was run again
  on 2026-12-12 (the walls seen); L67.1 and L76 to L79 are owed, if their numbers are to be quoted. The tour (L65, no
  wait) and L66 (one kind of wait a protocol) are not concerned.
- **Wiring drawn link by link leaves neurons that one input does not reach** (one pair of a neuron and a population
  in a million has no synapse, one in 770 has 3 or fewer of 20: L84's doc). `WIRING = "even"` in a circuit's params
  cures it for that circuit; every circuit written before keeps the drawn wiring, so that its results stand as they
  were, and holds these faults in proportion to its size. The default is not changed.

- **`weights(xs, M)` keeps its matrices in `.matrices/`** (each by the hash of its values, so that a worker process
  finds it; ignored by git, rebuilt from the `.npz` of the folder at each compile). A matrix is a `.consts` value read
  from a file of the folder by `matrix()`, so a library cannot carry one yet (L82's eye lives in the experiment).
- **Every protocol has `glyphs` (`proto.lif.perception.glyphs`) in its scope**, put there by the compiler for L82's
  images: the world's images belong with the world's other parts in the protocol, and a second kind of image would
  want a general way for a protocol to bring in a generator.
- **A store in synapses is not read by the tools that read a store of latches.** `stored_map` (the triage's decoding
  of what the tokens hold, `lib/map/tour_walk`) reads the rates of `link_k_u`; on `lib/questions/held_question_synaptic` there is
  no such population, the links are weights (`Bench.weights`, `bound_weights()` on the GPU). Pay off: a decoding
  from the weights of `port_k` onto the layers, when a walk on that library is triaged.
- **A bound synapse hears one neuron of its write signal and one of its clear** (chosen by its two ends,
  `motifs.third`), not the population: a write signal under 50 Hz in that neuron writes nothing. Sparse signals
  would need the population's rate (a trace per target on the GPU, a summed variable in Brian2).
- **`lib/questions/held_question_synaptic` keeps a population it does not use**: `idle` (a NOT per token, lib/questions/held_question's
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
  possibly in the question before. This took four attempts to get right (`docs/experiments/lif/09_map/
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
  (`lib/map/tour_walk`'s triage causes) start their locals with `_` for this reason: `start` or `goal` as a local made
  `pulse start` and `on goal[o]` NameErrors in L65's schedule. Pay off: scope the names by function (the `_Names`
  transformer per `def`).
- **The triage's map reading is set on one map.** `stored_map` (`runner.triage`) counts a stored unit lit at 30 Hz,
  half lit under 150, from L65 on `lib/map/map`, where units are under 5 Hz or over 200; it reads a link whole only if
  every unit of one identity is lit, which the circuit's decode (with its veto) need not agree with: a link of 3
  units in 5 is "half written" for the triage and taken by the walk. `walk_causes` names the walk's populations
  (`at`, `current`, `dead`, `found`, the timers): a walk with other names needs causes of its own. A cause's
  condition is evaluated after the run, from the spikes recorded: in a protocol that does not record a span (the
  tour, in L65), a cause cannot read it. Pay off: when a new map or walk is triaged.
- **A protocol's `use` is not pinned.** `lib/map/map`'s protocol uses `lib/map/tour_walk`'s (the walk's triage causes) as
  it stands: a change there reaches every protocol that uses it at once. Protocols hold functions and constants,
  not circuits, so no fingerprint changes. Pay off: pins for protocols (`use "lib/x" @ print`), with copies in
  `.pins`, if a library's protocol comes to change what is shown.
- **Expectations are checked after the run.** `expect` is not a stop: a run whose first expectation fails still runs
  to its end (seconds to minutes). Pay off, with the checkpoints planned: stop a seed at its first failure when asked
  (`--fail-fast`), which needs the check on the live runner's ticks.
- **`lint` reads one branch of a waiting protocol**, and so says little on L85 to L92: on L92 it lists 113 inputs
  never switched on and 4,576 populations that never fire, `choose`, `probe` and `roam` among the inputs, which the
  runs use. A protocol that waits on the network is read with each wait run to its end, so inputs it would turn on
  only after a population held (L67.2's `see_*`, `advance`, `seal`) count as never on, and what they open as dead. Its
  reachability is an upper bound (a population reached may stay silent). Pay off: the inputs of a recorded run
  (`rates`' events) as the start, when one is at hand.
- **A bench's inputs are steady.** The protocol drives each at one rate (a latch about 200 Hz, a detector about
  50 Hz, from L65's traces by eye), where the real population has an onset burst, a fade, and noise of its own.
  Pay off: inputs replayed from a run of the experiment (each input's rate in bins, `rates --trace`).
- **A set's knob moves every role that uses the set.** `sensitivity` moves `L53_GATE.w_hold` in every gate at once;
  a weight that matters in one gate and not in another shows as their sum. Pay off: knobs per role, generated, if a
  search ever needs them.

- **`rest` and `rouse` are placed by hand, and nothing checks them.** A protocol says when an agent is at rest
  (L102, L103; `docs/tools.md`); what is sent to an agent at rest is dropped and a read of it finds silence, with no
  warning. The run is not the one without rests to the bit (L103: one tick on one exchange in twelve seeds). Brian2
  ignores the lines. Pay off: a warning when an input is switched or a read is made on an agent at rest, and the
  rests found by the runner where a protocol's `agent` lines leave one agent idle.
- **`lint` plays the protocol 1,020 times** (20 seeds and 1,000 draws of its waits) to see which inputs it switches:
  seconds for most protocols, 86 minutes for L109, whose protocol simulates a cochlea at each round (0.1 s). Pay off:
  fewer draws when a schedule is slow, or a line that tells lint what a function returns.
## Checks owed

Brian2 checks are run only before a result is shown to a supervisor or written into the essay, and when the GPU
simulator's dynamics change (`CLAUDE.md`, `docs/tools.md`). Decided on 2026-12-05: the checks owed below are run together, when
the project is summed up and the simplified repository is made, not before. Not checked yet:

- **L66** (the first experiment run as it goes, `proto.lif.live`, on both simulators): tokens against types, and
  against no check, on about 8 report seeds (`experiments/lif/08_tokens/crosscheck.py`, which runs Brian2 first);
  step 3, curiosity against random and no known (coverage).
- **L67** (on `lib/map/map_plan` since 2026-12-06): step 1, the wave against the search alone (near, far, lost), on about 8 report seeds: `crosscheck.py
  l67_explored_map/1_wave wave search near,far,lost`. Started on 2026-12-05 and stopped (decided: no check for
  now, it is not being shown yet): 16 runs at once hold about 9 GB and would take 6 to 9 h, since a question
  simulates a wave of 15 s. Step 2 is not to be shown as it is, so no check is owed for it.
- **Bound synapses** (2026-12-08, `motifs.bind`; `lib/questions/held_question_synaptic`, L80, `bench/map_link_synapses`): the
  rule is the same on both simulators without noise (`tests/test_gpu.py`), and the GPU's dynamics changed only for
  circuits that hold such synapses, so L80 is owed a statistical check on about 8 seeds before it is shown.
- **L84** (the integrated puzzle): one tuning seed agrees (`crosscheck_seed.py`, its doc), which is not a statistical
  check. "seen" on about 8 report seeds is owed before it is shown. One run took 16 h 11 on Brian2 (6 min on the GPU)
  and holds about 1 GB with `crosscheck_seed.py`, which empties Brian2's monitor at each tick; `crosscheck.py` goes
  through `Experiment.run`, which keeps every spike recorded (28 GB when a first run was stopped), so it cannot do it as it is. Pay
  off: the emptied monitor moved into `Experiment.run`, then 8 runs at once.
- **L109** (lib/signs, `LOUDEST`): GPU only. Its cochlea is in the protocol (NumPy, sample by sample), so it is no
  part of what a check on Brian2 would check, and its protocol is L105's copied with another `heard_rates`.
- **L107 and L108** (lib/signs): GPU only. L107's protocol repeats L104's round for the single signs (a function of
  `lib/signs`'s protocol would hold it once two experiments need it) and draws the noise of the order as well. L108
  moves the noise and the ticks of L104's game into lib/signs (OWN_NOISE, OWN_TURNS); L105 to L107 are not run that
  way, and L108's paced condition has even wiring, so it is not L104's circuit to the synapse. L104 to L106 were
  checked on 2026-12-15 (below, "Paid").
- **L81 to L83 and L85 to L103**: GPU only (but for L82.1's eye, also run on Brian2). L85 to L88 hold 289,000 to
  310,000 neurons and their circuits are of L84's kind, so a run would be long (L84's took 16 h). Pay off: one or two
  of them chosen for what is shown (L92, the most complete, or L89), not all.
  L102 and L103 (325,000 neurons, two agents of L101's kind) are left owed on 2026-12-15, Mathias's choice: eight
  seeds of two conditions would take days of CPU, and `Experiment.run` keeps every spike on Brian2 (L84 above).
- **L110 to L116**: GPU only. Measured on 2026-12-16, Brian2 (Cython, one core a job) takes about 1.5 min a simulated
  second at 190,000 neurons and keeps about 2.5 GB a job (every spike, as for L84), so four jobs at once: a job of
  L116 or L117 about 2.5 h, L114 about 5 h, L115 (two agents) 5 to 9 h, L110 about 9 h, L113 about 15 h, L111 and
  L112 (320,000 to 350,000 neurons) 12 to 35 h. L117 was run (below); the others were left as too long: since
  2026-12-17 no Brian2 run expected over 5 hours is launched (`CLAUDE.md`), so L116 (about 11 h four at a time)
  would have to be cut down first. Pay off,
  besides choosing among them: the monitor emptied at each read in `Experiment.run` (L84 above), then twice or
  three times as many jobs at once.
- **Paid, 2026-12-17: L118 on Brian2**, report seeds 100 to 107, `whole` and `no chain` (`crosscheck_rows.py`,
  `results/l118_chain_token_crosscheck.txt`, 8 h 24 min four at a time): no measure differs by two standard errors;
  111 questions of 112 on Brian2 (a loop that did not end, seed 105, not traced).
- **Paid, 2026-12-17: L117 on Brian2**, report seeds 100 to 107, `whole` and `no test`
  (`results/l117_supposition_tested_crosscheck.txt`, 12 h 41 min four at a time): no measure differs by two standard
  errors; 148 questions of 148 in `whole`, the test's gain +0.58 on both.
- **Paid, 2026-12-15: L104 to L106 on Brian2**, report seeds 100 to 107, every condition (`crosscheck_rows.py`,
  `results/l10[456]_*_crosscheck.txt`): no measure differs by two standard errors. L104 and L106 give the GPU's
  rows to the round (2,400 and 960 rounds of 2,400 and 960): their circuits have no variability of their own and
  the noise that picks is the protocol's, drawn alike on both. L105, whose filter bank gives rates near the
  winner-take-all's threshold, differs on 109 rounds of 4,000 (15 runs of 40), with no effect on the means.
  So these check that the circuits compute the same on both, not that they survive neural noise.
- The GPU changes of 2026-12-04 (the spike tap; the faster neurons' kernel, b353b3d) are bit-identical on the GPU's own
  tests, so they need no check of their own.

## Repository

- **The layers under a circuit's folder still pass a few things by name** (2026-12-15, after the tidy-up that gave
  projections a `synapse` and a `role`, populations a `kind` and an owner, and moved the old motifs to
  `net_legacy.py`). What is left: `net_legacy.py` types its populations by patterns on their names (frozen with the
  experiments L22 to L61 that use it); `compiler.bench.carve` rewrites a `Net`'s private lists; a channel between
  agents finds its populations by their stem (`net.several`); a gate's hold's drive is a Brian2 expression that the
  GPU and the lint read back (`"30.0*mV"`); the first core's circuit (`circuit.describe`, L1 to L18) shares
  `circuit.py` and `Projection.connect` with the motifs, with eight ways of connecting only it uses. Pay off, if
  one of these gets in the way: `carve` as a method of `Net`; the first core in a file of its own.
- **L51b, L52 and L52b give their projections in an order that changes from run to run** (found 2026-12-15 while
  comparing fingerprints: the same projections, sorted; a set is iterated somewhere in their `build`). Their
  fingerprint therefore changes between processes, though each projection's synapses are drawn from its name.
  Pay off: sort where the set is iterated, if these experiments are run again.
- **PowerShell's `Set-Content -Encoding utf8` writes a BOM**, which the protocol's parser rejects (met twice). Pay
  off: read the text files of a circuit as `utf-8-sig`.
- **Scratch outputs.** `results/l66_tuning_scratch.txt` is overwritten by each tuning run (ignored by git, like the
  other scratch outputs named in `.gitignore`); traces are read by ad hoc
  scripts from wrapped text. Pay off: `--trace` writing JSON.
- **`experiments/lib/README.md` stops at `map_plan`**: `map_plan_shared`, `held_question`, `held_question_synaptic`,
  `puzzle`, `puzzle_synaptic` and `kinds` are described only by the generated catalogue. Pay off: a line each, with
  which one a new experiment should start from.
- **The results files of L85 to L92 have their ± garbled** (the console's encoding; the cure is in
  `docs/methodology.md`). The numbers are whole, and the docs have them.
- **L111 and L112 (2026-12-15).** `lib/kinds/surprise_write`'s `gate_episode` is `lib/kinds/rule_told`'s `episode` copied without
  its hatch, with the ticks at a door seen shut: a third episode of that world. L112 copies L98's lines for the sign
  seen and what follows what (they are also in `lib/kinds/cycle_clock`, with a clock L112 has no use for); its wipe and its
  write by what was not foretold are L111's rule written again on signs, not shared with `lib/kinds/surprise_write`. The wipe
  of a rule clears the whole second store of the kind's token (the only link there today). Neither was linted
  (`lint` plays a protocol a thousand times: L109's took 86 minutes).
- **L123 (2026-12-17) copies L118's chain, L119's and L121's stages and doubt, L120's needs and L122's ways**: a
  third copy of L119's parts. L123's network is now `lib/agent/needs_suppose` (L124 uses it); L123 itself is still its own
  copy (its `no chain` control sets a constant by the condition). Pay off: L123 on the library, its fingerprints
  checked; then the library split (`lib/supposed`, `lib/needs`, `lib/ways`).
- **Two races of the walk's controller** (`lib/map/tour_walk`, traced in L123): a relation's `tried` mark is cleared only as
  the next token comes in, so its first ask there starts 100 ms late and its timer can give it up before the link
  answers; and the clear's channel of `sel`, let go, can light again between two steps and clear the token just
  copied in. About 1 episode in 30 (some 12 steps each). Pay off: `tried` cleared by the copy's start, and `sel`
  held off by `moved`; check the tour and L66.3.
- **A `?L<nn>_NAME` hook can collide with the runner's own variables** (`L123_FULL`, set by `run --full`; also `ALL`,
  `SEEDS`, `N`, `GPU`, `ONLY`, `TRACE`). Pay off: the compiler refuses a hook of such a name.
- **L123's copy notes a second place where a link lacks** (the kind, when the walk asks `is a` on it for a moment):
  the belief is then written on the kind too. Fixed in `lib/agent/needs_suppose` (`placed`, found in L124); L123 and L124's
  own circuits predate `lib/agent/agent_looks` and are copies. Pay off: L123 on the library and reported again.
- **L125 copies lib/kinds/kinds's two parts and L84.1's eye** onto `lib/questions/held_question_synaptic`'s names (lib/kinds/kinds is built on
  `lib/puzzles/puzzle_synaptic`), and reads L82's `eye.npz` from another experiment's folder. Pay off: the eye and the kinds as
  a library on names both bases share. L124's own circuit lacks two fixes `lib/agent/agent_looks` has (the latch `at_a_loss`
  thwarting the next need; a need held off past its episode): L124 on the library, reported again.
- **L127 reads a library's name for its module's** in `any(module.name)` (refused in new files since 2026-12-24, L127 keeps it by
  `shared names`): L127's `some_left`
  reads lib/questions/held_question's `untried` and its `going` a library's `go`, so its need never yields by `helpless`
  (nothing lost there: the world always answers). L128 renames them.
  An index named `w` repeats every line with a `w=` value. L128: the 0.47 effectors above four for a use, the loss
  on seed 101 and `a look did not end` on seed 103 are not traced; its `DECIDE = 400` (the kind read longer, the
  link `is a` of one key in six was not written at 250) belongs in lib/agent/agent_sees, with L125 to L127 run again.
- L129 (walk on the map): the map is not written during the agent's own walk (false links from a token that was
  not the one before): L130 has to write them rightly. The mark of the place where it stands is at its edge on
  some seeds and has no check (seed 106 stands nowhere). The place to come back to is the token the question
  passed, at times another store (seed 107). A plan is made toward a kind before a key is supposed (6 s lost
  each time). An effector can be kept for two moves at once (seen on seed 107). Losses of seeds 103, 104, 108, 110
  not traced. L128's values (`DECIDE = 400`) copied again. The control runs every episode to its time limit
  (hours): a lost episode should end sooner.
- L130 (map found by walking): reported on 40 seeds where 12 were meant (no `L130_N`); half the needs met, 63
  of 81 lost questions untraced. The plan's stage chain needed a watchdog (`plan_stuck`): a stage latch set by a weak
  slow end; the chain itself should be made firm (and moved into lib/map/map_plan as a network-paced plan). The move
  felt is let go at `pinning`, a patch for an act's pause that was cut. A need ending on a kind still plans and
  explores toward it. Not in a library: L129 and L130 copy the same network-paced plan.
- L131 (told what it found): the turns of the exchange are the protocol's (`hear_first`, `hear_second`, `told_ink`);
  L129's whole network copied a third time (L129, L130, L131); B's losses on seeds 104 and 106 (a look that did not end)
  untraced; the read of A's key name misses on seed 103 though B heard it (the read's window). Not checked on Brian2.
- **L127's wait for the world's answer is short** (some 300 ms, the protocol answering in 100 to 200): the slow
  synapse's weight sets a delay steeply (0.7: 300 ms; 0.45: 9 s), so a longer wait needs a chain of timers. The 6
  questions lost by its control `nothing kept` (seeds 103, 107) are not traced. `lib/agent/agent_revises` is L126's net
  copied without its controls: L126 itself does not use it.
- **Two parts of L126 belong in the libraries**: `closing until unnamed` (lib/questions/held_question opens the subject's port at
  every question's end with no name given, and the token binds the link read last; L123 to L125 run with it) and "a
  need held off with nothing left to look at asks again" (lib/agent/agent_looks). Pay off: both in the libraries, L123 to L125
  reported again. A loop started again under a supposition that does not run (L126, seed 106) is not traced.
- **`x until y` ignores a value written for its edge** (`x.y : w=...` in `circuit.params`; found 2026-12-30): it takes `x.until`'s, then `x`'s, and says nothing. In S07 and S08 `better.steady : w=0.5` and `worse.steady :
  w=1` are thus run at `better.until`'s 12 and `worse.until`'s 8. Their results stand as run; S13 writes the weight on the line (`better until y : w=...`), which is obeyed. To pay: refuse such an edge, or obey it
  behind a declaration, so that the circuits already written keep their fingerprint.
- **S10.3's clocks reset by long pulses** (2026-12-29): a state kept by slow excitation comes back after a clear of 200 ms, so the protocol's `new_question` lasts 600 ms and the world's no 400 ms. A clear that held the state down until it has run out would not depend on the world's timing.
- **A library's constant takes the place of a circuit's of the same name, and nothing is said** (found 2026-12-30 building S13's agent): `SHUT = 40` in `circuit.consts` was read as `needs_suppose`'s `SHUT`, a dict, in a `w=SHUT`
  of `circuit.net`; the circuit compiled and only `lint` failed, on a type. Two populations of one name in two files are refused since 2026-12-24; constants are not. To pay: refuse it too, or let the circuit's own win.
- **A `lesion` for a condition is given by name, and a condition that no line names is not cut** (same day): S08's agent makes one cut in every condition by listing them, and a new condition escaped it in silence. To pay: a line that holds for
  every condition.
- **A constant of the emergent agents changes its kind half-way down `circuit.params`** (found 2026-12-31 writing S14.1): `HEARD` is the number 1 in `circuit.consts` and is defined again as a set of values (`HEARD = {w: 6, p: 1}`)
  further down the params of S10.1 to S10.4, S11.3, S12.2 and S14.1. A value that divides by it is right above that line and fails on a type below it. To pay: another name for the set of values, or the guard asked above for a constant defined twice.
- **S14.1 carries the conditions of the circuits it was copied from as dead branches** (2026-12-31): what S11.3 read in a condition's name (`whole`, `fee 3`, `as S12`) is written there as constants (`WHOLE`, `FEE_ON`, `AS_S12`, `STILL`,
  `COND`), and the lines of conditions that no longer exist (`led`, `acts shown`, `told`, the caution cells) are still in its `circuit.net` and protocol. Kept so that `as S11` stays S11.3's agent to the bit. To pay once S14 is reported: cut them, checking both fingerprints.
