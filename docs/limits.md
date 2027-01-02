# Limits

## How much these results show

- **They are partly built in.** These are known behaviours of recurrent networks with
  inhibition and adaptation, and the parameters were hand-tuned. Broadcast fatigue was added
  because succession failed without it, link gain was raised because recall failed, link
  depression was added because long training merged the steps of a chain, and relative successor
  drive and a higher successor gain were added because branching failed. The experiments show the
  architecture is workable and which parts it needs. They do not show that the essay's theory is
  right.
- **Goal voices are close to guaranteed.** A voice is a similarity between two patterns, on
  orthogonal concepts, so experiment 06 checks the mechanism. It doesn't show evaluation in any
  richer sense.
- **Deliberation is written by hand.** In experiment 07 the vote, the retry and the rule for moving
  trust are all coded directly, and the rule was picked because the alternatives got stuck. So it
  shows the parts can work together, not that reasoning emerges from them. In the worlds the same is
  true of forgetting a missing path or resource, voting against danger, stopping a plan at its verdict,
  not judging the state a plan starts from, and clearing the recorder after a thought. Only when to start
  deliberating (a gate, L16) and which need a plan serves (needs competing, then exciting goal units, L17
  and L18) have moved into the spiking network.
- **The worlds are easy and the agent was tuned to them.** Any pathfinding algorithm solves both
  worlds in a few lines, and a random walk does well in the small one. Success in experiments 08 to 10
  shows that the mechanisms hold up in a task, not that the architecture is better. Each rule for
  experiment 10 was found by tracing a failure on the tuning seeds, and three runs on other seeds were
  used to find more, so only the last run (seeds 600 to 619) is on unseen agents. Trust moved to other
  units in experiment 07 (`plan_trust`) and doesn't in the worlds, so that rule isn't settled.
- **Two of five changes in experiment 10 aren't solved.** A moved resource kills every agent,
  deliberating or not, and with danger 1 agent in 20 survives a life.
- **The spiking core is tuned circuit by circuit.** Each LIF experiment's weights were picked on a few
  seeds and checked on seeds 1000 to 1019. L04's onset transients are an order of magnitude larger than
  the gap between rest and threshold. Saturating recurrence (L05) brings rates down to about 30 Hz and
  the transients down by three, but loses selection; restoring it (L06) brings rates back to about
  43 Hz. So far low rates and competition pull against each other, and each new mechanism has needed
  the end cells or the saturation tuned again. Steps that follow without a pause are never learned.
  Binding (L07) needed a ceiling on input through associations, and a bound state fires near 230 Hz,
  so the low rates of L05 hold only for single assemblies. A pair presented one after the other
  never binds, because the onset transient that lets inputs interrupt a held state displaces it.
  One learning rate can't serve both chains learned in one or two trials and a memory of how often a
  path was taken (L09): branching uses an STDP six times slower, which learns chains only from 10
  trials.
  The spiking agent (L11) needs several reading rules written by hand, found on 8 agents, and reaches
  the resource less often than the rate model's (0.66 against 0.85 to 0.90). Its first test run fell
  from 0.75 on the tuning agents to 0.42, which is why it was run again on new seeds after a change.
  Over a life (L12) it lives less long than an agent that never decides (0.76 against 0.87 of the
  life at 30 s), because in the hub world a walk finds a resource faster than a decision does. L13 repeats this on
  new seeds (0.82 against 0.92), and finds the form of blame, which decided experiment 09, makes no
  measurable difference to it. L11 to L13 read routes against the world's true paths, which the agent
  shouldn't know; L14 reads them from the learned map, and L11 to L13 have not been rerun that way.
  In the larger world (L14) a decision reaches the resource in 0.49 of cases against the rate model's
  0.95, long plans wander at branches, deliberating doesn't outlive wandering (0.56 against 0.62), and
  a moved resource stays unsolved.
- **Senses, the residual, residual plasticity, specialisation, attention and roles are tested in probes
  only.** Experiments 12 to 14 and 16 to 18 run
  them on two to six objects or concepts, nearly orthogonal, with little noise, so seeds hardly change
  the outcome. The agents of experiments 08 to 10 still use one input channel and the gate. The floor
  of the residual (0.7), the trace of surprise (100 steps) and the plasticity gain (10) were set by
  probing, on 3 to 4 seeds.
- **The key world is tested with walks, not with the agent** (experiment 15). The deliberating agent
  can't use a key: it has no goal that serves another goal.
- **Alternation is too regular.** Real perceptual rivalry has variable durations.
- **From L66 on the spiking results are the GPU simulator's.** On Brian2 only L82's eye (its 40 report seeds), one
  tuning seed of L84 and L104 to L106 (report seeds 100 to 107, seed by seed) have been run since, and all agree; and one
  report seed of L75, where 11 outcomes of 12 agree and one question is lost on Brian2 only (its loop did not end, not traced). A statistical check is owed for every result shown
  (`docs/tech_debt.md`). L85 to L109 are short reports, on twelve report seeds each, where one seed lost moves a rate
  by 0.08.
- **S01's operators emerge from one set of weights, but not their choice.** One column is an AND, a gate, a latch or a
  timer according to a drive the protocol gives, right within about 10 % for the AND and the timer. In S02 the column
  learns it, but the situation is still named by the protocol, each context has a group of cells wired to it, and the
  life is arranged so that each situation shows what its operator is for. Four benches in turn on one column, learning off, are not four columns at work together.
- **S03's tokens find their own cells, not their own moments.** The protocol says what is new, when to write and which
  relation to follow. The store answers wrongly where it should stay silent (0.11 of the relations that lead nowhere, at 13
  tokens) and degrades past 18 things and 18 facts for 800 cells an area. Its excitability
  rule does no better than cells drawn by lot (worse at 24 and 36 things, better only at 48), and sets dealt without
  replacement hold 48 at 0.97: the loss with load is the recruitment's, and the rule spreads use less evenly than it could.
- **The decoder reads two shapes of memory** (`docs/design/decoder.md`): S03's written synapses, whole up to 18 things and with 0.34 to 0.51 of false
  links at 36 to 48, and L62's state. Neither is a general reader, and what a link means is not read.
- **S06's choices are paid by more than the rise of the worth**: its signal also fires, up to 255 Hz, in a situation worth much where nothing changes. The counts stand (none learned with the reward withheld); a stronger hold cures the signal on S07's bench and is not yet run on S06's tasks.
- **S07 keeps its order through one more rule, tested over 48 needs.** With the marks of S06, 2 lives of 12 then 4 of 12 lose the learned order again: a want never chosen fires about two spikes a cell in the race that chooses, 200 ms before the reward, and is paid with the right one, until its lead is gone. A mark that needs a burst of the wanting cell (`GO_BURST` 5) stops it: 0 of 12 on the seeds of the 4 (p = 0.09 alone, 0.02 with the lives run before). Longer lives are not run, and why a rival is already high when the order is learned (4.2 to 4.8 mV in 6 lives of 12) is not traced.
- **S07's signal of a rise stands on narrow values, in the first report too.** It is a threshold on a difference that does not cancel the level of the worth: held a little too much it misses the small rises of the first steps, too little and it pays standing still where a situation is worth much. For `BEFORE` that leaves some 5 % each way (11.5 to 12.5). On the bench 8 of the signal's 36 moves of 20 % or less lose both lives, none of the choice's 22. The agent's own lives say the same (seeds 12 to 15): at 13.2 no life of 4 learns in 16 needs; at 10.8 all do, and 5 needs of 192 are lost standing still at the store. A sturdier signal is not built. Whether the order is kept over 48 needs with the signal's other values moved, and whether a signal under 7 Hz writes in an act that changes nothing (seen once, S08's seed 17), is not read: the bench run was stopped on 2026-12-28 (S07's doc, "Not run").
- **S07's signal pays any change of situation once situations are worth much**, forward or not: the old and the new one drive the worth together for some 70 ms (S08's doc, last sections; read on the bench). The order is learned before that and kept because no wrong act is made; the counts stand. S06's repair, which silences the signal while a situation is new, covers only the first part of the overlap, and S06's own circuit is not read for it.
- **S07 learns an order, not its situations.** The four situations, the four acts and the moment to choose are wired; the order never changes in a life; the agent's life is not checked on Brian2 (over 5 h). The right want leads least at the store (3.2 ± 0.5 mV against 5.7 to 7.2 elsewhere), for a reason not known. The reward alone was tuned on the bench with eight settings: its 6 lives of 12 are those of that tuning.
- **S08's order is kept over 48 needs, with slips** (8 lives of 8, validation seeds): 7 needs of 260 took more than 4 acts, in 2 lives; none of 278 with S07's written situations on the same seeds. A slip can write itself into a unit's wants and come back, paid each time (seed 19, five times), or lock a whole need (seed 17: 69 useless acts in a row, then the order again).
- **In the agents of S07 and S08 the situation just left can still answer when a choice is made**, with situations found or written alike: 8 choices of 5,466 and 5 of 4,625 (validation and report, 20 lives each). The act is then most often useless; one led back from the store and was paid as progress, one was right and rewarded. In lives of 48 needs (found situations) it cost one need whole. Why the handover fails is not traced.
- **S09's recruited store, in the errand, has facts that are right at times** (bench, report on 12 seeds). 0.96 ± 0.01 of 982 places named right; 30 questions name nothing (an act lost, asked again) and 6 name
  the other key, in three lives of 12, a need lost each time. The question's steps are paced by the protocol, and S05's plans are not in the agent: the errand's world has no map to cross.
