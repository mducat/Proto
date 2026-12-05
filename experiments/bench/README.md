# Benches: a library's module run alone

A folder here `use`s a library (`experiments/lib/`) as an experiment does, then keeps only some of its parts with
`only "part", ...` (`proto.lif.lang.compiler.bench`, `docs/netlang.md`). What reached those parts from the rest of the
circuit becomes inputs of the same names, which the bench's `circuit.protocol` drives at the rates the rest of the
circuit gives them: a module's contract tried clause by clause, in seconds, without the experiment around it. A bench
is not an experiment: it has no id, no doc in `docs/experiments/`, no line in the README's table; its folder's name is
the library's and the module's. Run it as any folder:

    .venv\Scripts\python -m proto.lif.lang run experiments/bench/tour_walk_selection
    .venv\Scripts\python -m proto.lif.lang rates tour_walk_selection --window 3800:4400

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

## L65 calibrated part by part (2026-12-05)

L65's fifteen knobs, on the two benches above instead of L65 whole (4 h on the GPU for the 122 settings of every
number of every set): 25 min on Brian2 and 20 min on the GPU for the sensitivity, 20 min and 16 min for the pairs.
Both parts are at their best as written: no setting and no pair gains over 2 standard errors, so there was nothing to
validate on L65 whole. What it says of L65: its parts are tuned; three values sit on narrow peaks (`L65_ASK_STALL`,
`L65_VETO`) or edges (`FIX_LINK_REC`), where 20 % costs 0.1 to 0.4; L65's losses on long walks (0.65 on the report
seeds) are not explained by a value of one part taken alone; the chaining of the parts, which no bench sees, is what is left to look at.
