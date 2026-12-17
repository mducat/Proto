# Benches: a library's module run alone

A folder here `use`s a library (`experiments/lib/`) as an experiment does, then keeps only some of its parts with
`only "part", ...` (`proto.lif.lang.compiler.bench`, `docs/netlang.md`). What reached those parts from the rest of the
circuit becomes inputs of the same names, which the bench's `circuit.protocol` drives at the rates the rest of the
circuit gives them: a module's contract tried clause by clause, in seconds, without the experiment around it. A bench
is not an experiment: it has no id, no doc in `docs/experiments/`, no line in the README's table; its folder's name is
the library's and the module's. Run it as any folder:

    .venv\Scripts\python -m proto.lif.lang run experiments/bench/tour_walk_selection
    .venv\Scripts\python -m proto.lif.lang rates tour_walk_selection --window 3800:4400

- `ways_taken/`: L122's part (an experiment's, copied: no library holds it yet), how two things stand as a pattern, a
  pattern no way answers taken by the first free way, the way that answers driving the library's `relation` or `say`;
  206 populations. Four tuning seeds on Brian2 (40 s a seed): 20 first examples of 20 taken by the next free way in
  82 ms, 72 later examples of 72 answered by their way in 32 ms, the library's inputs driven at 51 and 100 Hz; the
  written synapse (`L122_KNOWN`) holds from 20 to 36 mV. `docs/experiments/lif/16_relations/l122_lif_relations_unnamed.md`.
- `tour_walk_selection/`: `lib/tour_walk`'s candidates, its selection of one channel at a time (a wta) and the end of
  each channel (its effect, or its timer); 49 populations, 6 s simulated a seed. Four clauses: the ask alone; the
  answer read ending it and the clear following; the clear's timer when the agent never lets go; the goal hit, the
  stop taking over. Its control, `no competition`, cuts the wta's inhibition. 8 seeds on Brian2 (2.5 min): the
  expectations kept, intact 0.96 ± 0.02, without the competition 0.71 ± 0.00 (the ask and the clear on together,
  the clear on beside the stop). The only miss intact: the clear still at 12 to 18 Hz in the 200 ms after the stop
  takes over, on two seeds of eight.

  Its knobs (`sensitivity --knob "L61_SEL|L65_STALL|L53_WIRE.veto" --objective kept`, 12 search seeds, 25 min on
  Brian2; `results/bench_tour_walk_selection.txt`): the wta's four numbers are flat at ±20 %; the vetoes
  (`L53_WIRE.veto`) and the timers' rate (`L65_STALL`) each lose 0.10 to 0.11 at -20 %, nothing at +20 %. Together at
  -20 % they lose 0.13, less than the sum (interaction +0.07 ± 0.03): both break the same clauses.
