# Experiment L30: facts of several relations, bound by conjunctions (`l30_lif_relations.py`)

L28 bound an agent to a patient with no relation between them. With "A helps B" and "A hits C" both stored,
"whom did A help?" can't choose between B and C: what is learned must depend on the relation and the agent
together, a binding of three (relation, agent, patient). Here the binding goes through conjunctions, a unit
per pair of a relation and an object, which the associations of L28 learn from.

## The circuit (L28's, and)

- **A relation register** (`motifs.held_register`, `rel_r`): three items that hold by themselves and compete,
  written from the relation given (`r0` to `r2`) while the cue `relation` is on; `clear` empties it with the
  role registers. It holds the relation through a fact being stored, or a question being asked.
- **Conjunctions** (`motifs.conjunction`): a unit `pcj_r_k` per relation r and object k, agent item k relayed
  through a gate by disinhibition (L22) that relation item r opens. It fires only while k is held as agent
  and r as relation. The units `acj_r_k` do the same from the patient items. The relays go through
  depressing synapses (use 0.2, recovery 50 ms, 62 mV, the gates of L25, L26 and L29), with holds at 20 mV.
  Two directions, three relations, seven objects: 42 units.
- **L28's associations**, which learn from the conjunctions instead of the items: `pa_k` from every `pcj`,
  taught by the patient item k; `ag_k` from every `acj`, taught by the agent item k. Storing "A r B", the unit
  (r, A) fires with pa_B and binds to it.

The questions are L28's (`ask_pa`, `ask_ag`, gates into the answer selector), asked with an object in its role
and a relation held.

## Trials

- **Storing.** Two relations are stored, each a random permutation of objects 0 to 5 with no object acting
  on itself, and no object acting on the same object under both: twelve facts per seed, in a random order,
  each presented once. Each object is the agent of one fact and the patient of one under each relation, so
  every question about a fact has another answer under the other relation. The third relation is never
  stored, nor the seventh object. A fact: clear (100 ms), rest (50), the relation with its cue (200), rest
  (100), then as in L28 the first object with its role's cue (200), rest (100), the second (200), hold
  (300), learning on from the second object to the end of the hold, the order of the roles drawn at random.
- **Questions**, learning off, in a random order: each object of a fact in each role under each stored
  relation (24), the seventh object under the first relation both ways (2), and each of objects 0 to 5
  under the third relation (6, roles alternating). A question: clear (100), rest (50), the relation (200),
  rest (50), the object with its role's cue (200), rest (100), the question (200), rest (200). An answer:
  the object whose answer population fires most over the last 150 ms of the question, above 5 Hz.

## Conditions

| Condition | What changes |
|---|---|
| relations | as above |
| relation ignored | the lesion of the conjunctions' holds: each unit relays its object whatever the relation, as the items did in L28 |
| additive | no conjunctions: the associations learn from the role's items and the relation items apart, whose drives add up |
| no relation register | the lesion of the relation items onto the conjunctions: none opens |

## Measures

- **By agent, by patient:** share of the questions about a fact ("whom did A r?", "who r'd B?") answered
  right.
- **Other:** share of them answered with the object the other relation gives.
- **Both:** share of them where the answer and the other relation's object both fire above 5 Hz.
- **Silent object:** share of the questions about the seventh object that get no answer.
- **Silent relation:** share of the questions under the third relation, never stored, that get no answer.
- **Self:** share of all answers that give the object given.
- **Decided:** share of the answers about a fact whose winner fires at least twice the next.

## Results

20 seeds, with standard errors over seeds.

| Condition | By agent | By patient | Other | Both | Silent object | Silent relation | Self | Decided |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| relations | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 |
| relation ignored | 0.50 ± 0.01 | 0.50 ± 0.00 | 0.50 ± 0.01 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.67 ± 0.03 |
| additive | 0.15 ± 0.02 | 0.12 ± 0.02 | 0.15 ± 0.01 | 0.82 ± 0.03 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.39 ± 0.02 | 0.57 ± 0.03 |
| no relation register | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |

The run takes 26 minutes (Brian2, Cython; see `docs/tools.md`).

## What it shows

- **Facts of two relations on the same objects are recalled by relation.** Every question about a stored
  fact is answered right, by its agent and by its patient, although each object has another answer under the
  other relation; the other relation's object never fires (both 0.00). A relation never stored gets no
  answer, nor does an object never stored. The same associations as L28's hold all twelve facts; what
  changed is what they learn from: a unit per pair (relation, object) instead of the object.
- **The relation must be in the binding, not beside it.**
  - With the conjunctions open whatever the relation, the network is L28's with two facts per object: both
    answers fire every time (both 1.00), the selector lets one through at chance (0.50 right, 0.50 the
    other relation's), and the relation never stored is answered as the others are (silent 0.00).
  - With the relation and the object adding up, recall falls below chance (0.15). It fails by spreading
    rather than by a tie: the relation item, held through the whole fact, binds to every patient of its
    relation; in the facts stored after, it fires those items itself, while an agent is held, and the agent
    binds to them too. Read on seed 0 after storing: each agent bound to four to six objects at 11 to 16 mV,
    every item of `pa` firing near 280 Hz during a question, so that the answer is left to noise in the
    reads, the object given included (self 0.39), and nothing is silent.
  - Without the relation items on the conjunctions, nothing is bound, and nothing answers.
- **What had to be found.** At first the patient items leaked through the conjunctions of the other
  relation, shut: an item just written fires fast, the unit it leaked into fired the association already
  learned, and that bound to the unit open, so that `ag` learned links across relations (read on seed 0:
  one question in eight about patients wrong, two of six under the relation never stored answered). The
  conjunctions' relays through depressing synapses, as L25's, L26's and L29's gates read, stopped it (one
  link of 6.5 mV left on seed 0 against 16 for the right ones, every answer right on three seeds).

## Limits

- **A unit per pair.** The conjunctions grow as relations × objects, per direction: the cost of a
  conjunctive code. Units of mixed selectivity drawn at random, fewer and shared, would be the next test;
  not built.
- **The relation, the roles and the questions come from cues given from outside**, as in L27 and L28.
- **Not chained across relations.** L29's chains run on one relation; "the friend of the one A helped" needs
  L29's result register with a relation changed between steps. Not tested.
- **Small and easy.** Seven objects, two relations stored, each object in one fact per role and relation;
  the weights saturate in one presentation, so how many facts fit isn't measured.
- **Settings by hand,** on one to three seeds: the conjunctions' depressing relays (L25's values) and holds.