- **S09's store writes a fact on the cells of another fact of the same relation, and then answers the other's** (step 2). In the report (seeds 164 to 175) 3 lives of 12, 116 places of 1,185; traced to when the relation reaches the store through its relay, and with the links held down until the pool opens, 1 life of 12 on the same seeds (19 places of 976) and none on four new seeds. In the corrected circuit's report (seeds 180 to 191) 2 places of 955 and no life. Not gone: the pool's exclusion of used cells depends on a timing.
- **S03's link areas hold one fact for two inputs, not several** (S10, tuning seeds). Facts with the same two inputs (three things told to be of one kind, asked backwards) share their link cells, and the same one is recalled each time; marking it takes the others with it (10 kinds of 16). S10 gives a kind's things an area of their own.
- **S10's mark is in one agent, with one mark and three keys** (four steps, each reported on 12 seeds, 2026-12-30). Step 4 puts the trial into S09's errand (needs, body, learned order of acts): the keys of 33 stores of 36 found, 10 lives of 12 ending with the order learned; one life meets no need (seed 246, the store names a thing before any fact is written and one key is then proposed at every ask: untraced), and a key found is sought again once in two lives. A thing met is taken for a known one sharing a feature if its look comes before it is taken as new (margin under 50 ms; the showing opens the pool 100 ms early, a step of the protocol). The needs are slow (180 s, against S09's 90) so that a life outlasts the search. In step 3 the first report missed two bars (20 stores of 24: a signal of the showing came late); the second, after the repair, passed them (23 of 24). Kinds covered fall to 17 of 24 at five things a kind; no Brian2; the other marks (doubt, looked at) are still the wired agent's; in steps 1 and 2 the protocol paces the proposal, and the kinds' area must be cleared when a thing is met and before the world answers, or the no lands on another thing.
- **S11's learned moment to choose is a bench of two options** (reported on 40 seeds, 2026-12-30): in the agent the same caution, put on the choice of a want, buys nothing (six tuning lives: choices slower, no fewer acts), and the agent's choices are still opened by wired clocks; no Brian2. Where caution settles is set by one value (the cost of a mark against the payment of an error), not shown to be the best for the reward; cheap time (a fifth of that cost) settles where a fifth of the trials end with no choice. No slowing after an error. Not compared with a choice at a fixed time.
- **S11's step for an act with nothing felt, and the hop's beat more, are reported on twelve lives, not checked on Brian2** (report seeds 300 to 311, 2026-12-31). The step is a fixed value (3 mV), not searched with `tune`; it sits on synapses of its own because a synapse takes one punisher. It saves acts, not needs: half the acts of the hand with nothing felt (0.49 ± 0.03 over a life) and 224 ± 47 s of a life of 1,195, but the order is known at the same need (13.1 ± 0.8 against 12.9 ± 0.6). The beat more a hop (one value read off three lives, not searched; 0.26 s more a question for a key) does not end the failures of a fact that is slow to light: five facts of the 36 shown (three lives of twelve) fail in 1 ask of 4 with it (24 of 97; 2 of 3 with the hop as it was, and those three lives then meet 44 needs of 72), by a cause traced and not repaired in the agents (on a bench of its own a repair is confirmed, S15, below): a thing's token left alone keeps 8 to 22 of the 30 cells a question lights, a fact told then is written from those alone, and the beat more only moves the edge (from about 510 to about 470 mV reaching a cell of the fact in a hop's first 100 ms; four of the five facts stand on it, the fifth is not explained). The agent as reported loses 12 needs of 288: 7 given up at their time limit in the first three needs, 2 to a slow fact, 3 where an act or the pause after it does not end within the protocol's wait (not traced; 4 needs of 960 with the step, none of 480 without). Two faults traced cell by cell on three tuning lives, the agent's own with the step or without and S12.2's agent's too, are not repaired, and came in none of the 36 report lives, so how often they come is not known: a store is named in place of the key when cells of an older fact, taken by a later writing, stand after the hop (4 of the 15 asks where 10 or more stand, none of the 29 where 4 or fewer do; 124 to 209 of the area's 800 cells hold written synapses from both relations at a life's end); a want is repeated to the need's time limit when the signal that pays fires all through the run (4 runs of 5; S13's subject).
- **S13's repaired signal misreads some changes of two senses, as a loss and then a progress, whatever they lead to** (found on 2026-12-31 in the errand of eight acts; Brian2, 4 seeds, the circuit led through its errand with every situation worth the same). Where the two senses change some 10 ms apart and the pattern they make in between is known, that pattern can get into the register for an instant and put out the others: no situation is held for 35 to 75 ms (12 takes of 40, none of 80 walks, which change one sense), `worse` fires at 88 Hz, then `better` at 114. In the lives of eight acts some one in five of those takes; what it writes on the wants is not shown. The signal's reports (four acts, the agent) do not meet the case. Two repairs were tried on the led circuit and are in no life: a faster closure takes the false pay away and leaves a quarter of the loss; a register written more slowly leaves 1 hole of 12 and triples the small pay of a walk (2.0 to 6.5 Hz).
- **The one agent of every learned piece (S14) is reported on twelve lives of 48 needs, not on Brian2** (2027-01-01: the order held at the end in 11 lives of 12, 47.1 ± 0.2 needs met; the figures that follow are the tuning lives'). Its signal is S08's, which pays any change of situation once situations are worth much: its worths end at their cap and say nothing of the errand (0 lives of 8 in order). S13's repaired signal is an option beside it, not the agent's: it makes the worths rise along the errand (8 lives of 8) but brings the order 6.2 ± 1.0 needs later, and as wired here a key refused takes 5.1 ± 0.7 mV of 6 from the want to use at the store, so that a need with two keys refused cost one life of 8 its order (on the report two late refusals under S13's signal cost the order once and nothing once, and four under S08's cost 8 to 13 acts and nothing after; S13's signal meets 1.4 ± 0.6 fewer needs of 48). The two signals' lives part before the first reward in 4 pairs of 12, by a path not traced. Its lesions (`unpaid`, `no step`, `forgiven`) are not run. Nothing in the agent reads the worths.
- **The agent that finds its own senses (S14, step 2) is read on eight tuning lives, not reported, not on Brian2** (2027-01-01). Two useless senses still cost it 133 ± 23 acts, most of them in the first eight needs. A key's fact sometimes gives no answer when asked (4 questions in 384 needs led to a second writing), and one of the four was then written on new cells. What a sense given up would cost if the world changed is S19's question, not seen here.
- **The slow facts' repair holds for the stores' facts and gains no need in the agent** (S15, 2026-12-31; tuning seeds only, searched on 0 to 11 and confirmed once on 12 to 19; no report seed, not on Brian2). In S11.3's agent on eight tuning lives at two hops it does what the bench says (no question for a store fails, 0 of 972 for 40 of 928; a store's fact lights 66 to 78 ms sooner in every life) and no more needs are met (-0.25 ± 0.80 and -0.38 ± 0.38): the needs an agent loses after its third go to a key's fact written a second time by the network that then names a store (7 of the 8 lost with the repair), which no repair of the showing reaches. It is not taken into S14. It asks the world to show a thing again: once before a fact is told from its token, and once more to tell the fact a second time. A token the network recruits with nothing shown again has no such repair, and a fact met once has no second telling. What it leaves: two calls of one token share 22 cells of 32, so recall keeps a spread from call to call and a hop of 100 ms works for 0.31 ± 0.06 of the facts at best; the store's load is unchanged (all questions 0.95, 0.88 and 0.73 at 12, 24 and 36 things; where nothing is known it stays silent 0.94, 0.72 and 0.47 of the time). Telling a fact twice without the look answers more often where nothing is known (-0.062 ± 0.019 over the loads). Later facts fell on the confirmation's seeds (-0.057 ± 0.023) and not on the search's (+0.020 ± 0.018): not settled. A weaker fixed favour (one library value for four areas) repairs nothing and has a cliff two steps under its safe value, where nothing is recruited.
- **S12's learned acts** (bench reported on 40 seeds, in the agent on 12 seeds never read, 2026-12-30; no Brian2): the world answers each move at once and with no error, and the body feels which movement it made (`felt_right`, `felt_other` are given by the world). An effector already refused is tried again 0.58 times a wish while nothing is known (no mark of what was tried, as S10's). In the agent the acts are found in the first three needs, when more than half of the wants taken bring nothing anyway: what finding them costs is not separated from that (the order of acts is learned 0.94 ± 0.92 needs later than with the acts shown). The second pool added to keep two things from standing together (`one_stands`) is not shown to be a repair: on the unread seeds the lives without it meet as many needs (268 of 288 against 263), since a store's place is less surely written with it (5 of 72 not named over both sets of seeds, against 1 of 72); 2 lives of 12 lose 12 and 4 needs to a store that stays silent.
- **A relation's only fact answers for things that have none when one input passes the link's floor** (S10.3). With the relations sent by relays of 20 neurons at twice the weight (S09's way), a relation alone lit the single fact written and another store named its key; at S03's weights it does not (on relays of 20 neurons still: the 40 written in its values are not taken by such a gate, found on 2026-12-30). S09 has the fault too, hidden in its report because every thing asked there has a fact (checked on 2026-12-30, tuning seeds 0 to 19, GPU): with one fact of each relation, a thing that has none is given it in 160 questions of 160. At S03's weights none is, but the store then names nothing in 45 of 240 questions about facts it holds, where it is right in 240 of 240 as reported. A variant (`3_silent`: the relation at half, the token's line onto a link at twice) does both for the errand's questions, but then a thing alone lights its own fact: asked for a relation it lacks it gives another fact 8 times in 10 (tuning seeds). Raising the floor with both lines does not mend it. No repair stands: at S10's values the store is right on 0.93 ± 0.02 of what a store of six facts holds and silent on 0.97 ± 0.01 of what its things lack.
- **S08 finds its situations but not which senses matter** (bench, tuning seeds, not a report). A unit answers to a whole pattern, so each value of a useless sense is learned again: some 2.3 needs a pattern. With two useless senses 2 lives of 4 end with the order in 96 needs, and all four keep an act that only draws a useless sense again, which 192 needs do not wear out either (about one a need in 8 lives of 8, while the other errors all but end): once situations are worth much, any change of situation is paid, whatever the new one is worth, since the old and the new drive the worth together for some 70 ms. *Corrected on 2026-12-31:* that false pay is not what makes the act last: it is locked in some 3 situations a life by the pay of the right act that follows it, and stays with S13's signal, which takes the false pay away. In the agent, which has no useless sense, S13's signal saves no act and learns the order 3.8 ± 0.9 needs later (8 tuning lives); on the bench 4.6 ± 0.8 needs later and 147 ± 21 more acts a life (12 report seeds, GPU, Brian2 owed). So its step in the agent is given which senses to hear.
- **S17's pools that each miss one sense make siblings share what they learn, and are not kept** (bench with two useless senses, tuning seeds 0 to 3, 96 needs, GPU only, 2026-12-31). Alone they teach a place its neighbour's act: 75.2 ± 3.3 needs met of 96 for 90.0 ± 1.1 as written, lost at the store empty-handed, whose own way out is never learned. With S11's fixed step for an act with nothing felt the order first holds from need 37 to 58 in 4 lives of 4, earlier than with either piece on every seed; but a useless act that is felt (`back` at the store with everything) still holds 5 situations, and one seed does worse than with the step alone: by the comparison written before the rows, the step alone is kept (8 lives: 95.5 ± 0.3 needs met in 1,006 ± 38 acts, for 88.4 ± 1.1 in 2,007 ± 72 as written; the order at the end in 4 of 8). What the pools ask for is wired (one for each sense, 89,100 neurons for 28,740), and one sense left out joins no siblings that differ by two. Not run: both pieces unpaid, seeds 4 to 7.
- **S18's rule finds which senses its acts need, and what an act gives up it gives up for good** (bench with two useless senses, tuning seeds 0 to 7, 96 needs, GPU only, 2026-12-31). It asks nothing of the reward: a sense that changes nothing of what the acts bring but much of what is worth doing (one order for one goal, another for another) would be made deaf, and so would one that begins to matter later (sketch: 24 acts a need there, 5 at the best). In 2 lives of 8 the act that the reward pays never finds out that the side of the light does not matter, since the body goes back and forth until the light is on the side it knows (step 2 undoes it: an act is pushed where one sense only has changed since it worked; 8 lives of 8, of 48 to 60 needs, tuning seeds). In 2 others, in the circuit as first written, one mistaken need takes for good demands that `take` and `use` need: the pause that ends an act came before the body had set off (3 needs of 768; seen on spikes: the world had read the want 200 ms late), the network chose again on the way and took the arrival for the success of that other act. No sense went unheard, as two acts ask for each. Since then the body's setting off calls that pause back (`patient`): none in eight lives. Each choice takes 0.08 s more there, as it waits for the senses to be compared. In the report (seeds 324 to 335, 2027-01-01) the rule slipped for good in one life of 54: `go` goes on asking for the side although it works with both; and in the world with no useless sense one life of 6 never holds the order, one unit standing for two places (both seen on spikes: the end of an act undone by the first spikes of its next stage, repaired since by one relay in the circuits to come; and a unit written just as the body left). What is given: that the senses come as five separate things, the three feelings of success (arrived, holds, need met), the rule. The world of S13's bench adds a fault: after a need given up the body stays where it is while its senses are cleared.
- **S19's rule brings back a sense that begins to matter, not every change** (reported on seeds 340 to 351, GPU only, 2027-01-02). What one act needs, all acts hear: when `use` asks for the light again, the other acts' situations split too, the first act of a need falls to chance and is learned again, and in 7 lives of 12 the order comes back with a detour of about an act a need. In 1 life of 12 it is lost for good: one unit stands for the store with the light on either side, so that hearing the light does not help there. A change that makes the world looser goes unnoticed, since nothing fails. An act that fails by chance would bring senses back for nothing (one false alarm costs some three needs).
- **A new situation finds its cells only while few are free** (S08's race, in every circuit that recruits its units; 2027-01-01). All the free units push one brake, which holds the crowd at the same total: alone in numpy, one is ahead after 0.34 s with 16 units and 1.0 s with 64, in 2 races of 12 within 2.5 s with 96, never with 160. S18's first lives with four useless sides learned nothing for that reason. With each unit's push set by their number past 64 (S18's bench) a unit is found in 1.1 s with 96 and with 160, on spikes, and the four lives with four sides learn the order. What stays: that push bears a fifth more or less, no better, and two units sometimes win together once few are left (the situation then waits for its next visit). S08 to S17 and the one agent have 16 or 40 units.
- **S06 does not show that a sequence needs a learned value.** The reward alone, with marks set for the length (15 s, twice the cost), learns twelve choices too (tuning seeds). What failed at twelve is S04's
  rule with S04's values.
