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
