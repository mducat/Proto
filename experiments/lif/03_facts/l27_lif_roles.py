"""Experiment L27: a fact held as roles, read by role (§3, step 3 of the roadmap; experiment 21's open point).

In the rate model a bound fact such as A+B is a conjunction with no roles: "A acts on B" and "B acts on A" are
one state. Here a fact is held as roles in registers (`motifs.role_register`): a register of one object per
role (agent, patient), each with its own competition, so that the two roles never compete and the same
object can fill both. An object is written into a role only while that role's cue is on, through gates by
disinhibition (L22). A question asks for a role: it releases the reads of that role's register into an
answer, a selector over the objects (L20).

Four objects (inputs of 20 neurons). Each trial: clear (100 ms), rest (50), the first object with its role's
cue (200), rest (100), the second with its cue (200), rest (100), a third object with no cue, one the fact
doesn't hold (200: a write must need its cue), rest (100), then the two questions, each
200 ms followed by 200 ms of rest ("who?" first on even trials, "on whom?" first on odd ones). The trials are
every ordered pair (agent, patient) of the 4 objects, the same object twice included (16), each presented
agent first and patient first: 32 trials, 64 answers per seed. Nothing is learned: every pair is held the
first time it is presented, so there are no "combinations never seen" apart from the others.

  roles               as above
  no role gates       the lesion of the cues' selectivity: each cue releases the writes of both roles, so an
                      object is written into both, and the second replaces the first in each
  no write holds      the lesion of the holds of the writes: an object seen is written into both roles, cue or
                      not
  no read gates       the lesion of the questions' selectivity: each question releases the reads of both roles

Measures (an answer: the object whose answer population fires most over the last 150 ms of the question,
above 5 Hz):
  right         share of answers that give the object in the role asked
  apart         share of the 12 pairs of distinct objects A, B whose facts "A acts on B" and "B acts on A"
                are both answered right, to both questions and in both orders
  first         right, when the role asked was presented first
  second        right, when it was presented second
  same          right, for the facts whose two roles hold the same object
  last          share of the answers (distinct objects) that give the object presented last
  intruder      share of the answers that give the object seen with no role
  decided       share of the answers whose winner fires at least twice the next
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/03_facts/l27_lif_roles.py
"""

import os

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.circuit import Circuit
from proto.lif.motifs import Bench, inhibit, role_register, source
from proto.report import mean_se

SEEDS = range(int(os.environ.get("L27_SEEDS", 20)))
OBJECTS = 4
ROLES = ("agent", "patient")
ASKS = ("who", "whom")
INPUTS = ("clear", *ROLES, *ASKS, *[f"o{k}" for k in range(OBJECTS)])
CONDITIONS = ("roles", "no role gates", "no write holds", "no read gates")
KEYS = ("right", "apart", "first", "second", "same", "last", "intruder", "decided")
W_RELEASE = 10.0  # as role_register's default


def build(condition: str):
    c = LIFConfig()
    circuit = Circuit((), ())
    for name in INPUTS:
        circuit = circuit + source(c, name)
    circuit = circuit + role_register(c, "f", [f"o{k}" for k in range(OBJECTS)], list(ROLES), list(ASKS), "clear")
    extra = []
    for role in range(len(ROLES)):
        other = 1 - role
        for k in range(OBJECTS):
            if condition == "no role gates":  # the other role's cue releases this role's writes too
                extra.append(inhibit(f"f_{role}_w{k}_release_x", ROLES[other], f"f_{role}_w{k}_hold", W_RELEASE, p=0.5))
            if condition == "no read gates":  # the other role's question releases this role's reads too
                extra.append(inhibit(f"f_{role}_r{k}_release_x", ASKS[other], f"f_{role}_r{k}_hold", W_RELEASE, p=0.5))
    circuit = circuit + Circuit((), tuple(extra))
    if condition == "no write holds":  # the writes are inhibited by nothing: an object is written wherever it is seen
        circuit = circuit.without(*[f"f_{role}_w{k}_held" for role in range(len(ROLES)) for k in range(OBJECTS)])
    return c, circuit


def trials() -> list[tuple[int, int, int]]:
    """(agent, patient, the role presented first): every ordered pair, in both orders, in a fixed shuffle."""
    out = [(a, b, first) for a in range(OBJECTS) for b in range(OBJECTS) for first in range(len(ROLES))]
    return [out[k] for k in np.random.default_rng(27).permutation(len(out))]


def run(args) -> dict:
    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)

    def phase(on: set[str], ms: float) -> tuple[float, float]:
        for name in INPUTS:
            bench.set(name, name in on)
        t = bench.t
        bench.run(ms)
        return t, bench.t

    answers = []  # (agent, patient, first, role asked, answer, decided, intruder)
    for n, (a, b, first) in enumerate(trials()):
        phase({"clear"}, 100)
        phase(set(), 50)
        fact = [a, b]
        for role in (first, 1 - first):
            phase({ROLES[role], f"o{fact[role]}"}, 200)
            phase(set(), 100)
        intruder = min(set(range(OBJECTS)) - {a, b})
        phase({f"o{intruder}"}, 200)  # an object seen with no role: not written
        phase(set(), 100)
        for asked in ((0, 1) if n % 2 == 0 else (1, 0)):
            t0, t1 = phase({ASKS[asked]}, 200)
            rates = np.array([bench.rate(f"f_ans_{k}", t1 - 150, t1) for k in range(OBJECTS)])
            order = np.argsort(rates)[::-1]
            answer = int(order[0]) if rates[order[0]] > 5 else None
            answers.append((a, b, first, asked, answer,
                            bool(rates[order[0]] > 5 and rates[order[0]] >= 2 * rates[order[1]]), intruder))
            phase(set(), 200)
    right = {(a, b, first, asked): answer == (a, b)[asked] for a, b, first, asked, answer, _, _ in answers}
    distinct = [x for x in answers if x[0] != x[1]]
    return {
        "right": float(np.mean(list(right.values()))),
        "apart": float(np.mean([all(right[(x, y, f, q)] and right[(y, x, f, q)] for f in range(2) for q in range(2))
                                for x in range(OBJECTS) for y in range(OBJECTS) if x != y])),
        "first": float(np.mean([right[k] for k in right if k[0] != k[1] and k[3] == k[2]])),
        "second": float(np.mean([right[k] for k in right if k[0] != k[1] and k[3] != k[2]])),
        "same": float(np.mean([right[k] for k in right if k[0] == k[1]])),
        "last": float(np.mean([answer == (a, b)[1 - first] for a, b, first, _, answer, _, _ in distinct])),
        "intruder": float(np.mean([answer == intruder for *_, answer, _, intruder in answers])),
        "decided": float(np.mean([x[5] for x in answers])),
    }


def main() -> None:
    print(f"{len(SEEDS)} seeds, {OBJECTS} objects, 32 facts and 64 answers per seed.\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L27_ONLY", ",".join(CONDITIONS)).split(",")
    results = parallel_map(run, [(name, s) for name in names for s in SEEDS])
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)


if __name__ == "__main__":
    main()
