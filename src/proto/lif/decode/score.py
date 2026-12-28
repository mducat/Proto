"""What was read against the answer (`record.Key`), and against what the network itself answers."""

from __future__ import annotations

import numpy as np

from .record import windows

SAME = 0.5  # a token read is a thing's when they share this much of their cells (intersection over union)


def _on(key, prefix: str, start: float, end: float) -> set[int]:
    """The channels, among the inputs named so, that came on in a stretch."""
    return {n for name, n in key.channels.items() if name.startswith(prefix)
            for a, _ in windows(key.events, name) if start <= a < end}


def meant(key) -> tuple[list[frozenset], list[tuple]]:
    """What S03's protocol shows: each thing's features, and each fact, (from, channel, to), written both ways."""
    writes = windows(key.events, "write_shown")
    things = [frozenset(_on(key, "feature_", a - 350, a)) for a, _ in writes]
    looks = sorted({a for name in key.channels if name.startswith("feature_") for a, _ in windows(key.events, name)})
    facts = []
    for a, _ in windows(key.events, "write_link"):
        one, two = (things.index(frozenset(_on(key, "feature_", t, t + 1))) for t in [t for t in looks if t < a][-2:])
        (r,), (back,) = (_on(key, prefix, a - 400, a) for prefix in ("relation_", "inverse_"))
        facts += [(one, r, two), (two, back, one)]
    return things, facts


def stored(key, facts) -> list[tuple]:
    """The same facts as the network wrote them: between the things whose cells were on as it wrote."""
    def thing(area, cells):
        share = [len(np.intersect1d(cells, x)) / max(len(cells), 1) for x in key.fired[area]]
        return int(np.argmax(share)) if len(cells) and max(share) >= 0.5 else None

    out = []
    both = zip(key.fired["current", "write_link"], key.fired["shown", "write_link"])
    for n, (one, two) in enumerate(both):
        one, two = thing("current", one), thing("shown", two)
        out += [(one, facts[2 * n][1], two), (two, facts[2 * n + 1][1], one)]
    return out


def matched(key, tokens) -> dict[int, int]:
    """Which thing each token read is, one to one, the most alike first."""
    things = [np.concatenate([key.cell[key.slices[a]][key.fired[a][t]] for a in ("shown", "current")])
              for t in range(len(key.fired["shown"]))]
    like = np.array([[len(np.intersect1d(x, t.cells)) / len(np.union1d(x, t.cells)) for t in tokens] for x in things])
    out: dict[int, int] = {}
    while like.size and like.max() >= SAME:
        thing, token = np.unravel_index(like.argmax(), like.shape)
        out[int(token)] = int(thing)
        like[thing], like[:, token] = -1, -1
    return out


def asked(key) -> list[tuple[set, list[set]]]:
    """S03's questions: the features of the thing cued, and the channels on at each step."""
    start = max(b for _, b in windows(key.events, "write_link"))
    looks, steps = {}, {}
    for name, n in key.channels.items():
        into = looks if name.startswith("feature_") else steps if name.startswith(("relation_", "inverse_")) else None
        for a, _ in windows(key.events, name) if into is not None else ():
            if a >= start:
                into.setdefault(a, set()).add(n)
    times = sorted(looks)
    return [(looks[t], [steps[s] for s in sorted(steps) if t < s < end])
            for t, end in zip(times, [*times[1:], np.inf])]


def follow(read, cue: set, steps: list[set]) -> int | None:
    """The token the links read lead to: from the one that looks most like the cue, a link a step; of two, the larger."""
    if not read.tokens:
        return None
    at = int(np.argmax([len(cue & set(t.inputs)) / len(cue | set(t.inputs)) for t in read.tokens]))
    for channels in steps:
        ways = [(len(cells), to) for (one, r, to), cells in zip(read.links, read.link_cells) if one == at and r in channels]
        if not ways:
            return None
        at = max(ways)[1]
    return at


def against(key, read) -> dict:
    """S03: tokens and links read, against what was written; and the network's answers, against the links followed."""
    things, facts = meant(key)
    wrote = stored(key, facts)
    name = matched(key, read.tokens)
    links = {(name.get(a), r, name.get(b)) for a, r, b in read.links}
    out = {"tokens": len(name) / len(things), "false tokens": len(read.tokens) - len(name),
           "looks": np.mean([set(read.tokens[t].inputs) == things[x] for t, x in name.items()]) if name else np.nan,
           "links": len(links & set(wrote)) / len(set(wrote)),
           "false links": len(links - set(wrote)) / max(len(links), 1),
           "as meant": np.mean([x == y for x, y in zip(facts, wrote)])}
    told = {"right": [], "wrong": []}
    for (cue, steps), (_, _, expected, got, _) in zip(asked(key), key.trace, strict=True):
        if steps:
            said = name.get(follow(read, cue, steps))
            told["right" if got == expected else "wrong"].append(said == got)
    for how, x in told.items():
        out |= {f"{how} answers": len(x), f"{how} foretold": int(sum(x))}
    return out


def path(key) -> list[tuple]:
    """L62's links: the k-th object shown takes the k-th module, and the relation shown with it leads to it. Read by the
    channel that asks for that relation."""
    shown = sorted(t for name in key.channels if name.startswith("object_") for t, _ in windows(key.events, name))
    out = []
    for k, t in enumerate(shown[1:]):
        (r,) = [name for name in key.channels if name.startswith("relation_") for a, _ in windows(key.events, name) if a == t]
        out.append((k, key.channels[r.replace("relation", "ask")], k + 1))
    return out


def against_modules(key, read: dict) -> dict:
    """L62: a token read is module k's when all its cells are in populations of module k."""
    truth, count = path(key), len({x for a, _, b in path(key) for x in (a, b)})
    module = np.full(len(key.cell), -1)
    for name, where in key.slices.items():
        for stem in ("reached_in_", "reached_", "current_in_", "current_", "chosen_", "match_"):
            if name.startswith(stem) and name[len(stem):].isdigit():
                module[key.cell[where]] = int(name[len(stem):])
    name = {}
    for t, cells in enumerate(read["tokens"]):
        its = np.bincount(module[cells] + 1)
        if its.argmax() > 0 and its.max() >= 0.95 * len(cells):
            name[t] = int(its.argmax()) - 1
    links = {(name.get(a), r, name.get(b)) for a, r, b in read["links"]}
    label, true = read["label"], np.empty(len(key.cell), int)
    for k, where in enumerate(key.slices.values()):
        true[key.cell[where]] = k
    whole = [len(np.unique(label[true == k])) == 1 and len(np.unique(true[label == label[true == k][0]])) == 1
             for k in range(len(key.slices))]
    return {"populations": np.mean(whole), "tokens": len(set(name.values()) & set(range(count))) / count,
            "false tokens": len(read["tokens"]) - len(name), "links": len(links & set(truth)) / len(truth),
            "false links": len(links - set(truth)) / max(len(links), 1)}
