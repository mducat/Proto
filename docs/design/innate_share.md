# The innate share

Defined 2026-12-26, at Mathias's request. It replaces the "share of designed synapses" that `emergent_circuits.md` asked for
without defining it. One command gives every number here, with no run: `python -m proto.lif.lang innate`
(`src/proto/lif/lang/experiments/innate.py`).

## Definition

**The innate share of a circuit is the share of its synapses whose weight the designer set and no rule ever changes.**

- **Innate**: a weight that stays as written. Synapses that depress or facilitate are innate too: their fatigue passes and
  the weight is what it was.
- **Plastic**: a rule can write the weight while the network lives. Three kinds, counted apart because they do not say the
  same thing:
  - `bind`: written whole, in one go, on a write signal. These hold **contents**: facts, things, places, situations.
  - `balance`: inhibition that settles until its target fires at a given rate.
  - `reward`: changed by a reward or by a change in worth. These hold **choices** and what a situation is worth.

**Scope.** The count covers the whole circuit. Where a wired circuit answers the same task, two more numbers go with it: the
wired circuit's own innate share, and that of the **part under test**, the projections (by name) that the wired circuit
does not have. Left out: S01's motifs by hand and the probe of S03 and S05, which nothing in the network hears.

## The numbers

Each experiment's main condition. S08 is in development: its line is of 2026-12-26 and will change.

| Circuit | Synapses | Innate | `bind` | `balance` | `reward` | Wired counterpart, its innate share | Part under test: synapses, innate |
|---|---:|---:|---:|---:|---:|---|---|
| S01, one column | 11,000 | **85.5 %** | | 1,600 | | | |
| S02, tone learned | 22,200 | **74.8 %** | | 5,600 | | | |
| S03.2, recruited tokens, L68's questions | 4,596,520 | **21.5 %** | 3,542,400 | 64,000 | | L68, 100 % | the whole |
| S04.1, one decision, alone | 23,400 | **89.7 %** | | | 2,400 | | |
| S04.2, the same in L69's circuit | 5,906,400 | **99.96 %** | | | 2,400 | L69, 100 % | 25,000, 90.4 % |
| S05.2, plan from learned links | 10,467,800 | **17.4 %** | 8,478,880 | 172,160 | | L67.1, 100 % | the whole |
| S06.1, twelve choices | 141,200 | **77.2 %** | | | 32,200 | | |
| S06.2, order of four choices | 77,400 | **91.7 %** | | | 6,400 | | |
| S06.3, in L69's circuit | 5,971,600 | **99.89 %** | | | 6,400 | L69, 100 % | 90,200, 92.9 % |
| S07.1, order of an errand, bench | 239,400 | **95.7 %** | | | 10,400 | | |
| S07.2, the same in the agent | 8,699,800 | **86.8 %** | 1,142,400 | | 10,400 | L128, 86.9 % | 186,800, 94.4 % |
| S08.1, situations found, bench | 669,800 | **88.1 %** | 38,400 | | 41,600 | | |
| S09.1, the same with where to go asked of S03's store | 5,288,180 | **30.9 %** | 3,550,000 | 64,000 | 41,600 | S08.1, 88.1 % (S08.3, the agent with its wired store: 86.7 %) | 4,739,780, 23.8 % |
| S09.2, the same asked by the circuit's own clock, as the agent asks | 5,616,520 | **37.4 %** | 3,412,800 | 64,000 | 41,600 | S08.3, 86.7 %; S08.3 cut down to the errand (no eye, look, supposition or revised belief; 5,686,400 synapses): 88.1 % | 5,207,320, 33.2 % |
| S14.1, every learned piece in one agent, as reported (`as S11`; counted 2027-01-01) | 7,831,920 | **39.4 %** | 4,590,400 | 80,000 | 73,000 | S08.3, 86.7 %; cut down to the errand: 88.1 % | |
| S14.1, the same on S13's signal (`one agent`) | 7,921,920 | **40.1 %** | 4,590,400 | 80,000 | 73,000 | the same | |
| S14.2, its next version (`as S11 listens needed`; no life played yet) | 11,401,520 | **53.2 %** | 4,980,000 | 80,000 | 278,600 | the same | |

S14.2's share is higher for its size, not for what it learns: it has 64 units for the situations where S14.1 has 16, and each holds back every other as
one is written. That inhibition alone (onto `noted`) goes from 102,400 to 1,638,400 synapses, over half of the innate ones added. Its `reward` column
counts also the demands of S18's rule, which what the acts bring wears, and not the reward.

S09.2's count moves by about 1 % from one compilation to the next (36.9 to 37.4 %): its store is wired by lot. The cut-down S08.3 is counted, not run: S08.3's projections sorted by the part that declares their target, the parts of the eye, the looks, the suppositions and the revised beliefs left out; leaving out the walk on a map too gives 4,346,000 synapses, 84.4 %.

The counts are exact, or the mean over seeds where a projection is drawn synapse by synapse. There is no standard error: nothing is sampled.

## What they say

- **Contents have left the wiring, control has not.** Where the store is learned (S03, S05) the innate share falls to about 20 %.
  Where a choice is learned inside a large circuit (S04.2, S06.3, S07.2) it stays within 0.2 points of its wired counterpart's.
- **S07's agent is 86.8 % innate, and L128, all of whose control is wired, is 86.9 %.** The 13 % that is plastic was there before: it is
  L128's store of contents. The order of the acts is learned by 10,400 synapses, 0.12 % of the circuit.
- **In the part under test, 6 to 10 % is learned** when that part is a choice (S04.2, S06.3, S07.2). The rest reads the
  situation, runs the competition and lets go.

## What the number does not say

- **It depends on size.** A larger pool of plastic synapses lowers it with nothing more learned. S03 and S05 join whole areas to
  each other; most of those synapses are never written. So it compares a circuit with its wired counterpart, not two
  experiments with each other.
- **Plastic is not learned.** It counts what a rule may write, not what a life wrote. The share written needs the weights at the end
  of a run.
- **What the protocol gives is not in it**: when to write, when to choose, which relation is asked. S03 is 21.5 % innate and is
  still told all of that. The table *What is still designed* of `docs/synthesis_emergent.md` stays beside this number.
- **It counts synapses, not design.** A million synapses drawn at random between two areas are one decision, and count a million.
- **It does not say which synapses matter.** The first idea was to count only those whose lesion changes the result. That needs a run per lesion, and is not done.
- S04's file gave 5 % learned, of 50,600 synapses, by a scope it did not record and that several tries did not find again. With the scope defined
  here it is 9.6 %, of 25,000. The 2,400 learned synapses are the same.