- **S06 learns twelve choices in a row where the situations are given**, one act leads on in each and the others only lose time: no dead end, no
  loop, no situation that looks like another. The protocol shows the situation, says when a choice is wanted and when the episode ends. The network ends knowing that a place is good and not how far it is. In L69's circuit the rule's first version
  is not reliable: 10 lives of 16 lose the useless step (S04.5's punishment: 13 of 16), 2 learn the wrong order, and the values are not the benches' (steps 3 to 10 times smaller).
- **S05 plans reliably two steps away, not further.** Its wave lights the places in the order of their distance to three steps, then
  together (97, 93 and 84 ms at 3, 4 and 5 steps), so the marks left at four steps are no better than with no wave. Slowing the wave (90 settings) or giving it a rhythm (100)
  did not lengthen this reach, and why the order ends there is not known. Far goals are
  reached 0.50 ± 0.09 against 0.88 ± 0.07 wired. The mode, its duration and the pace of the walk are given.
- **S04 learns one choice, not a control.** The situations, the two channels and what is left to do are given; 5 % of the
  decision's synapses are learned. A useless step that precedes a success is paid with it, so the learned loop asks again in
  vain before it climbs (0.9 s more a level), and gives up less well where nothing is to be found (0.75 against 1.00:
  two equal weights that block each other). Making each choice pay for its wait removes the step in 7 lives of 12 only, twice the
  life does not help, the reverse order then becomes hard to learn, and a
  reward given whatever the answer does nearly as well (5 of 12). Punishing at once a choice that changes nothing removes it in 13 lives of 16 on
  tuning seeds, at a size that is hard to set: too strong, it weakens good choices as well. A reward unrelated to the answer also fixes an order, at random.
- **Nothing here measures experience.** These are functional markers only (§9.3, §9.4).

## Known problems

1. **The gate is looser than "only selected content".** It opens plasticity for every active
   unit during a state, not just the coalition. Staggered binding depends on this, since B is
   not in the coalition when its first links form. A coalition-only gate would make a first
   binding impossible as things stand, because B can only join through links it doesn't have.
   Concepts taking turns under sustained input do slowly over-bind (experiment 02). Residual plasticity
   (experiment 14) removes the gate and both of these problems in probes, but is not the default.
2. **Habit alone is deterministic, and strong habits block deliberation.** A system always takes
   the same path for a given training history, and noise doesn't turn this into a distribution
   (experiment 05). That may be acceptable, if choice is to come from reasoning in sequence. But from
   5:1 a rejected habit leaves no plan at all (experiment 07), and the steering range of successor
   gain is narrow.
3. **Bound states don't let go under sustained input.** A trained pair holds one state for all
   3000 steps, where an untrained pair gives 13 states. Excitation grows with assembly size and
   adaptation doesn't keep up. Under residual plasticity a pair taking turns never binds, so it isn't
   pinned (experiment 14); a pair bound on purpose still would be. After a brief cue they do end, and can be one step of a chain.
4. **Successor links are unlearned only by a rule written by hand.** They have no decay or
   depression. The shared budget shifts them, and an agent erases a path it found missing
   (`Mesh.forget_successors`, experiment 10). Unlearning of symmetric links exists but has no
   experiment yet.
5. **Link depression has an unexplained side effect.** At low strengths, simultaneous input forms
   stronger links than before it was added (at strength 1.0: 0.40 against 0.04, both at the old
   successor gain of 1.5, and 0.68 at the current gain of 2.0).
6. **Goals can't judge a step toward them.** A voice only says that the held state resembles the
   goal, so a goal is silent until a plan has reached it. "Does this advance me?" (§4) would need
   value to travel back along successor links. "Too much X, too little Y" isn't represented either.
7. **Deliberation isn't part of the dynamics.** A loop outside the system re-presents the query, lets
   activity settle, and applies the vote. In the spiking agent a gate fed by the needs can now start a
   deliberation (L16), and with a group per need it matches the hand rule within noise, but the agent still reads the gate
   by a rate threshold. Needs weight the goals inside the network too (L17), after competing in a
   winner-take-all (L18): accepted plans then serve the strongest need as by hand, but fewer
   deliberations accept a plan (0.79 against 0.91), and near ties go to the strongest need where the
   hand rule lets both pass. Rejection also moves trust to every other unit, with no
   notion of which alternative is relevant. An undecided system has no way to stop by itself.
8. **The first acceptable plan wins.** Plans are never compared, so the order set by habit decides
   between plans that both pass.
9. **Blame is a rule picked by comparison.** Blaming only what follows the last open branch is the
   default in the worlds because it did best in experiment 09, not because anything in the system
   locates what went wrong.
10. **Thinking has no sense of its own cost.** A failing deliberation runs its full 6 attempts even
    when a need is about to be fatal. A decision takes thousands of steps, so when a need is fatal
    within 10000 steps deliberating does no better than wandering (experiments 08 to 10). Pausing
    after a decision that led nowhere makes no difference (experiment 10).
11. **Perceiving, recalling and remembering a thought are switched by hand.** Successor drive is
    turned off outside deliberation by the code, not by any mechanism, and the recorder is cleared
    after a decision so that a thought isn't learned as leading to the next place perceived. Under
    residual plasticity a thought leaves no successor link without clearing the recorder (experiment
    14, in a probe); the switch of successor drive remains.
12. **No directed search.** An agent that finds a resource gone forgets it, but can only find the new
    place by wandering, which takes longer than a need allows (experiment 10).
13. **Wandering ignores danger.** Plans avoid it, but the agent wanders into it about 3 times per
    life, and 19 of 20 agents in a world with danger die (experiment 10).
14. **A decision ignores distance and the other need.** It serves the strongest need by the first plan
    that passes. An agent can eat and then have to cross the whole world for water with thirst already
    high, which is how one tuning agent dies whether or not its plans stop at their verdict.
15. **The membrane potential of the spiking agent has no lower bound.** Synapses are current-based
    (`synapses="current"`), so inhibition adds up without a reversal potential, and adaptation (7 mV per
    spike in the agent) is subtracted without limit too. In the two recorded lives of the viewer, one neuron
    per assembly reaches -237 mV (hub, seed 1100) and -853 mV (branching, seed 1400), and adaptation reaches
    118 and 127 mV, against a resting potential of -70 mV. A strongly inhibited neuron has far to climb
    before it can fire again. Most of the depth comes from inhibition. L15 tried conductance synapses and
    bounded adaptation without tuning again: the potential stays above about -100 mV, but the agent stops
    working (0.02 of decisions reach the resource against 0.78). So whether unbounded potentials harm
    plans is still untested, and bounding them would take a new tuning of the weights.
16. **One object, one group per sense, and nothing merges groups.** From two senses each object gets
    about one group per sense, and noise splits it further (experiment 12). The essay's hub unit
    linked to one unit per sense (§5.2) isn't built. Drift at every step moves a unit to the last
    observation, which splits noisy objects more than no drift at all.
17. **The thresholds of allocation and of surprise are fixed.** The novelty threshold fails at noise 1
    (every observation allocates, experiment 12), and the floor below which a residual resets nothing
    is set to what noise leaves at noise 0.5 (experiment 13). Both should follow how large residuals
    usually are.
18. **Specialisation is tested on one sense, and a subcategory doesn't know its parent.** Experiment 16
    uses one sense and low noise; with two, residuals between senses could be taken for kinds. A
    subcategory is recorded in `Mesh.parent` but has no link to it, so the mesh can't use the hierarchy.
    On objects with no kinds 0.41 spurious groups per object remain, residuals of noise that happened to
    persist. The rule that a residual in nearly every presentation is the group's own error was added
    after the first seeds showed it.
19. **Attention is tested in tasks built for each source, and its residual is pre-attentive.** Each task
    of experiment 17 isolates one source on 3 regions, with settings found on 3 to 4 seeds. A region's
    residual is taken against the unit that matches it best, not against the active units, a choice the
    essay leaves open. Attention moves by discrete fixations, and its weights are separate from the
    weights of trust, so the shared variable of §3 is not tested. Under restricted views, plain
    allocation makes parts as well as the residual does.
20. **Roles are given by conventions, and each design lacks half of composition.** In experiment 18 the
    direction of scan, the areas of input and the routing of the first object seen to the first area are
    given by hand. The order design can't be asked what acts on an object; the areas design splits an
    object into one group per area, with nothing linking them, so facts don't chain. The world has one
    relation, two roles and six facts in a cycle, each object the source of one fact. Two parameters were
    changed for it (`successor_lr` 0.15, `successor_repeats` off): at the default rate, under residual
    plasticity, successor links stop growing before they can be recalled.
21. **A hierarchy binds or moves on, not both.** In experiment 19 nodes over the facts make them
    answerable both ways, and concepts over the copies make them chain, but with both the chain is lost: by
    place a completed fact holds recall, by time recall moves on without forming states; with inhibition by area the chain returns by time and the nodes
    no longer complete a fact. The identity pathway (its own input module and inhibition, one object at
    a time, silent in perception), the node's gain in thought and the conjunction rule are given by hand,
    found on 1 to 4 seeds. Three objects at once are not held by perception, so a relation as a third
    role is untested.
22. **The chain still rests on the order of perception.** In experiment 20, a fact shown at once held
    recall (chain 0.00). In experiment 21, seen through two fixations scanned from the left, it chains
    (1.00), but scanned from anywhere successor links are learned both ways and the chain is lost (0.00):
    the direction of the chain comes from the order of fixations, given by hand (`scan_origin`), not from
    the roles. A recall area whose links follow the roles adds nothing, as built: it can't drive the
    content. What counts as content for coherence and how hard concepts compete are hand choices.
23. **Nothing plans yet, and shared content captures recall.** In experiment 22 a grid's transitions are
    each bound by a node, but recall from a place and a move reaches the right place only 0.46 of the time:
    moves shared by several transitions make hubs, and the stream falls into the same state from most
    cues. Plans read from the stream reach the goal less often than random walks, and holding the goal as
    trust (a lower inhibitory weight) doesn't steer them. A goal acting on what is recalled, and a cue that
    keeps recall out of hubs, are not built. A position register made of a held drive (experiment 23)
    doesn't hold against the copies recall brings up, and doesn't help.
24. **The motifs are wired by hand and tested alone.** In experiments L19 and L20 an AND, a latch, a
    selector and a gated register work in the spiking core, each with its lesions, but their weights were
    found by hand, their inputs are steady, and they run without background activity or other motifs
    around them. Nothing is learned. The selector doesn't break ties, and the version that does keeps its
    first choice: no setting tested both chooses and follows. Composed into a position register (L21), a
    step is right 0.93 of the time: an AND leaves its band of selectivity when the rates of a composition
    rise, and the composition is fragile to the random connections. Its phases are a clock given from
    outside. Gates by disinhibition instead of ANDs (L22) don't leak, and lift the steps to 0.94 (against 0.88 without the clear), but
    6 % of the steps stay wrong for reasons not traced, the weights still depend on the seeds, and each gate
    needs a population and a tonic drive of its own. A chooser of the move built from these motifs (L23)
    reaches a goal on a grid of 3 by 3, given the value of each place or building it from the goal; but
    the built field drops geometrically, and the weights of the composition had to be raised so that
    strong values near the goal didn't push the gates out of their band. A wave from the goal that sets
    pointers (L24) guides it around walls on a grid of 5 by 5, but its places latch at about 300 Hz, a
    second goal can't be set since clearing fails, and its settings sit between failures found in probes.
    The register's transitions can be learned by exploring (L25, 0.96 of steps right), but the place reached
    is shown to the network while it learns, a node waits for each pair in advance, the clock gates the
    plasticity, and the gates had to read the places through depressing synapses so that a place didn't
    learn to feed itself. The planner's wave links can be learned in the same exploration (L26), but only
    0.70 of walks then reach the goal (1.00 wired): a random exploration of 400 moves leaves pairs never
    met, and a walk that needs one doesn't move; a few places also hold pointers that don't lead closer.
    A fact can be held as roles (L27): a register per role, written while the role's cue is on and read by
    a question, tells "A acts on B" from "B acts on A". But it holds one fact at a time, the cues that
    say which role an object fills are given from outside, and a question can ask for a role but not for
    the role of an object. Several facts can be kept in synapses (L28): two associations, learned in one
    presentation, recall the patient of an agent and the agent of a patient; but there is one relation and
    no relation in the binding, how many facts fit isn't measured, a recall isn't fed back to chain facts,
    and the read gates had to be raised so that the object asked about didn't answer itself. Recalls can be
    chained (L29): an answer kept in a result register, copied into a role and asked about again, answers
    questions no single fact settles; but which question to ask at each step, where to put the answer and the
    clock are given from outside, as the moves were in L21, and nothing stops a chain or checks its answer. Facts
    of several relations can be bound (L30): a unit per pair (relation, object), from which the associations
    learn, recalls each fact by its relation; but the units grow as relations times objects, the relation is
    given by a cue, and the conjunctions had to relay through depressing synapses so that an item just
    written didn't teach across relations. Chains cross relations (L31): the relation is cleared and changed
    between steps while the object stays in its role. The program can be held and run by the network (L32):
    loaded once into slots, stepped through by a pointer, the slot pointed at driving the commands, and the
    chain stopped when no answer comes; but the program is loaded from outside slot by slot, it has three
    slots and no branching, and its settings were tuned on probes (the halt as a latch, the program registers'
    hold and clear). The clock can be the network's (L33): a ring of phases, each ended by its own depressing
    synapses, the pulses read from them; but its cycle is L32's, written as the phases' holds, it runs on
    after the chain stops, its pulses had to be shaped toward the square ones L32 was tuned on (slow synapses,
    an edge, a cap) with one of L32's weights changed, and chains are right less often than on the outside
    clock (0.87 to 0.98 against 0.97 to 1.00), mostly stopped early by a detector of silence. The units of
    the binding can be recruited by use instead of wired for every pair (L34): a pool, a residual that
    recruits a free unit, two latches; 0.94 units per pair against 1.56, but facts are recalled at 0.81 to
    0.86 against 1.00, a pair stored twice takes a second unit, recruitment is cued from outside in two
    phases, nothing frees a unit. In the chains (L35) the control holds, but steps right at 0.70 compound to
    chains of 0.28 to 0.70 against 0.97 to 0.99. That was the commitment set while recruiting (L36): committed
    only while bound, cued by `bind`, each fact takes one unit and chains are right at 0.82 to 0.99; but a fact
    stored twice spreads its relearning through the associations, and both phases are cued from outside.
    With learning that needs a high rate and a detector of a pair known (L37), a fact met twice consolidates
    instead (later steps 0.85 against 0.79 stored once), though a repeat still takes a second unit about one
    time in ten. The network can find which relation links two objects by trying each (L38: 0.95, never a
    wrong one), and a path of two steps by trying the four programs of two relations (L39: 0.86, never a wrong
    program); but the search is exhaustive over a list fixed by the wiring, in a fixed order, with one question
    form, on a clock and a loading from outside. On recruited units (L40) the search finds 0.75 of the paths
    against 0.86 on the conjunctions: a step on a recruited unit is a little less sure, and a search, like a
    chain, multiplies its steps. Ordered by what was learned (L41: the facts also teach L26's wave, and a goal
    sets pointers the first try follows), 0.99 of the paths are found in 1.08 tries, on the conjunctions,
    with a comparator and a pointer wired for every pair. On recruited units (L42), each unit learns its
    comparator's links in three times of binding cued from outside: 0.79 of the paths in 1.46 tries, and the
    guided try writes a wrong program 19 times in 292: the first step's relation, still held, drives B's unit
    for it at the second step. Emptied before B is copied (L43), 0.85 of the paths in 1.20 tries and 9 wrong
    guided tries; 32 linked questions of 292 still ended on nothing. With the patient's role emptied before
    each step and the goal and origin registers held more strongly (L44), 0.94 of the paths, 5 wrong guided
    tries, and 11 linked questions end on nothing; on 8 seeds of Brian2 L44 finds as many as on the GPU, but L43
    finds more there (0.90 against 0.83), so the gain is smaller (+0.022 ± 0.042 against +0.099 ± 0.041). With each step's unit amplified in the programs (L45), the weak
    answers there grow, and the paths found rise by 0.019 ± 0.009 against the lesion, on 40 seeds (as much on
    8 seeds of Brian2 as on the GPU: +0.037 ± 0.023 against +0.033 ± 0.017) (by 0.082 ±
    0.022 without the teacher, where the guided try then adds speed but no paths); the clock
    stopping before the programs is not traced. A circuit's draws alone move the paths found by about as much (L45:
    the lesion, functionally L44, finds 0.92 against 0.94), so a change is judged against its own lesion. Run unchanged on seeds never used for tuning (L46), the circuit
    finds as many paths (0.95), as many with three relations, and 0.93 with nine objects; but a path of three
    steps or another question form cannot be asked of it, since both are wired (L50 repeats one step in place of the
    programs: paths of three steps are found at 0.63 ± 0.05, but paths of two at 0.80 against 0.94, since the step
    alone has no fallback and no way back, and each step adds a chance of a wrong relation, 0.16 over three). Scaled one at a time (L47), six
    of the eight settings set by hand hold over ±20 %, but the registers' self-excitation only from −5 % to +10 %
    (0.14 of the paths lost at ×0.9) and the clock gates from −10 %: the registers hold near their floor. A register held
    in facilitating synapses and read by pulses (L48, alone) holds from ×0.75 to ×1.25 and fails gradually, silent
    between pulses, but holds less surely at its best (0.82 to 0.95 of the seeds against 1.00) and needs 1.4 s to
    write over an item. In L45's circuit (L49) such registers find 0.88 of the paths against L45's 0.95 (on 8 seeds of Brian2 they cost more than on the GPU: −0.083 ± 0.031 against −0.016 ± 0.010, L45 itself the same on both), and hold with their self-excitation at ×0.75 (0.93 against 0.94 on 20 seeds) but lose 0.18 at ×1.25: the fragile side moves from too weak to too strong, and writing the question takes 1.4 s against 200 ms. Control by selection (L51a, a bench of one relation) runs a walk with no times given and stops on
    its own, as surely as the clock (0.99 and 0.99) and faster (1.2 s against 2.0), but after four rounds of wires set by hand
    against leaks at onset bursts, and on a bench with none of L46's failures. On L50's step itself (L51b) it finds as
    many paths as L50's clock (paired by seed −0.016 ± 0.020, +0.002 ± 0.019 and +0.053 ± 0.057 on as tuned, mirror and
    three steps), loops less (0.01 against 0.07 to 0.10), but is not faster (1.8 s on two steps), needed eleven rounds
    of wires against leaks of L45's registers, ends one command (clear_res) on a time since L45's result reads the
    facts with no ask and is never seen empty, and loses a few walks at the goal, where a hit read before the ask makes
    L42's `found` flicker and reset `run`. Storing a fact with its three times cued by the same loop (L52a) gets 0.95
    of the facts' links right against L42's given times 0.99 (paired −0.037 ± 0.011), with fewer crossed links, but
    its binds still end on timers set by hand, the learning switch stays outside (one context through a fact), the
    order of the times is wired, 13 facts of 480 are neither stored nor given up in their window, and its checks so
    seldom fail that what rehearsal buys is not measured (its count is noisy). Walked after such a storage (L52b, through the suite), L51b's questions find fewer
    paths than after the given times (paired against L51b −0.074, −0.151 and −0.189 on as tuned, mirror and three
    steps), with twice the wrong answers and more extra pointers, though the map is intact: the learning switch on
    through each fact's window is held in check only by silencing the other units, and `bind` is driven at its own
    weight, both set by hand. Traced on the tuning seeds: the readouts leak (units answering a second object) on 0.073
    of the facts against 0.026 with the given times, as the selection lights a second fresh latch with the first, or
    60 to 75 ms after it while `store` runs on (13 times in 192 facts, never with the given times); neither shutting
    the recruitment after the recruit nor a stronger hold-off brought it down. L42 to L46 take an explore mode and the wave's time from outside, and leave ties at
    the origin to the relation register.
