# Experiment L28: several facts, learned in one presentation, recalled by a filler (`l28_lif_facts.py`)

L27 held one fact as roles, in registers, and the next fact replaced it. Here the registers of L27 are the
working memory: they hold the fact being stored, or the question being asked. The facts themselves are kept
in synapses, each learned in one presentation by the triplet rule of L25 and L26. A question gives one
filler and its role, and asks for the other: "whom did A act on?", "who acted on B?".

## The circuit

- **L27's role register** (`motifs.role_register`): agent and patient, written through gates the role's cue
  opens. Its reads' holds are raised to 20 mV (`w_read_hold`, below).
- **Two associations** (`motifs.association`), one per direction of a question:
  - `pa_k`, "the patient of": excited by every agent item through plastic synapses that start at 0 (the
    triplet rule, `a_plus` 0.5, `w_max` 16 mV), and fired while storing by the patient item k, its teacher
    (10 mV). Storing "A acts on B", the agent A held fires with pa_B, and binds to it.
  - `ag_k`, "the agent of": the same from the patient items, taught by the agent items.

  The associations are apart from the registers: what is learned is read without being written back into
  the working memory, as in L26 the register's node teaches the comparator.
- **Two questions**, gates by disinhibition (L22) from each association into the answer, L27's selector:
  `ask_pa` reads pa, `ask_ag` reads ag. Their holds are 20 mV.

Seven objects; every input is a population of 20 neurons driven from outside (25 mV, about 47 Hz).

## Trials

- **Storing.** Six facts per seed: a random permutation of objects 0 to 5 with no object acting on itself,
  so that each is the agent of one fact and the patient of one (a fact and its reverse may both be stored, on
  11 seeds of 20). The seventh object is in no fact. A fact: clear (100 ms), rest (50), the first object with
  its role's cue (200), rest (100), the second with its cue (200), hold (300), learning on from the second
  object to the end of the hold, the order of the roles drawn at random. Each fact is presented once.
- **Questions**, learning off, in a random order: each object of a fact asked in its role ("whom did A act
  on?" for each agent, "who acted on B?" for each patient), and the seventh object asked both ways, 14
  questions. A question: clear (100), rest (50), the object with its role's cue (200), rest (100), the question
  (200), rest (200). The answer: the object whose answer population fires most over the last 150 ms of the
  question, above 5 Hz.

## Conditions

| Condition | What changes |
|---|---|
| facts | as above |
| two patients | a seventh fact, stored last: the agent of the first fact acts on another object too, so that two questions have two answers ("whom did A act on?", and "who acted on C?" for the new patient C) |
| no teacher | the lesion of the teachers onto the associations |
| no learning | learning never on |
| no role gates | L27's lesion: each cue opens the writes of both roles, so both registers hold the second object of a fact while it is stored |
| one association | one association for both questions, excited by the items of both roles and taught by both |

## Measures

- **By agent, by patient:** share of the questions with one answer ("whom did A act on?", "who acted on B?")
  answered with it.
- **Reverse:** for the facts whose reverse is stored too, share of the pairs whose four questions are all
  answered right; over the seeds that have one.
- **Early, late:** right, for the questions about the two facts stored first, and the two stored last.
- **Silent:** share of the questions about the seventh object that get no answer.
- **Self:** share of all answers that give the object given.
- **Decided:** share of the answers (questions with one answer) whose winner fires at least twice the next.
- **One of two, both:** for the questions with two answers, share answered with one of them, and share where
  the answer populations of both fire above 5 Hz.

## Results

20 seeds, with standard errors over seeds. An empty cell has no question to average.

| Condition | By agent | By patient | Reverse | Early | Late | Silent | Self | Decided | One of two | Both |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| facts | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | | |
| two patients | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.95 ± 0.03 |
| no teacher | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | | |
| no learning | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | | |
| no role gates | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | | |
| one association | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | | |

The run takes about 7 minutes (Brian2, Cython; see `docs/tools.md`).

## What it shows

- **Six facts learned in one presentation each are recalled by a filler, both ways.** Every question about a
  stored fact is answered right, by its agent and by its patient, for the facts stored first as for the last.
  A fact and its reverse, both stored, are told apart. An object never stored gets no answer. Nothing in
  the circuit is per fact: the same associations hold every fact, as weights from each agent item to each
  patient item and back.
- **An object in two facts recalls both.** When the agent of the first fact acts on another object too, the
  answer is one of its two patients every time, and both answer populations fire in 0.95 of these questions;
  the selector lets one through. The other facts are unaffected.
- **Each part is needed.**
  - Without the teachers, or without learning, nothing is bound, and no question gets an answer.
  - Without the role gates, every answer is the object given (self 1.00), the seventh object included, which
    was never stored: the failure is in the question, whatever was learned. The object asked about is written
    into both roles, and its item in the other role teaches the very association the question reads. While
    storing, both registers hold the second object of each fact, so what is learned is wrong too, but the
    questions don't get that far.
  - With one association for both questions, every answer is also the object given, for the same reason: the
    object asked about is held in its role, and its item there teaches the one association, which the question
    reads. Two associations and the role gates keep the teacher away from the reads: the object given teaches
    only the association the question doesn't read.
- **What had to be found.** At first the object asked about answered itself: an item just written, firing fast,
  and an association item fired by its teacher at over 100 Hz, both leaked through read gates as strong as the
  writes' (10 mV). The reads' holds at 20 mV stopped it (probed on one seed).

## Limits

- **One relation.** The associations bind an agent to a patient, with no relation between them. Facts of
  several relations ("A helps B", "A hits C") would need the relation in the binding, a conjunction of three.
- **The roles come from cues given from outside**, as in L27, and the questions too.
- **No composition yet.** A recall isn't fed back: "whom did the one A acted on act on?" needs the answer
  written into the agent register and asked again. That is the next step.
- **Small and easy.** Seven objects, six facts, each object in one fact per role but in the "two patients"
  condition; weights saturate in one presentation (`w_max` 16 mV), so how many facts fit before they interfere
  isn't measured. Facts presented once, never forgotten: the weights stay as learned.
- **The lesions "no role gates" and "one association" fail on the teachers, not on the weights.** Both show
  that the teacher must be kept from the read; neither tests what the weights learned without roles, or
  whether a single layer of learned weights confuses the two directions. That was not tested apart.
- **Settings by hand,** on one to three seeds: `a_plus` 0.5 (L26's), `w_max` 16 mV, the teachers at 10 mV, the
  reads' holds at 20 mV.