- `tour_walk_control/`: `lib/tour_walk`'s walk without its memory (detectors, the walk's latches, the search, the
  candidates, the selection, the commands and their ends; 182 populations, 4,890 neurons), the memory played by a
  protocol that waits on the network: a move asked leads on if it is the one drawn for that token (its token reached
  and its answer turned on), the agent is let go, copied in and cleared as the channels ask, the goal hit with the
  last answer. Four walks of 1 to 4 steps a seed, about 35 s simulated, 4 min for 12 seeds on Brian2. Its control,
  `no tries kept` (`tried.write` cut): walks reached 0.19 ± 0.12 against 0.81 ± 0.19 intact (4 seeds); on the 12
  search seeds intact 0.90 ± 0.06. Sensitivity of L65's knobs (`results/bench_tour_walk_control.txt`): of the six it
  reads, `L65_ASK_STALL` (the ask's timer) is a peak, -0.31 ± 0.12 at -20 % and -0.12 ± 0.05 at +20 %;
  `L65_STEP_REC` loses 0.08 ± 0.04 at -20 %; `L65_STALL`, `L65_STEP_HOLD`, `L65_STEP_RELEASE` are flat. The pair
  of the two: no corner gains, no interaction. The walk's control is at its best as written, on a narrow ridge of
  the ask's timer.
- `tour_walk_memory/`: `lib/tour_walk` without the walk: L65's tour written, then single steps read as L62's clock
  read them (the origin by its object, one move asked), four moves on, four back and four leading nowhere a seed;
  about 15 s simulated against L65's 48, but the whole memory (198,100 neurons): GPU only, 1.3 min for 12 seeds at
  `--gpu 2`. Conditions: `no back links` (back 0.00), `no veto` (on and back 0.00). On the search seeds: on 0.98 ±
  0.02, back 0.92 ± 0.05, none 0.96 ± 0.04. Sensitivity (`results/bench_tour_walk_memory.txt`, objective
  on+back+none): `L65_VETO` (the soft veto of the address) is a peak, -0.23 ± 0.05 at -20 % and -0.15 ± 0.07 at
  +20 %; `FIX_LINK_REC` (the links' recurrence) loses 0.42 ± 0.09 at -20 %; `L65_COMING_RELAY` loses 0.10 ± 0.05 at
  -20 %; `FIX_SEEN`, `FIX_LINK_HOLD` are flat, `L65_ADDR` and `L65_BIAS` change nothing at all here (the address's
  release and the match's floor, which only an origin shared by several tokens tests). The three pairs: no corner
  gains. Not exercised by this protocol: `current` and `at` (the walk starts from `here`), the goal's hit
  (`L65_SELF`, `L65_HIT`).
- `workspace_margin/`: `lib/held_question_synaptic` cut down to where content enters it (the object held, the
  tokens matched, the one chosen; 34,120 neurons), with L113's monitor copied in. Eleven objects written, then two
  shown together as the origin, the first at 25 mV and the second at 18 to 25: what can be read of the competition
  while it settles. Four seeds on Brian2 (96 trials, 30 min with the four at once): the first's token is the one
  chosen 2 s later on 1.00 of the trials at 18 mV, 0.94 at 20, 0.75 at 21 and 22, 0.50 at 23, 0.38 at 25; the time
  two tokens are chosen at once says which (area under the curve 0.87 over all trials, 0.98 at 21 mV, 0.75 at 22,
  0.81 at 23, 0.46 at 25, where nothing can say it); the number of tokens matched, their summed rate and the wta's
  inhibition say little once the level is known. With `doubt` written after about 250 ms of clash: held on 0.41 of
  the trials, the first chosen on 0.91 of those without it and 0.44 of those with it.

## L65 calibrated part by part (2026-12-05)

L65's fifteen knobs, on the two benches above instead of L65 whole (4 h on the GPU for the 122 settings of every
number of every set): 25 min on Brian2 and 20 min on the GPU for the sensitivity, 20 min and 16 min for the pairs.
Both parts are at their best as written: no setting and no pair gains over 2 standard errors, so there was nothing to
validate on L65 whole. What it says of L65: its parts are tuned; three values sit on narrow peaks (`L65_ASK_STALL`,
`L65_VETO`) or edges (`FIX_LINK_REC`), where 20 % costs 0.1 to 0.4; L65's losses on long walks (0.65 on the report
seeds) are not explained by a value of one part taken alone; the chaining of the parts, which no bench sees, is what is left to look at.
- `map_eight_keys/`: the first bench of L68's design (`docs/design/knowledge_on_map.md`). `lib/map` without its walk,
  with eight relation keys (the four moves, `holds` and `at`, `opens` and `opened by`), thirteen tokens and identities
  of 5 units in 64. L67's tour is written, then two doors and two keys that look alike, each at its place, each key
  opening its door, by the tour's own write (a place looked at again with `back`, the thing shown with `holds`; a
  key's door shown with `back` and `opens`). Then each link is read alone by L62's clock, and chains of two links
  through a key. Conditions: `eight keys` (the library's gates per token and relation), `shared` (the links through
  `map_shared_binding`'s buses, copied here), `one key`. 1,070k neurons with both ways in the circuit (904k without
  the shared one): GPU only, one copy a batch, 80 s a job, 48 min for 12 seeds of the three conditions. On the 12
  search seeds (`results/bench_map_eight_keys.txt`): every link read at 1.00 ± 0.00 with eight keys (moves from
  stores of three links, `holds`, `at`, `opened by`, two links through a key), a relation that leads nowhere
  answered none at 0.94 ± 0.03; shared, 1.00 on single links, 0.96 ± 0.04 through a key, none 0.90 ± 0.04; one key,
  0.00 to 0.08.
- `map_shared_binding/`: the permutation of a link done once on a bus instead of once per token. Beside `lib/map`'s
  gates (a gate per token, relation and identity unit, for the link on, the link back and the read), the identity to
  store is permuted by the relation shown onto a bus every token writes from, and the store of the token chosen is
  put on a bus and read through the relation asked: (tokens + relations) x units gates instead of their product.
  Both ways are in one circuit, each cut in the other's condition, so they are compared seed by seed on the same
  tokens; the bench does not show the saving (167k neurons for the shared links at 13 tokens, 8 relations and 64
  units, against about 830k). L67's tour, then every link read alone: 452k neurons, 18 s a job. On the 12 search
  seeds (`results/bench_map_shared_binding.txt`): links on, links back and the junction's three links 1.00 ± 0.00
  both ways; a wall answered none 0.92 ± 0.03 shared against 0.97 ± 0.02 per token. Found on the first run: an
  identity bus (160 to 410 Hz) as a gate's source leaks through a hold of 30, and an OR of the relations at a weight
  of 20 fires at 104 Hz; the relation is the source of the shared permutation, as it is of the library's write.
  Not done: the shared way in the libraries (it needs a line of a library replaced, or a switch), and under a walk.
- `map_link_synapses/`: a token's links held in synapses instead of latches (`x <~ y when g`, `motifs.bind`;
  `docs/netlang.md`). `map_shared_binding`'s circuit with, beside the store of latches, two layers every token
  shares (the link on, the link back) and two ports per token; a port's synapses onto a layer start at 0 and are
  written whole while the port, the layer's unit and the token's write signal fire together. Both stores in one
  circuit, each read cut in the other's condition: compared seed by seed on the same tokens. L67's tour, then every
  link read alone; 173k neurons, about 25 s a job. On four tuning seeds (`results/bench_map_link_synapses.txt`):

  | condition | on | back | junction (three links) | a wall answered none | wrong |
  |---|---|---|---|---|---|
  | synapses | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.75 ± 0.11 | 0.06 ± 0.03 |
  | latched | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.79 ± 0.08 | 0.05 ± 0.02 |
  | one port | 0.66 ± 0.06 | 0.54 ± 0.11 | 0.25 ± 0.08 | 0.63 ± 0.12 | 0.16 ± 0.03 |
  | move shown 80 ms, synapses | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.92 ± 0.08 | 0.75 ± 0.11 | 0.06 ± 0.03 |
  | move shown 80 ms, latched | 0.03 ± 0.03 | 0.79 ± 0.04 | 0.25 ± 0.16 | 0.92 ± 0.05 | 0.07 ± 0.02 |
  | move shown 40 ms, synapses | 0.34 ± 0.03 | 0.29 ± 0.10 | 0.33 ± 0.00 | 0.79 ± 0.08 | 0.11 ± 0.03 |
  | move shown 40 ms, latched | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 |

  What it shows. The two stores read alike, the walls included (the wall read as a weak link is the code's, three
  links covering units of another identity, not the store's). A token needs a port per pattern written at one
  time: with one, the token storing its link on lights its links back on the layer the token written now writes
  from, which takes them (`one port`). A link is written faster in synapses: whole after 80 ms of the move shown,
  where the latches hold almost no link on; at 40 ms a third of the links read and more answers are wrong (0.11):
  a synapse is all or none, a link is not, and under about 80 ms it is written in part.

  A token read while another is written (`read while written`: the third place's token asked its move on all
  through the seventh place's showing; then the two tokens written meanwhile asked the move it was read by,
  `writer`, and the token read asked the move written meanwhile, `reader`; right is to answer nothing):

  | condition | writer | reader | its own links kept |
  |---|---|---|---|
  | synapses, no read during a write | 0.88 ± 0.12 | 1.00 ± 0.00 | 1.00 ± 0.00 |
  | synapses, unguarded | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
  | two factors (no write signal), no read during a write | 0.88 ± 0.12 | 1.00 ± 0.00 | 1.00 ± 0.00 |
  | two factors, unguarded | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.88 ± 0.12 |
  | latched | 0.88 ± 0.12 | 0.75 ± 0.25 | 1.00 ± 0.00 |

  Unguarded, the writers take the links of the token read with their own, every time: the layers are shared, and
  what a token recalls on them is a pattern like the one being stored. Holding a read off while any token writes
  (`reading until writing_now`) removes it. The write signal protects the token read (without it and unguarded it
  takes the link being written, every time); with the guard, the two-factor rule does as well on this test, so the
  third factor is a second protection here, not the one that carries the result.

  Found on the way (L80): with one spike of the receiving neuron enough to write, a stray spike of a layer's neuron
  while a port fired fast wrote all its synapses from that port, the neuron then fired with the port, and units
  crept in over the writes; the rule asks two spikes of each end within its window.
- `signs_noise_pick/`: `lib/signs`'s pick of a sign by the neurons' own noise (`OWN_NOISE = 1`), eight signs urged alike and a
  winner-take-all; 25 populations, 24 trials a seed. What is asked: one sign a trial, and not the same one each trial.
  Tuning seeds 0 to 3 on the GPU: a sign every trial, never a second, 6.5 � 0.3 different signs over the 24 trials, in
  350 ms; with the input to the winner-take-all doubled (`PICK_IN=8`) 180 ms and 3.75 signs.