25. **Unity is kept by the coherence measure, and attention's two effects are not one.** With the shared inhibition
    cut (experiment 24) the mesh runs two independent streams, but the one workspace records neither, since two
    unrelated concepts at once don't reach ignition. A workspace per half (experiment 26) records both, each stream
    through its own concepts and held longer by its own broadcast, but each half's content is its own by
    construction (no links between the halves), and where the workspaces sit is given. The strength of inhibition
    shortens states without loosening the associations that follow (experiment 25), against §6.3's prediction;
    adaptation does both.
26. **Tokens are tested on a chain whose order the modules already have.** In L53 four identical modules hold a
    sequence as tokens linked in a direction and play a repeated object as well as none (0.91 against 0.94, paired
    −0.037 ± 0.028), where a chain of types fails at every repeat. But the modules are recruited in a fixed order,
    so the links coincide with it: a wired handover from one module to the next would do as well, and the links are
    tested only against competition. A unit is current once (its timer holds through the run), the dwell is set by
    hand and varies with the current unit's rate (the failures, 0.07, are runs cut short), each module has its own
    item populations wired to the inputs, and the times of presentation and recall come from outside. Facts held as tokens (L54) run L50's step on its clock as well as a chain of types with labels (three
    steps 0.97 against 0.98), but the facts are consistent, so nothing there needs tokens: the case where the same
    object and relation lead elsewhere by episode or structure is not tested, the tokens take 34k neurons against
    14k, and they answer 4 % of the questions with no fact (types 1 %), not traced. The wired links do not scale: a
    latch, a setter and a handover gate per ordered pair of modules and relation, K² × R of each (with 8 modules and 2
    relations, 112 link latches and about 220 handover gates, most of the 34k neurons), so 64 modules would take about
    8,000 link latches. Pointers (each module holding the code of the next module's identity, about K log K × R) and
    distributed codes in a shared space are planned (roadmap item 7, L60 and L61). Pointers (L60) hold L55's path as
    surely as the wires (four steps 0.98 against 0.97) at 13k neurons against 21k, growing as K log K (counted, not
    built: 215k against 1.5M at 64 modules); but a module's identity is a fixed binary code wired to two shared
    buses, one pointer is read at a time, and the step is on the clock. With objects as patterns of 3 units out of 8
    inside the modules (L61, 11 objects), the path is walked at 0.87 to 0.95 against 0.98 to 1.00 with localist
    modules, failing by silence rather than error (wrong 0.01); but the codes are chosen (overlap at most two), the
    clean-up memory that reads the answer is localist, and the relations are still one set of pointers each. Bound
    by permutation into one store per module (L62), a relation leading nowhere gets no answer (1.00; with one key,
    0.14 and wrong 0.31), but the path is walked less surely (0.74 at three and four steps), the permutations are
    wired and chosen, each module stores one link, and silent holding latches need a hand-set floor of inhibition.
    Two links superposed in one store (L63) are both read (0.90 and 0.93) only with a soft veto at the decode (5 mV;
    L62's 30 mV rejects them, 2 mV lets a wrong relation through): a trade set by hand, measured for two links only. Driven by the loop of selection (L64), the walk on bound links does
    as well as L62's clock on the same circuit at one and two steps (0.92 and 0.80) and answers none where a relation leads
    nowhere (1.00), but loses 0.13 and 0.18 at three and four steps, stopping one step early on some seeds (wrong 0.06):
    the count of steps is still the weak point. Four relations (L65a, the moves of a grid) need identities of 3 units in 24
    for a search to find four keys (none in 12 to 22); with them a wrong relation is answered none (0.97, 1.00), but the
    superposed reads lose a little (0.85, 0.82), and with the best keys in 12 units a wrong relation passes (none 0.73). A tour of a grid written as tokens with links both ways
    (L65), walked by a search of the moves, reaches goals before a look-alike at 0.69 but past it at 0.25 only (types 0.06):
    long walks fail by searching too long or going back, the report seeds lose about 0.2 against the eight tuning seeds, and
    leaks inherited from L62's writing (`taken` at 200 to 280 Hz while the gap is shut, `recruited` from `shown` at 14 to
    19 Hz) leave occasional self-links and extra links. Carried out in a world (L66), the walk ends on the goal's place as often as on tokens
    (0.70, 0.22), and a mismatch between the place seen and the token reached stops half the failed walks before the look-alike and a third past it (`lost`),
    but the world's answer comes 100 to 200 ms after the move (the time a hold takes to be read) and must be compared while
    the token reached is still read; nothing repairs the map once lost. (On `lib/map/map`, where a stored unit is whole or
    not written, the same tour and walk reach 0.96 and 0.92 past the look-alike, 0.94 and 0.91 in the world, on 40 report seeds:
    one run each on the GPU, from copies of the folders, values set by hand on the tuning seeds and not searched.) Exploring by curiosity (L66, step 3) covers a torus of nine
    places better than a random walk (0.89 against 0.77 in 12 moves), with the simplest policy (the first move not made from here, one move
    ahead), no walls; a place not found again leaves the agent's mark on the wrong token. Knowledge placed on that map (L68.1: two doors, two keys that look alike, eight relations) is read across
    links of both kinds at 0.89 through a key and 0.93 over three links, and "go to what opens this door" succeeds at 0.88 near and 0.75 far, but the
    protocol names the relation of each step, the two links that give the goal miss one time in ten, nothing was searched, and the objects were all seen in tuning. Types (L69): a fact stored on a type is read for an individual at 0.91, and the climb is the search's own, but it costs about 1.1 s a level,
    the protocol still gives the relation and allows the climb, and a type holds no link to its individuals. A question of two or three relations held in slots is followed by the network to its answer 0.82 to 0.93 of the time (L70); the order of its relations is taken from the telling itself, a word filed into the first slot not yet full (L71: 0.85 to 0.93, the same two words in the other order giving the other answer); the answer reached is stored as a link under a name and asked in one step afterwards (L72: 0.85), and with lib/map/map's decoding a token holds three links, a fourth making all of them unreadable (0.33); a decoding by a count reads the fourth (0.85) and costs the climbs (0.78 against 0.88), while the links kept in two stores by the relation read it with the climbs kept (L74: 0.90, 445k neurons against 314k; three links a store is the limit, six a token); in one network and one session (L75, on a library whose read of a store no longer leaks) every kind of question is right 0.93 to 0.97, in 900, 1660 and 2451 ms for one to three relations, a name 2239 ms computed and 944 ms retrieved, with no effect of a token's load on the time of a read, where people slow down; a name defined once as two relations is applied to individuals it was never told for (L73: 0.85 and 0.88), computed the first time (2.2 s) and retrieved the second (1.0 s); one name, one definition, with nothing named from
    outside once it is told, but each relation is told with its place, and the same relation cannot come twice in a row. A thing's kind is deduced from its traits and `is a` written by the network (L81: inherited facts 1.00, as told), but the traits are given, localist and exact, the match is whole or nothing (no nearest kind, no kind learned from several examples), the look is paced by the protocol, and in the puzzle it shortens the search (3.98 attempts against 5.83, every episode solved either way since L84's fixes). A rule on kinds is written by the network after one or two successes (L83: DOOR `opened by` KEY, read after the second door on 0.95 ± 0.03 of 40 seeds, never with the write lesioned; the next door then opened in three attempts on 0.95 ± 0.03, against 0.03 ± 0.02), but the world is built so that the rule is true, a counter-example can only add to a rule (L86, item 27) and a rule is never taken back, the count is a latch on the opener's kind (one success or two, set by hand), and the ticks after a success are the protocol's; the episodes its first report lost in every condition were the base's (the runner, the wiring, three timings: L84), and are gone (0.97 ± 0.02 of each solved); eighteen tokens are more than the identity code holds far apart (two identities fitted to this experiment's links). A puzzle is solved from a goal and a rule told once (L76: 0.81; two doors deep, L77: 0.75 on twenty seeds), but the world's part is a rule of a few lines in the protocol, the pace of an attempt is the protocol's, the world shows what bars the way, the network keeps one goal and one barring token and no list (it goes back to the first door to find again what it lacks; L78 keeps the barring tokens and the last one met, 0.95 on the same twenty seeds in five attempts, a list of two with no order beyond the last), and one puzzle in five is lost in a wave or a walk. A token's links, latches until here, are held in synapses in L80 (the same 217 of 220 questions on twenty tuning seeds, 174k neurons against 421k): under a puzzle in L79.synaptic on report seeds (level with the latches: 0.85 to 0.90 of the episodes solved against 0.75 to 0.95, the questions sooner, `not known` said on 0.90 to 0.97 of the questions with no fact against 1.00), not on Brian2. What opens a door can be found by trying instead of being shown (L79: 0.95 ± 0.05 with three keys in the attempts of a search with no repeat, the fact written used in three attempts on 0.84 ± 0.09 of the second episodes), but the agent is shown where the keys are and that they can be taken, tries them in the order seen, and trusts the world's `opened`. A plan made before the walk (L67: a wave from the goal's
    token sets a pointer per token) reaches goals at two moves at most at 0.96 and further ones at 0.84 on a map written by a tour, against 0.62 and 0.64
    for the search alone, but the wave is paced by the protocol and takes 15 s of simulated time, one far walk in six stops short after a complete
    plan, and the map had to be made readable first (identities of 5 units in 48 for a token with three links, stores whole or not written), by values set on
    a few tuning seeds and not searched. On a map the agent explored itself behind walls the chain
    reaches 0.88 ± 0.04 near and 0.80 ± 0.05 far, curiosity covering 0.97 of the places against 0.66 for a random walk
    (L67.2 since 2026-12-12; 0.49 and 0.46 before, the walls' input being too weak, so that walled moves were asked and
    chosen); over the search alone the plan's gain is established near (+0.34 ± 0.07) and not far (+0.12 ± 0.07,
    p = 0.067), and the goals still lost are not traced. No look-alike places, nine places, nothing checked on Brian2. With the relation of each step
    chosen on the loop (L58), a relation that leads nowhere is answered none (0.82, against 0.06 without the choice),
    but knowing which step the walk is at is fragile: two and four steps 0.82 and 0.54, the walk stopping a step early
    or late, after seven fixes against leaks into the slots of the question. Freed once its question is answered (L59),
    a structure leaves its modules to the next with nothing given from outside but the question's context (S3 in them
    0.95, S2 kept 0.99), but which structure a question is about is given, and each structure is asked once.
    Where an object comes back with the same relation out of it (L55, X r1 A r2 B r3 A r2 C), a step from the token
    reached follows the path (0.99 and 0.97 at the two visits of A) where types (0.50, 0.03) and a step by content
    (0.58, 0.25) cannot; but its first step is found by content from an object held once, the path is one structure in
    one presentation. On 8 report seeds L53 to L55's gains are the same on Brian2 as on the GPU within their errors
    (L53's tokens a little lower there, 0.81 against 0.91 on the repeats). Driven by L51a's loop instead of the clock
    (L56), the token walk finds goals two and four steps away at 0.97 and 0.93 along the path (0.98 followed), but it
    takes any link out of the current token rather than a relation asked, needed five fixes against leaks (drives
    turned down, self-excitation added to two registers, gates turned round, latches reset by levels), and a walk to
    a goal off the path goes on past the path's end, though it never stops on a wrong answer. Freed and reused
    (L57), modules hold a path whose links jump over another structure's modules as surely as one written in order
    (four steps 0.99, L55 0.97), so the links no longer coincide with the order of filling; but freeing is commanded
    from outside by context, the step is on the clock, and the lesion without wiping the items fails as the one
    without freeing (its modules are taken again), so it does not show what a stale item would do to a new token.
27. **Rules with connectives and a world found by walking are shown in worlds arranged for them.** L85 to L92 (a rule
    with an "and", an "or", a "not", the three together; the things, then the map, found by walking) rest on twelve
    report seeds each, on the GPU only, with kinds given by their traits, not by the eye.
    - *Arranged by the world*: the order in which things are seen (the card before the key in L88, or nothing would be
      learnt; in L89 the badge before the key and the card, and the magnet before all, since the first thing refused
      is the first put down); a card (L88) and a magnet (L89) put in the agent's hand; one connective an episode; the
      thing that opened the first door taken away in L87 and L90 to L92.
    - *Wired, not chosen*: each failure leads to its connective. A kind that cannot be had leads to the alternative; a
      door shut to all the rule names leads to the search again, and what is then in hand is added to the rule (L86);
      nothing left to try leads to putting things down, and what was put down is blamed (L88, L89). The order is
      fixed, and no case here needs the network to choose what a failure means.
    - *What a rule cannot do*: lose a kind. One that is wrong rather than short would end naming both kinds, and a
      thing of a kind in hand by chance at the opening enters the rule (L85's intersection over two openings would
      leave it out; it is not combined with L86 to L89, nor put to the test, the coin being of no kind). There is one
      alternative and one prohibition, common to the whole rule, and the two keys they are written under were picked
      by hand against the identities. L111 answers both in a world of one door and one kind a rule: a thing in hand
      at a predicted opening stays out of the rule, and a rule that predicts wrongly is wiped whole and found again
      (twelve report seeds). It is all or none (a rule right most of the time is lost at its first failure), it does
      not tell a rule that is short (L86) from one that is wrong, and it was not run with a chain of rules.
    - *Eighteen tokens, three links a store*: the identity code is full, so L89's world was cut to seven places and
      two doors, and its three links had to be split between two stores (with the three in one, the rule was no longer
      read).
    - *Still the protocol's or the world's*: the ticks after an opening; the word that a thing is gone; the walls, and
      what is at a place, given while the agent stands there; in L91 the length of the exploration; in L92 when a door
      not known is to be looked for, and when what was lacking is met.
    - *The search of the world is simple*: a thing is seen only where the agent stops, not on a place it passes; a
      place is recognised by its content, so two that look alike would be merged; a place stood on counts as seen for
      good; the place gone back to is the first written with a move left, not the nearest.
    - *Losses*: the full circuits lost 6 doors of 360 (one in L87, two in L89, two in L91, one in L92), and 15 of the
      2,515 questions judged failed, the doors among them; none is traced, the reports having kept their means only.
      On tuning seeds one loss is: on a place that holds three links a walled move is read as a link, and the walk
      sets off through the wall (L68.1, L90 to L92); the walls are seen while exploring but not kept by the token.
28. **Rules chained, applied to what was never seen, and foreseen: two rules deep, in L93's one world.** L93 to L95
    (twelve report seeds each, GPU, none checked on Brian2): two rules found by trying and chained (L93, 35 episodes
    of 36), a rule reaching a key and a gate never seen (L94, 36 of 36, the new key fetched first in 23 of 24), and
    the chain unrolled from the goal once each door has shut the way (L95, 36 of 36, four walks for six).
    - *The chain is two rules deep*, the two doors of two kinds with one instance each, and eighteen tokens are the
      ceiling (item 27).
    - *Foresight is a memory of one trial, by place*: a door is expected where it shut the way once, whether or not it
      is shut now; nothing is checked against what is seen, and a door that opened the first time it was met is not
      expected. The plan is not held as a whole: the order comes from the list of what bars the way, filled before
      the walk.
    - *A kind is all or none*: a thing that lacks one trait of a key is never tried as a key (L94); a graded
      generalisation is not there.
    - *Still the protocol's*: the ticks after an opening and of an expectation, that a door keeps what opened it, the
      new things shown between episodes.
    - *A rule with a variable (L96) ties by sameness only*, on any shared trait, as one bit on the kind; a world
      where the colour does not matter was not run. Its report solves 36 episodes of 36; on one seed of twelve
      the gate of the colour never seen was not sorted as a GATE, and its keys were tried in the order shown.
    - *A world at its own pace (L99) is followed by one period*, learned from one interval, never corrected; the
      clock drifts up to 75 ms a period. *Leaving in time (L100)* supposes moves of one length, shorter than a sign by
      2 s at least, learned from one move; the walk is the shortest, never weighed against the time it arrives, and
      nothing is corrected on the way.
    - *A rule told (L101) is one sentence of one form* (a name, `opened by`, a name), on kinds already known, and is
      believed: a wrong one, or one that goes against a rule found by trying, was not tried.
    - *A rule said (L102) is in a vocabulary given to both agents*, a population a word, the turns and a word's time
      set by the protocol; each agent has a world of its own. In L103 (knowledge split in two) the roles are fixed
      (one asks, the other answers) and a place told is not kept. *Signs agreed (L104 to L106)* are one population
      each, made one at a time (no combination, no order); the variability that picks a sign or a guess where nothing
      is written is drawn by the protocol, one draw a round; nothing agreed is ever unlearnt. L105's ear front (the
      filters) is computed in the protocol, not in neurons, and fails between 10 and 0 dB of white noise; L109's is
      neurons that spike (resonators and fibres), simulated beside the network with one rate a band crossing over, and
      fails between 0 and -10 dB; L106's pointing is never wrong.
      *Signs in an order (L107)* are two signs for two roles, every scene of that form: the order has two values, the
      protocol marks the time of each word, the single signs are agreed first, and no word stands for the relation.
      *With nobody pacing (L108)* the noise and the turns of L104's game are the circuits' own, but the world still
      judges and tells of a success, who speaks is who is shown the object, and L105 to L107 keep the protocol's noise and ticks.
    - *A world that moves (L98) moves at the agent's pace*: the sign moves on at each move and each tick waited,
      and a generation of the plan's wave is one move, so the plan can clock the model; the model is not checked
      against what is found, and only the time of arrival is foreseen (not a thing crossing the path).
    - *Losses*: two questions of 1,225 in the full circuits, both on seed 108 (a walk that did not stop on a token
      in L93; two things fetched before the key at L94's gate never seen); located, not traced.
    - *The workspace's markers in the network that reasons (L110)* are measured where an object enters a question,
      on L80's circuit only: a threshold of access and a choice of one token, with their lesions. Two objects held
      at once give, at equal strength, a third token never shown about half the time (the features are held as one
      pattern, with nothing saying which belong together); two questions at once cannot be asked (one set of
      slots); the broadcast is not lesioned; a write goes before a read and delays the question by up to 400 ms,
      the opposite order to the human refractory period. One question of 24 with nothing shown lost, not traced.
    - *Confidence (L113)* is a monitor of one contest, the choice of a token for two objects shown together: it
      reads how long two tokens were chosen at once, not what they are. It predicts the answer mostly as the
      strengths do (area 0.80 over all levels, 0.64 within the middle ones) and the wager gains only where the
      second object is 3 to 5 mV under the first; within 2 mV nothing. Two values are used by the network (doubt or
      not); a wrong token chosen with no contest gives no doubt. The protocol offers, clears and shows again;
      looking again at the same scene brings no established gain. One question of one relation, not a walk or a
      puzzle. One criterion, not searched.
    - *A chain kept under a token (L118)* is a flat list of at most three relations, with no thing, branch or
      condition in it; kept and called when the protocol says so, the sign shown before the thing. Nothing is asked
      about a chain (which sign holds it, how sure it is), none is cleared or said to another agent.
    - *Suppositions (L116, L117, L119)* are one at a time and one level deep. In L116 and L117 they are started and
      proposed by the protocol (`suppose`, the key to try, the outcome, the moment to judge); in L119 the network
      proposes them, but only the individuals of the kind a question's first step ends on, in the order learned;
      in L121 the least doubted first, on four wired levels a token (not a supposition) holds, with two candidates; the question, the outcome in view and the first start are still the protocol's.
      The network's own part is to list, write apart, read together, compare, drop and go on. A supposition cannot go
      against a believed link of the same token and relation (both are read at once): the answer it replaces here is
      inherited. One that stands is never written as a belief. On one report seed of twelve a supposed link is not
      read (located, not traced), and a right supposition is then refuted.
    - *Needs that compete (L120)*: which thing meets a need and the question a need asks are wired, for three
      needs and one question of two relations; the levels and the signal that a need is met are the protocol's
      (a body), and the act is the token a question ends on, read by the protocol (no key fetched, no motor gate).
      A question that ends wrong is not asked again, and goals do not vote on a plan (essay §4): the need in
      control drives the workspace, the others wait. On two report seeds of twelve the needs stop being served
      from the middle of the session (29 of the 35 trials lost; located, not traced). The stages' values were set
      by eye on one tuning seed.
    - *Doubt as a token (L114, L115)* is written on the tokens chosen when the doubt arises, not on the thing shown
      or asked about: where the scene ended on a look-alike the thing is wagered on later and the look-alike
      declined (declined 0.65 ± 0.11 of the things doubted, 0.13 of the others; gain +0.10 ± 0.05, two standard
      errors; the first eight tuning seeds said 0.95 and +0.16). One doubt, never graded, counted nor taken back;
      the object that stands for doubt is given. Said to another agent it is passed whole (1.00 against 0.00) with
      the speaker's misplaced notes, and the listener's gain is not established (+0.09 ± 0.09); the protocol leads
      the talk.
    - *Relations not named (L122)*: the network finds how many relations there are and which examples go together
      (132 questions of 132, as with the relations named), on evidence that is the world's: a ring of direction
      cells and cells for `is a`, two relations far apart on them by construction, every first example a clean
      one. A key keeps its first example and never moves: a pattern 45 degrees off is that relation 0.25 ± 0.13
      of the time, a new one 0.25 ± 0.13. The converse of a relation is not known, nor what a relation lets
      infer (the climb by `is a` is asked by its word); four things, two kinds, seven keys.
