"""One seed's run replayed in its world: a page with the scene (places, links, things, the agent) as the protocol's
own bookkeeping has it, beside what the protocol chose to show of the network, over the run's time.

    .venv\\Scripts\\python -m proto.lif.lang replay L76 --gpu --seed 0 --open

The page knows nothing of an experiment. The protocol says what the world holds, as it changes, and what to show:

    world place p with x=p % 3, y=p // 3, label=names[p]    # an entity of a kind, by its id, with fields
    world edge (a, b) with a=a, b=b                          # later lines with the same kind and id change its fields
    world thing "key" with at=4, label="key"                 # `at`: the id of a place; `held=True`: with the agent
    world agent "agent" with at=place
    world note "the way is shut"                             # a line of the log
    display need as flag label "a way was shut"              # a population: on or off
    display current as one label "token" names places        # `current_0`, ...: the one firing, named by `names`
    display want as set label "asked" names MOVES            # all of those firing
    display pixel as image width 16 label "what the eye is shown"   # an array of inputs: the rate each is given

Kinds the page draws: `place` (x, y, label), `edge` (a, b; shut=True dashed; label written along it), `thing` (at or held, label), `agent`
(at), `note`. An entity of any other kind is listed with its fields, and a field the page does not know is listed
too: a new world needs no change here until it wants a new drawing. `gone=True` removes an entity. A display's value
that is the id of a place, or of a thing on a place, rings that place on the scene (the token the network is on, shown
where it is); the network's card writes such a value as the scene labels it, with the place's id (`o3 (place 2)`),
and a place whose label is not its id shows its id small beside it, so the two cards name places alike.

Every input the protocol turns on is shown too, with no line needed (the card "The inputs": at each time, each input
on with the rate it is given, grouped by array, `object: 3`, `trait: 1, 4, 6 (100 Hz)`), and its strip below. An
`image` display draws an array of inputs as a grid of `width` columns, each the rate its input is given, from the
protocol's events (what the network is shown, not what it does with it).

Neither statement changes the run. The data (`replay_data`) is JSON with a `version`; the page ignores what it does
not know, so a page written for a later version of the data still opens an older file. `--json` writes the data
beside the page.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

VERSION = 3  # 2: `inputs`, and displays `as image`; 3: `links`, the links the tokens write

SWITCHES = {"recording", "learning"}  # events that are not inputs


def members(sizes, stem: str) -> list[tuple[str, str]]:
    """The populations a display's stem stands for, with their index as text: (`want_0_8`, "0_8"); a population
    that is not a stem stands for itself, with no index."""
    if stem in sizes:
        return [(stem, "")]
    found = [(n, m.group(1)) for n in sizes if (m := re.fullmatch(re.escape(stem) + r"_(\d+(?:_\d+)*)", n))]
    return sorted(found, key=lambda x: [int(i) for i in x[1].split("_")])


def named(index: str, names) -> str:
    """A population's index as the display names it: `names[i]` of a list, `names[index]` of a dict, else the index."""
    if isinstance(names, dict):
        return str(names.get(index, index))
    if isinstance(names, list) and index.isdigit() and int(index) < len(names):
        return str(names[int(index)])
    return index


def populations(bench, display: dict) -> dict:
    """The populations behind each value a display can take, by its name (`{"o3": ["current_6"]}`; a flag's under
    ""): the page's link opens them on the blueprint."""
    return {named(i, display.get("names")) if i else "": [n] for n, i in members(bench.sizes, display["stem"])}


def meanings(world: list, displays: list) -> dict:
    """What each population shown stands for, as the protocol decodes it: `{"at_0": "where it places itself: o10
    (place 4)"}`; a value that is a place is written as the scene labels it, a thing by its label. The blueprint shows
    it beside the population's name."""
    labels: dict[str, dict[str, str]] = {}
    for w in world:  # each entity's label, as it is first given
        if w["kind"] in ("place", "thing") and "label" in w.get("fields", {}):
            labels.setdefault(w["kind"], {}).setdefault(str(w["id"]), str(w["fields"]["label"]))

    def shown(value: str) -> str:
        place = labels.get("place", {}).get(value)
        if place is not None:
            return value if place == value else f"{place} (place {value})"
        return labels.get("thing", {}).get(value, value)

    out = {}
    for d in displays:
        for value, pops in d.get("pops", {}).items():
            for pop in pops:
                out[pop] = f"{d.get('label') or d['stem']}" + (f": {shown(value)}" if value else "")
    return out


def series(bench, display: dict, end: float) -> list:
    """A display's value over the run, as its changes: [[t, value], ...]. A flag's value is True or False, a `one`'s
    the name of the most active population on (or None), a `set`'s the names of those on."""
    from .timeline import states

    found = members(bench.sizes, display["stem"])
    if not found:
        return []
    edges, state = states(bench, [n for n, _ in found], 0.0, end)
    out, last = [], object()
    for k in range(len(edges) - 1):
        on = [(state[n][0][k], named(i, display.get("names"))) for n, i in found if state[n][1][k]]
        if display["kind"] == "flag":
            value = bool(on)
        elif display["kind"] == "one":
            value = max(on)[1] if on else None
        else:
            value = [name for _, name in on]
        if value != last:
            out.append([float(edges[k]), value])
            last = value
    return out


def given(events: list, end: float) -> dict[str, list]:
    """Each input the events turn on, its rate (Hz) as it changes: {"trait_3": [[t, 100.0], [t2, 0.0], ...]}; the rate
    of its drive through `INPUT_RATES` (a drive under the table's first, a few Hz, and over its last, as its ends)."""
    from ...sim import INPUT_DRIVE, INPUT_RATES

    mv, hz = zip(*INPUT_RATES)
    out: dict[str, list] = {}
    for t, name, on in sorted(events, key=lambda e: e[0]):
        if name in SWITCHES or t > end:
            continue
        drive = 0.0 if on is False or on is None else INPUT_DRIVE if on is True else float(on)
        rate = round(float(np.interp(drive, mv, hz)), 1) if drive > 0 else 0.0
        changes = out.setdefault(str(name), [])
        if changes and changes[-1][0] == float(t):
            changes[-1][1] = rate
        elif not changes or changes[-1][1] != rate:
            changes.append([float(t), rate])
    return {name: ch for name, ch in out.items() if any(r > 0 for _, r in ch)}


def image_series(inputs: dict, sizes, display: dict) -> list:
    """An image display's value over the run: [[t, [rate of each member input, in order]], ...], or None while all
    are off."""
    found = [n for n, _ in members(sizes, display["stem"])]
    times = sorted({t for n in found for t, _ in inputs.get(n, [])})
    out, last = [], object()
    for t in times:
        value = []
        for n in found:
            r = 0.0
            for at, rate in inputs.get(n, []):
                if at > t:
                    break
                r = rate
            value.append(r)
        value = value if any(value) else None
        if value != last:
            out.append([t, value])
            last = value
    return out


LINK_LIT = 40.0  # Hz: a unit of a layer is part of the pattern written when it fires above this over the write
LINK_SHARE = 0.3  # and above this share of the layer's busiest unit


def links(bench, spec: dict, end: float, events: list) -> dict:
    """The links the tokens write, as a `links` display declares them: each time a token's writer (`writing_on_3`)
    is on, the units lit on the layers are the pattern written, and the identity and relation it holds are those
    whose units it holds whole once unpermuted by the relation's key (`permute` sends unit u to key[u]); one unit
    short is kept too, marked half written. What the page needs: the tokens (named as the protocol names them, with
    their populations for the blueprint), the links written ([t, from, relation, to, whole, layer]) and the times
    the stores are cleared (an input of `cleared by` turned on)."""
    from .timeline import states

    writers = members(bench.sizes, spec["stem"])
    if not writers:
        return {}
    keys, ids = spec["keys"], [set(i) for i in spec["ids"]]
    relations, stores = spec.get("relations"), spec.get("stores")
    called = lambda r: relations[r] if isinstance(relations, list) and r < len(relations) else str(r)
    # the relations each layer can hold (`STORE_OF`: layer i of the line holds the relations q with STORE_OF[q] == i),
    # those that share a key there read together ("E or is a": the network itself does not tell them apart)
    by_layer = {}
    for i, layer in enumerate(spec["layers"]):
        kept = [r for r in range(len(keys)) if stores is None or (r < len(stores) and stores[r] == i)]
        groups: dict[tuple, list[int]] = {}
        for r in kept:
            groups.setdefault(tuple(keys[r]), []).append(r)
        by_layer[layer] = [(list(key), " or ".join(called(r) for r in rs)) for key, rs in groups.items()]
    layers = {layer: [n for n, _ in members(bench.sizes, layer)] for layer in spec["layers"]}
    edges, state = states(bench, [n for n, _ in writers], 0.0, end)
    written = []
    for name, k in writers:
        on = state[name][1]
        starts = [i for i in range(len(on)) if on[i] and (i == 0 or not on[i - 1])]
        for i in starts:
            j = i
            while j < len(on) and on[j]:
                j += 1
            t0, t1 = float(edges[i]), float(edges[min(j, len(edges) - 1)])
            if t1 <= t0:
                continue
            for layer, units in layers.items():
                rates = np.array([np.count_nonzero((bench.spike_times(u) >= t0) & (bench.spike_times(u) < t1))
                                  / bench.sizes[u] / ((t1 - t0) / 1000) for u in units])
                if not len(rates) or rates.max() < LINK_LIT:
                    continue
                lit = {u for u, r in enumerate(rates) if r >= LINK_LIT and r >= LINK_SHARE * rates.max()}
                for key, relation in by_layer[layer]:
                    for q, ident in enumerate(ids):
                        held = sum(1 for u in ident if u < len(key) and key[u] in lit)
                        if held >= len(ident) - 1 and str(q) != k:
                            written.append([t0, k, relation, str(q), held == len(ident), layer])
    tokens = sorted({k for _, k in writers} | {w[3] for w in written}, key=int)
    names = spec.get("names")
    # a token's populations the blueprint opens: its writer's and those every library of tokens has
    agent = spec["stem"][:-len(spec.get("writer") or "")] if spec.get("writer") else ""  # `a_` of an agent's writer
    token_pops = {k: [n for n in (f"{spec['stem']}_{k}", *(f"{agent}{s}_{k}" for s in ("port", "storing", "landing",
                                                                                         "last", "recruited")))
                      if n in bench.sizes] for k in tokens}
    cleared = sorted({float(t) for t, name, on in events or [] if str(name) in spec.get("clears", []) and on})
    return {"label": spec.get("label") or "links", "agent": agent,
            "tokens": [{"k": k, "name": named(k, names), "pops": token_pops[k]} for k in tokens],
            "written": sorted(written), "cleared": cleared}


def replay_data(bench, info: dict, trace: list, end: float, title: str, condition: str, seed: int,
                events: list | None = None) -> dict:
    """What the page shows, as JSON holds it: the world's changes, each display's changes, and the marks (the
    questions, and each read or score with what was expected and given)."""
    marks = [{"t": q["t"], "text": q["label"] or "question", "kind": "question"} for q in info.get("questions", [])
             if q["t"] <= end]
    for read, row in zip(info.get("reads", []), trace):
        kind, label, expected, got = row[:4]
        if expected is None:  # a number the protocol scored (a time): not an answer
            continue
        t = read["window"][1] if "window" in read else read.get("t", 0.0)
        if t <= end:
            marks.append({"t": t, "kind": "read", "ok": got == expected,
                          "text": f"{kind}{'' if label is None else f' ({label})'}: {got} given, {expected} expected"})
    world = [w for w in info.get("world", []) if w["t"] <= end]
    inputs = given(events or [], end)
    displays = [{**d, "changes": image_series(inputs, bench.sizes, d) if d["kind"] == "image" else series(bench, d, end),
                 "pops": populations(bench, d)} for d in info.get("displays", []) if d["kind"] != "links"]
    stores = [found for d in info.get("displays", []) if d["kind"] == "links" and (found := links(bench, d, end, events))]
    return {"format": "proto-replay", "version": VERSION, "title": title, "condition": condition, "seed": seed,
            "end": end, "world": world, "displays": displays, "names": meanings(world, displays), "inputs": inputs,
            **({"links": stores} if stores else {}),
            "marks": sorted(marks, key=lambda m: m["t"])}


def page(data: dict) -> str:
    """The page, alone in its file: the data inside it."""
    return PAGE.replace("/*DATA*/", json.dumps(data).replace("</", "<\\/"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang replay", description=__doc__.split("\n\n")[0])
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None, help="the protocol's first by default")
    parser.add_argument("--seed", type=int, default=0, help="a tuning seed by default (0)")
    parser.add_argument("--until", type=float, default=None, help="ms: the run stops there")
    parser.add_argument("--gpu", action="store_true", help="run on the GPU")
    parser.add_argument("--out", default=None, help="the page's file (results/traces/lif/<family>/ by default)")
    parser.add_argument("--json", action="store_true", help="write the data beside the page")
    parser.add_argument("--open", action="store_true", help="open the page in the browser")
    args = parser.parse_args(argv)
    from ..experiments.ids import label, pages_folder, stem
    from .page import resolve
    from .rates import run_one

    folder = resolve(args.folder)
    kept: dict = {}
    bench, _, _, _, end = run_one(str(folder), args.condition, args.seed, args.gpu, args.until, None, kept)
    info = kept["info"]
    reads = [r for r in info.get("reads", []) if "window" not in r or r["window"][1] <= end]
    trace = kept["spec"].measure(bench, {**info, "reads": reads, "expects": [], "causes": []})["trace"]
    data = replay_data(bench, {**info, "reads": reads}, trace, end, label(folder), kept["condition"], args.seed,
                       kept.get("events"))
    if (folder / "about.txt").is_file():    # for a reader who does not know the project: what the run shows, in plain
        data["about"] = (folder / "about.txt").read_text(encoding="utf-8").strip()   # words (paragraphs: blank lines)
    out = Path(args.out) if args.out else (pages_folder(folder)
                                           / f"{stem(folder)}_{kept['condition']}_{args.seed}_replay.html".replace(" ", "_"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(data), encoding="utf-8")
    if args.json:
        out.with_suffix(".json").write_text(json.dumps(data), encoding="utf-8")
    print(f"{out.as_posix()}: {end:.0f} ms, {len(data['world'])} changes of the world, "
          f"{len(data['displays'])} displays, {len(data['inputs'])} inputs given, {len(data['marks'])} marks")
    if args.open:
        import webbrowser

        webbrowser.open(out.resolve().as_uri())


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Replay</title>
<style>
:root { --bg:#fbfaf7; --panel:#fff; --ink:#1d1d1f; --soft:#6b6b70; --line:#d9d6cf; --accent:#2f6fde; --ok:#2e8b57;
  --bad:#c0392b; --agent:#e07b00; --shut:#c0392b; }
@media (prefers-color-scheme: dark) { :root { --bg:#17181b; --panel:#202226; --ink:#ececec; --soft:#9a9aa2;
  --line:#3a3c42; --accent:#6ea0ff; --ok:#5fc88f; --bad:#ff7b6b; --agent:#ffab40; --shut:#ff7b6b; } }
* { box-sizing:border-box; }
body { margin:0; font:14px/1.45 system-ui, sans-serif; background:var(--bg); color:var(--ink); }
header { padding:14px 20px 6px; }
h1 { font-size:17px; margin:0; font-weight:600; }
header p { margin:2px 0 0; color:var(--soft); font-size:13px; }
#about p { color:var(--ink, inherit); font-size:14px; line-height:1.5; max-width:72em; margin:8px 0 0; }
#legend { color:var(--soft); font-size:12px; line-height:1.5; margin:4px 0 0; }
main { display:grid; grid-template-columns:minmax(300px, 1.1fr) minmax(280px, 1fr); gap:14px; padding:8px 20px; }
@media (max-width: 820px) { main { grid-template-columns:1fr; } }
section { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:12px 14px; }
h2 { font-size:12px; text-transform:uppercase; letter-spacing:.06em; color:var(--soft); margin:0 0 8px; font-weight:600; }
svg { width:100%; height:auto; display:block; }
svg text { fill:var(--ink); font:12px system-ui, sans-serif; }
#scene { max-height:calc(79vh - 195px); }   /* the whole world in view above the footer (its strips 21vh at most) */
.row { display:flex; justify-content:space-between; gap:10px; padding:4px 0; border-bottom:1px solid var(--line); }
.row:last-child { border-bottom:0; }
.row .v { font-weight:600; text-align:right; }
button.link { font-size:11px; padding:0 7px; margin-left:8px; border-radius:5px; color:var(--accent); vertical-align:1px; }
.lamp { display:inline-block; width:11px; height:11px; border-radius:50%; border:1px solid var(--soft);
  vertical-align:-1px; margin-right:6px; }
.dot { display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:6px; }
#log { position:relative; max-height:230px; overflow:auto; font-size:13px; }
#log div { padding:2px 6px; border-radius:5px; color:var(--soft); }
#log div.past { color:var(--ink); } #log div.now { background:color-mix(in srgb, var(--accent) 18%, transparent); }
#log div.past.ok { color:var(--ok); } #log div.past.bad { color:var(--bad); }
footer { position:sticky; bottom:0; background:var(--bg); border-top:1px solid var(--line); padding:10px 20px 12px; }
#bar { display:flex; align-items:center; gap:12px; }
button, select { font:inherit; color:var(--ink); background:var(--panel); border:1px solid var(--line);
  border-radius:7px; padding:5px 12px; cursor:pointer; }
#t { flex:1; } #clock { min-width:92px; text-align:right; font-variant-numeric:tabular-nums; }
#strips { margin-top:8px; max-height:21vh; overflow-y:auto; }
.strip { display:flex; align-items:center; gap:8px; font-size:11px; color:var(--soft); height:15px; }
.strip span { width:130px; overflow:hidden; white-space:nowrap; text-overflow:ellipsis; text-align:right; }
.images { display:flex; flex-wrap:wrap; gap:12px; margin-bottom:6px; }
.images figure { margin:0; font-size:11px; color:var(--soft); }
.images canvas { display:block; image-rendering:pixelated; border:1px solid var(--line); border-radius:4px; background:#000; }
/* the inputs card keeps one size through the run (the cards below it would move): a row is one line, the list as
   tall as the most inputs ever on at once (set from the data as the page opens) */
#given .row { height:30px; align-items:center; white-space:nowrap; }
#given .row > span:first-child { flex-shrink:0; }
#given .row .v { min-width:0; overflow:hidden; text-overflow:ellipsis; }
.strip canvas { flex:1; height:9px; border-radius:3px; background:color-mix(in srgb, var(--line) 50%, transparent); min-width:0; }
/* the links the tokens hold: a row a token, what it stands for, then its links; a fixed height, so that the log
   below does not move as links are written */
#links { height:230px; overflow:auto; font-size:13px; }
#links .tok { padding:3px 0; border-bottom:1px solid var(--line); }
#links .tok.empty { color:var(--soft); }
#links button.token { font:inherit; font-weight:600; padding:0 6px; border-radius:5px; color:var(--accent); }
#links button.token.target { font-weight:400; }
#links .rel { color:var(--soft); font-size:12px; }
#links .half { font-style:italic; opacity:.7; }
#links .link { white-space:nowrap; margin-right:10px; }
#links.graph { height:380px; overflow:hidden; display:flex; flex-direction:column; } #links.graph svg { flex:1; min-height:0; }
#links svg { display:block; width:100%; }
#links svg { cursor:move; user-select:none; } #links svg .node { cursor:grab; }
#links svg .node rect { fill:var(--panel); stroke:var(--accent); stroke-width:1.2; vector-effect:non-scaling-stroke; }
#links svg .node text { fill:var(--accent); font-size:12px; font-weight:600; text-anchor:middle; dominant-baseline:central; }
#links svg .node.idle rect { stroke:var(--line); } #links svg .node.idle text { fill:var(--soft); font-weight:400; }
#links svg .edge { fill:none; stroke:var(--soft); stroke-width:1.3; vector-effect:non-scaling-stroke; }
#links svg .edge.half { stroke-dasharray:4 3; opacity:.7; }
#links svg .elabel { fill:var(--soft); font-size:10.5px; text-anchor:middle; dominant-baseline:central;
  paint-order:stroke; stroke:var(--panel); stroke-width:3px; }
table { border-collapse:collapse; font-size:12px; } td { padding:2px 8px 2px 0; color:var(--soft); }
</style></head><body>
<header><h1 id="title"></h1><p id="sub"></p><div id="about"></div></header>
<main>
  <section id="worldcard"><h2>The world</h2><svg id="scene"></svg><p id="legend"></p><div id="others"></div></section>
  <div style="display:flex; flex-direction:column; gap:14px">
    <section><h2>The inputs</h2><div id="images"></div><div id="given"></div></section>
    <section><h2>The network</h2><div id="net"></div></section>
    <section id="linkcard" hidden><h2 style="display:flex; align-items:baseline; gap:8px"><span id="linkhead">Links between tokens</span><button id="linkmode" class="link" title="the links as a list (a row a token) or as a graph (a node a token, an arrow a link)">graph</button></h2><div id="links"></div></section>
    <section><h2>What happened</h2><div id="log"></div></section>
  </div>
</main>
<footer><div id="bar"><button id="play">Play</button>
  <select id="speed"><option value="1">1x</option><option value="4" selected>4x</option><option value="16">16x</option>
  <option value="64">64x</option></select>
  <input id="t" type="range" min="0" step="50" value="0"><span id="clock"></span>
  <button id="more" title="a strip per input given, under those of the network">inputs</button></div>
  <div id="strips"><div id="shown"></div><div id="instrips" hidden></div></div></footer>
<script src="https://cdn.jsdelivr.net/npm/elkjs@0.9.3/lib/elk.bundled.js"></script>
<script>
const DATA = /*DATA*/;
const $ = id => document.getElementById(id);
const COLORS = ["#2f6fde", "#8e44ad", "#16a085", "#d35400", "#c2185b", "#5d7a00", "#00838f", "#795548"];
const world = (DATA.world || []).slice().sort((a, b) => a.t - b.t);
const allDisplays = DATA.displays || [], marks = DATA.marks || [], inputs = DATA.inputs || {};
const images = allDisplays.filter(d => d.kind === "image"), displays = allDisplays.filter(d => d.kind !== "image");
const stores = DATA.links || [];          // the links the tokens write, each store as its `display ... as links` line
// each store's tokens by index: its name and its populations (two agents' stores have tokens of the same indices)
stores.forEach(st => { st.byK = new Map(); st.tokens.forEach(k => { if (!st.byK.has(k.k)) st.byK.set(k.k, k); }); });
const groups = [];                        // the stores of one writer's tokens read together: one section each
stores.forEach((st, i) => {               // an agent's stores (`a_`), or all of them in a run of one
  const g = groups.find(g => g.agent === (st.agent || ""));
  if (g) g.stores.push(i); else groups.push({agent: st.agent || "", stores: [i]});
});
// the links a group of stores holds at t (written since its last clearing): token -> [[relation, to, whole]]
function heldAt(g, t) {
  const held = new Map(), tokens = new Map();
  g.stores.forEach(i => stores[i].byK.forEach((v, k) => { if (!tokens.has(k)) tokens.set(k, v); }));
  g.stores.forEach(i => {
    const st = stores[i], since = Math.max(-1, ...st.cleared.filter(c => c <= t)), seen = new Set();
    st.written.forEach(([at, from, rel, to, whole]) => {
      if (at < since || at > t) return;
      const key = from + "|" + rel + "|" + to;
      if (seen.has(key)) return;
      seen.add(key);
      if (!held.has(from)) held.set(from, []);
      held.get(from).push([rel, to, whole]);
    });
  });
  return {tokens, held};
}
let linkGraph = false, dragged = null, panning = null, movedBy = 0;                    // the card as a list (a row a token) or as a graph
// a graph's layout is made once from every link the run writes, so that a node keeps its place as time goes
const layouts = new Map();
function layoutOf(gi) {
  if (layouts.has(gi)) return layouts.get(gi);
  const pairs = new Map();
  groups[gi].stores.forEach(i => stores[i].written.forEach(([, from, , to]) => {
    if (String(from) !== String(to)) pairs.set([from, to].sort().join("|"), [String(from), String(to)]);
  }));
  const ids = [...new Set([...pairs.values()].flat())].sort((a, b) => a - b), n = ids.length;
  const W = 440, H = 330, pos = new Map();
  ids.forEach((k, j) => pos.set(k, {x: W / 2 + 0.38 * W * Math.cos(2 * Math.PI * j / Math.max(n, 1)),
                                     y: H / 2 + 0.38 * H * Math.sin(2 * Math.PI * j / Math.max(n, 1))}));
  const edges = [...pairs.values()], ideal = Math.max(55, Math.sqrt(W * H / Math.max(n, 1)) * 0.75);
  for (let it = 0; it < 400; it++) {      // a force layout: nodes push apart, links pull, cooling as it goes
    const cool = 1 - it / 400, move = new Map(ids.map(k => [k, {x: 0, y: 0}]));
    for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) {
      const p = pos.get(ids[a]), q = pos.get(ids[b]);
      let dx = p.x - q.x, dy = p.y - q.y, d = Math.hypot(dx, dy) || 0.01;
      const f = ideal * ideal / d / d;
      move.get(ids[a]).x += dx * f; move.get(ids[a]).y += dy * f; move.get(ids[b]).x -= dx * f; move.get(ids[b]).y -= dy * f;
    }
    edges.forEach(([a, b]) => {
      const p = pos.get(a), q = pos.get(b), dx = p.x - q.x, dy = p.y - q.y, d = Math.hypot(dx, dy) || 0.01, f = d / ideal;
      move.get(a).x -= dx * f; move.get(a).y -= dy * f; move.get(b).x += dx * f; move.get(b).y += dy * f;
    });
    ids.forEach(k => {
      const m = move.get(k), p = pos.get(k), d = Math.hypot(m.x, m.y) || 1, step = Math.min(d, 12 * cool + 0.5);
      p.x += m.x / d * step + (W / 2 - p.x) * 0.01; p.y += m.y / d * step + (H / 2 - p.y) * 0.01;
    });
  }
  const xs = ids.map(k => pos.get(k).x), ys = ids.map(k => pos.get(k).y);   // fitted to the card
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  ids.forEach(k => { const p = pos.get(k);
    p.x = 50 + (x1 > x0 ? (p.x - x0) / (x1 - x0) : 0.5) * (W - 100); p.y = 24 + (y1 > y0 ? (p.y - y0) / (y1 - y0) : 0.5) * (H - 48); });
  const made = {ids, pos, W, H, base: new Map(ids.map(k => [k, {...pos.get(k)}])), pinned: new Set(), view: null,
                springs: [], sig: null, alpha: 0, running: false};
  layouts.set(gi, made);
  if (window.ELK) {   // the blueprint's layout engine: several of its layouts, the one whose links cross least kept
    const elk = new ELK(), graph = options => ({id: "root", layoutOptions: options,
      children: ids.map(k => ({id: k, width: Math.max(30, 7.5 * String(tokName(gi, k)).length + 12), height: 22})),
      edges: edges.map(([a, b], j) => ({id: "e" + j, sources: [a], targets: [b]}))});
    const tries = [140, 180].map(l => ({"elk.algorithm": "stress", "elk.stress.desiredEdgeLength": String(l)}))
      .concat([1, 2, 3, 4].map(seed => ({"elk.algorithm": "force", "elk.force.iterations": "600", "elk.randomSeed": String(seed),
                                          "elk.spacing.nodeNode": "90", "elk.force.repulsion": "8"})));
    Promise.all(tries.map(o => elk.layout(graph(o)).catch(() => null))).then(outs => {
      const crossings = out => {           // pairs of links (as straight lines) that cross, and the closest two nodes
        const at = new Map(out.children.map(c => [c.id, [c.x + c.width / 2, c.y + c.height / 2]]));
        const seg = edges.map(([a, b]) => [at.get(a), at.get(b)]);
        const side = (p, q, r) => Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]));
        let n = 0;
        for (let i = 0; i < seg.length; i++) for (let j = i + 1; j < seg.length; j++) {
          const [p, q] = seg[i], [r, u] = seg[j];
          if (p === r || p === u || q === r || q === u) continue;
          if (side(p, q, r) * side(p, q, u) < 0 && side(r, u, p) * side(r, u, q) < 0) n++;
        }
        return n;
      };
      const best = outs.filter(Boolean).map(out => [crossings(out), out]).sort((x, y) => x[0] - y[0])[0];
      if (!best) return;
      const cs = best[1].children, ox = Math.min(...cs.map(c => c.x)), oy = Math.min(...cs.map(c => c.y));
      const w = Math.max(...cs.map(c => c.x + c.width)) - ox, h = Math.max(...cs.map(c => c.y + c.height)) - oy;
      made.W = Math.max(W, w + 100); made.H = Math.max(H, h + 60);
      cs.forEach(c => {
        const b = {x: c.x - ox + c.width / 2 + (made.W - w) / 2, y: c.y - oy + c.height / 2 + (made.H - h) / 2};
        made.base.set(c.id, b);
        if (!made.pinned.has(c.id)) Object.assign(pos.get(c.id), b);
      });
      made.view = null;
      kick(gi);
    });
  }
  return made;
}
// the nodes pulled by the links held at the time shown, pushed apart, and held loosely to ELK's places: run for a few
// frames when the links change (a graph of tens of nodes: well under a millisecond a frame)
function kick(gi) {
  const lay = layouts.get(gi);
  if (!lay) return;
  lay.alpha = 1;
  if (lay.running) return;
  lay.running = true;
  const step = () => {
    const {ids, pos, base, pinned, springs} = lay, F = new Map(ids.map(k => [k, {x: 0, y: 0}])), L = 140;
    for (let a = 0; a < ids.length; a++) for (let b = a + 1; b < ids.length; b++) {
      const p = pos.get(ids[a]), q = pos.get(ids[b]), dx = p.x - q.x, dy = p.y - q.y, d2 = Math.max(dx * dx + dy * dy, 25);
      if (d2 > 260 * 260) continue;
      const f = 9000 / d2;
      F.get(ids[a]).x += dx * f / Math.sqrt(d2); F.get(ids[a]).y += dy * f / Math.sqrt(d2);
      F.get(ids[b]).x -= dx * f / Math.sqrt(d2); F.get(ids[b]).y -= dy * f / Math.sqrt(d2);
    }
    springs.forEach(([a, b]) => {
      const p = pos.get(a), q = pos.get(b);
      if (!p || !q) return;
      const dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1, f = (d - L) * 0.08 / d;
      F.get(a).x += dx * f; F.get(a).y += dy * f; F.get(b).x -= dx * f; F.get(b).y -= dy * f;
    });
    ids.forEach(k => {
      if (pinned.has(k) || (dragged && dragged.gi === gi && dragged.k === k)) return;
      const p = pos.get(k), b = base.get(k), f = F.get(k);
      f.x += (b.x - p.x) * 0.03; f.y += (b.y - p.y) * 0.03;
      const d = Math.hypot(f.x, f.y), m = Math.min(d, 12) * lay.alpha / (d || 1);
      p.x += f.x * m; p.y += f.y * m;
    });
    lay.alpha *= 0.93;
    drawLinks(now);
    if (lay.alpha > 0.02 && linkGraph) requestAnimationFrame(step); else lay.running = false;
  };
  requestAnimationFrame(step);
}
function fitted(W, H) { return {x: 0, y: 0, w: W, h: H}; }   // the whole graph in view
function tokName(gi, k) {
  for (const i of groups[gi].stores) { const x = stores[i].byK.get(k) || stores[i].byK.get(String(k)); if (x) return x.name; }
  return k;
}
function graphOf(g, gi, held, tok) {
  const lay = layoutOf(gi), {ids, pos, W, H} = lay;  // W, H: ELK's may be larger than the card's
  if (!ids.length) return `<span class="rel">no link written in this run</span>`;
  const on = new Set(), lines = [], count = new Map();
  held.forEach((ls, from) => ls.forEach(([rel, to, whole]) => {
    from = String(from); to = String(to);
    if (from === to || !pos.has(from) || !pos.has(to)) return;
    on.add(from); on.add(to);
    const pair = [from, to].sort().join("|"), j = count.get(pair) || 0;
    count.set(pair, j + 1);
    lines.push([from, to, rel, whole, j]);
  }));
  const sig = [...count.keys()].sort().join(",");   // the nodes move to the links held: a few frames when they change
  if (sig !== lay.sig) { lay.sig = sig; lay.springs = [...count.keys()].map(p => p.split("|")); kick(gi); }
  const v = lay.view || fitted(W, H);
  // names and arrows keep their size on the screen as the view zooms: u, the graph's units to a pixel
  const box = $("links"), u = Math.max(v.w / Math.max(1, box.clientWidth), v.h / Math.max(1, box.clientHeight / groups.length));
  const half = k => [Math.max(30, 7.5 * String(tok(k).name).length + 12) * u / 2, 11 * u];
  const reach = (k, ux, uy) => { const [hw, hh] = half(k); return Math.min(hw / Math.max(Math.abs(ux), 1e-6), hh / Math.max(Math.abs(uy), 1e-6)); };
  const edges = lines.map(([from, to, rel, whole, j]) => {
    const p = pos.get(from), q = pos.get(to), dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1;
    const ux = dx / d, uy = dy / d;                         // from the node's border to the other's, bent apart when
    const bend = (from < to ? 1 : -1) * (14 + 16 * j) * u;   // two links join the same pair
    const r0 = reach(from, ux, uy) + 2 * u, r1 = reach(to, ux, uy) + 3 * u;
    const sx = p.x + ux * r0, sy = p.y + uy * r0, ex = q.x - ux * r1, ey = q.y - uy * r1;
    const mx = (sx + ex) / 2 - uy * bend, my = (sy + ey) / 2 + ux * bend;
    const lx = (sx + 2 * mx + ex) / 4, ly = (sy + 2 * my + ey) / 4;
    return `<path class="edge${whole ? "" : " half"}" d="M${sx},${sy} Q${mx},${my} ${ex},${ey}" marker-end="url(#arrow${gi})"><title>${esc(tok(from).name)} ${esc(rel)} → ${esc(tok(to).name)}${whole ? "" : " (half written)"}</title></path>` +
      `<text class="elabel" x="${lx}" y="${ly}" style="font-size:${10.5 * u}px; stroke-width:${3 * u}px">${esc(rel)}</text>`;
  }).join("");
  const nodes = ids.map(k => {
    const p = pos.get(k), name = String(tok(k).name), [hw, hh] = half(k);
    return `<g class="node${on.has(k) ? "" : " idle"}" data-g="${gi}" data-k="${esc(k)}"><title>token ${esc(k)}: open its populations on the blueprint</title>` +
      `<rect x="${p.x - hw}" y="${p.y - hh}" width="${2 * hw}" height="${2 * hh}" rx="${6 * u}"></rect><text x="${p.x}" y="${p.y}" style="font-size:${12 * u}px">${esc(name)}</text></g>`;
  }).join("");
  return `<svg data-g="${gi}" viewBox="${v.x} ${v.y} ${v.w} ${v.h}" preserveAspectRatio="xMidYMid meet"><defs><marker id="arrow${gi}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="${9 * u}" markerHeight="${9 * u}" orient="auto-start-reverse">` +
    `<path d="M0,0 L10,5 L0,10 z" fill="var(--soft)"></path></marker></defs>${edges}${nodes}</svg>`;
}
const stemOf = n => n.replace(/(_\d+)+$/, ""), indexOf = n => (n.match(/((_\d+)+)$/) || ["", ""])[1].slice(1).replace(/_/g, ",");
const inImage = new Set(images.map(d => d.stem));
function rateAt(ch, t) { let r = 0; for (const [at, v] of ch) { if (at > t) break; r = v; } return r; }
function givenAt(t) {                      // the inputs on at t, by array: [[stem, [[index, rate], ...]], ...]
  const by = new Map();
  for (const [n, ch] of Object.entries(inputs)) {
    const r = rateAt(ch, t);
    if (r > 0) { const s = stemOf(n); if (!by.has(s)) by.set(s, []); by.get(s).push([indexOf(n), r]); }
  }
  return [...by.entries()].sort((a, b) => a[0] < b[0] ? -1 : 1);
}
const end = DATA.end || Math.max(0, ...world.map(w => w.t), ...marks.map(m => m.t));
const key = w => w.kind + "\u0000" + JSON.stringify(w.id);
const text = v => v === null || v === undefined ? "" : Array.isArray(v) ? v.join(", ") : String(v);
const esc = s => text(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
$("title").textContent = DATA.title || "Replay";
$("sub").textContent = [DATA.condition, DATA.seed === undefined ? "" : "seed " + DATA.seed].filter(Boolean).join(", ");
$("t").max = end;
if (DATA.about) $("about").innerHTML = DATA.about.split(/\n\s*\n/).map(p => `<p>${esc(p)}</p>`).join("");
if (world.some(w => w.kind === "agent"))
  $("legend").innerHTML = `<b style="color:var(--agent)">●</b> the agent, where the world has it. ` +
    `A full ring: a place the network points to, in the colour of its line in the network's card (a dashed ring: the ` +
    `place of a thing it points to). What the network points to is its own reading, not where the agent is.`;

function worldAt(t) {                      // every entity's fields at a time: each change laid over the ones before
  const found = new Map();
  const first = world.length ? world[0].t : 0;
  for (const w of world) {
    // the ground the run starts on (places and the ways between them, given before anything happens) is drawn from 0 s
    if (w.t > t && !(w.t === first && (w.kind === "place" || w.kind === "edge"))) break;
    if (w.kind === "note") continue;
    const e = found.get(key(w)) || {kind: w.kind, id: w.id, fields: {}};
    Object.assign(e.fields, w.fields || {});
    found.set(key(w), e);
  }
  return [...found.values()].filter(e => !e.fields.gone);
}
function valueAt(d, t) {
  let v = d.kind === "flag" ? false : d.kind === "set" ? [] : null;
  for (const [at, value] of d.changes || []) { if (at > t) break; v = value; }
  return v;
}

const places0 = world.filter(w => w.kind === "place" && w.fields && "x" in w.fields);
const xs = places0.map(w => +w.fields.x), ys = places0.map(w => +w.fields.y);
const x0 = Math.min(...xs, 0), x1 = Math.max(...xs, 1), y0 = Math.min(...ys, 0), y1 = Math.max(...ys, 1);
const W = 520, H = Math.max(260, Math.min(520, W * (y1 - y0 + 1) / (x1 - x0 + 1))), PAD = 62;
const px = x => PAD + (x - x0) / Math.max(1e-9, x1 - x0) * (W - 2 * PAD);
const py = y => PAD + (y - y0) / Math.max(1e-9, y1 - y0) * (H - 2 * PAD);
$("scene").setAttribute("viewBox", `0 0 ${W} ${H}`);
if (!places0.length) $("scene").style.display = "none";
if (!world.length) $("worldcard").style.display = "none";   // a protocol with no `world` line: the inputs and the network

{                                           // the most rows the inputs card ever holds, its height reserved for them
  const events = [];                       // one sweep over every change: the arrays on after each time
  for (const [n, ch] of Object.entries(inputs)) for (const [at, r] of ch) events.push([at, stemOf(n), n, r]);
  events.sort((a, b) => a[0] - b[0]);
  const rate = new Map(), on = new Map();  // each input's rate now; each array's number of inputs on
  let most = 1;
  events.forEach(([at, s, n, r], k) => {
    const was = (rate.get(n) || 0) > 0, is = r > 0;
    rate.set(n, r);
    if (was !== is) { const c = (on.get(s) || 0) + (is ? 1 : -1); if (c) on.set(s, c); else on.delete(s); }
    if (k + 1 === events.length || events[k + 1][0] !== at) most = Math.max(most, on.size);
  });
  $("given").style.minHeight = `${most * 30}px`;
}
function drawLinks(t) {
  if (!stores.length) return;
  $("links").innerHTML = groups.map((g, gi) => {   // the links held at t: written since cleared
    const {tokens, held} = heldAt(g, t);
    const tok = k => tokens.get(k) || tokens.get(String(k)) || tokens.get(Number(k)) || {k, name: k, pops: []};
    const head = groups.length > 1 ? `<div class="rel" style="margin-top:6px">${esc(g.stores.map(i => stores[i].label).join("; "))}</div>` : "";
    if (linkGraph) return head + graphOf(g, gi, held, tok);
    const chip = (k, cls) => `<button class="token ${cls || ""}" data-g="${gi}" data-k="${esc(k)}" title="token ${esc(k)}: open its populations on the blueprint">${esc(tok(k).name)}</button>`;
    return head + [...tokens.keys()].sort((a, b) => a - b).map(k => {
      const ls = held.get(k) || [];
      return `<div class="tok${ls.length ? "" : " empty"}">${chip(k)}<span class="rel">token ${esc(k)}</span> ` +
        ls.map(([rel, to, whole]) => `<span class="link${whole ? "" : " half"}" title="${whole ? "" : "half written: one unit of the identity missing"}">` +
          `<span class="rel">${esc(rel)} →</span>${chip(to, "target")}</span>`).join("") + `</div>`;
    }).join("");
  }).join("");
}
function draw(t) {
  const now = worldAt(t), by = k => now.filter(e => e.kind === k);
  const place = new Map(by("place").map(e => [text(e.id), e]));
  const at = id => { const p = place.get(text(id)); return p ? [px(+p.fields.x), py(+p.fields.y)] : null; };
  let s = "";
  for (const e of by("edge")) {
    const a = at(e.fields.a), b = at(e.fields.b);
    if (a && b) s += `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="var(--${e.fields.shut ? "shut" : "line"})"
      stroke-width="${e.fields.shut ? 3 : 5}" ${e.fields.shut ? 'stroke-dasharray="5 6"' : ""} stroke-linecap="round"/>`;
    if (a && b && e.fields.label !== undefined) {   // what the way is: written along it, between the two places
      const vertical = Math.abs(b[1] - a[1]) > Math.abs(b[0] - a[0]);
      s += `<text x="${(a[0] + b[0]) / 2 + (vertical ? 8 : 0)}" y="${(a[1] + b[1]) / 2 + (vertical ? 4 : -8)}" text-anchor="${vertical ? "start" : "middle"}"
        style="fill:var(--soft); font-size:10px">${esc(e.fields.label)}</text>`;
    }
  }
  const agents = by("agent"), things = by("thing"), stack = new Map();
  const thing = new Map(things.map(e => [text(e.id), e]));
  const where = v => place.has(text(v)) ? text(v) : thing.has(text(v)) && !thing.get(text(v)).fields.held
    && place.has(text(thing.get(text(v)).fields.at)) ? text(thing.get(text(v)).fields.at) : null;
  const rings = new Map();                 // a display's value that is a place, or a thing on one: a ring there
  displays.forEach((d, i) => { for (const v of [].concat(valueAt(d, t) || [])) { const w = where(v);
    const ring = COLORS[i % COLORS.length] + (place.has(text(v)) ? "" : " dashed");   // dashed: a thing on the place
    if (w !== null && !(rings.get(w) || []).includes(ring))
      rings.set(w, (rings.get(w) || []).concat(ring)); } });
  for (const [id, e] of place) {
    const [x, y] = at(id);
    (rings.get(id) || []).forEach((r, k) => { const [c, dashed] = r.split(" ");
      s += `<circle cx="${x}" cy="${y}" r="${24 + 5 * k}" fill="none" stroke="${c}" stroke-width="3"${dashed ? ' stroke-dasharray="4 4"' : ""}/>`; });
    s += `<circle cx="${x}" cy="${y}" r="18" fill="var(--panel)" stroke="var(--${e.fields.lit ? "accent" : "soft"})" stroke-width="${e.fields.lit ? 3 : 1.5}"/>`;
    s += `<text x="${x}" y="${y + 4}" text-anchor="middle">${esc(e.fields.label === undefined ? id : e.fields.label)}</text>`;
    if (e.fields.label !== undefined && text(e.fields.label) !== id)   // the place's own id, which displays name
      s += `<text x="${x - 20}" y="${y + 27}" text-anchor="end" style="fill:var(--soft); font-size:10px">${esc(id)}</text>`;
    if (e.fields.note) s += `<text x="${x}" y="${y + 34}" text-anchor="middle" style="fill:var(--soft); font-size:11px">${esc(e.fields.note)}</text>`;
  }
  for (const e of things) {
    const holder = e.fields.held ? agents[0] && at(agents[0].fields.at) : at(e.fields.at);
    if (!holder) continue;
    const k = text(e.fields.held ? "held" : e.fields.at), n = stack.get(k) || 0;
    stack.set(k, n + 1);
    const x = holder[0] + (e.fields.held ? 22 : -22), y = holder[1] - 26 - 16 * n, label = esc(e.fields.label === undefined ? e.id : e.fields.label);
    const w = 12 + 6.4 * label.length;
    s += `<rect x="${x - w / 2}" y="${y - 10}" width="${w}" height="15" rx="4" fill="${e.fields.held ? "var(--agent)" : "var(--panel)"}" stroke="var(--agent)"/>`;
    s += `<text x="${x}" y="${y + 1.5}" text-anchor="middle" style="font-size:11px${e.fields.held ? "; fill:#fff" : ""}">${label}</text>`;
  }
  for (const e of agents) {
    const p = at(e.fields.at);
    if (p) s += `<circle cx="${p[0] + 15}" cy="${p[1] + 15}" r="8" fill="var(--agent)" stroke="var(--panel)" stroke-width="2"/>`;
  }
  $("scene").innerHTML = s;
  const drawn = new Set(["place", "edge", "thing", "agent"]), known = new Set(["x", "y", "label", "a", "b", "shut", "at", "held", "lit", "note", "gone"]);
  let rows = "";
  for (const e of now) {                    // what the page has no drawing for: listed, so that nothing is hidden
    const fields = Object.entries(e.fields).filter(([k]) => !drawn.has(e.kind) || !known.has(k));
    if (fields.length || !drawn.has(e.kind))
      rows += `<tr><td>${esc(e.kind)} ${esc(e.id)}</td><td>${fields.map(([k, v]) => esc(k) + " " + esc(typeof v === "object" ? JSON.stringify(v) : v)).join(", ")}</td></tr>`;
  }
  $("others").innerHTML = rows ? `<table>${rows}</table>` : "";
  const asShown = v => {                   // a place as the scene labels it (with its id), a thing by its label
    const p = place.get(text(v)), e = thing.get(text(v));
    if (p) return p.fields.label === undefined || text(p.fields.label) === text(v) ? text(v) : `${text(p.fields.label)} (place ${text(v)})`;
    return e && e.fields.label !== undefined ? text(e.fields.label) : text(v);
  };
  $("images").className = images.length ? "images" : "";
  if (!$("images").children.length)         // the canvases made once, then redrawn (made anew at each frame, they
                                            // emptied the card for a moment and the page jumped)
    $("images").innerHTML = images.map((d, i) => `<figure><canvas id="image${i}"></canvas>${esc(d.label || d.stem)}</figure>`).join("");
  images.forEach((d, i) => {                // each input of the array a cell, as bright as the rate it is given
    const n = Math.max(1, ...(d.changes || []).map(c => (c[1] || []).length)), v = valueAt(d, t) || [];
    const w = d.width || Math.ceil(Math.sqrt(n)), h = Math.ceil(n / w);
    const cv = $("image" + i), cell = Math.max(4, Math.floor(160 / Math.max(w, h)));
    if (cv.width !== w * cell) cv.width = w * cell;
    if (cv.height !== h * cell) cv.height = h * cell;
    const g = cv.getContext("2d"), top = Math.max(1, ...v);
    g.fillStyle = "#000"; g.fillRect(0, 0, cv.width, cv.height);
    v.forEach((r, k) => { if (r > 0) { const b = Math.round(255 * r / top);
      g.fillStyle = `rgb(${b},${b},${b})`; g.fillRect((k % w) * cell, Math.floor(k / w) * cell, cell, cell); } });
  });
  const on = givenAt(t);
  $("given").innerHTML = on.map(([s, items]) => {
    const rates = [...new Set(items.map(x => Math.round(x[1])))];
    const what = inImage.has(s) ? `${items.length} on (the image)` : items[0][0] === "" ? "on"
      : items.map(x => esc(x[0])).join(", ");
    return `<div class="row"><span>${esc(s)}</span><span class="v" title="${what.replace(/<[^>]*>/g, "")}">${what} <span style="color:var(--soft); font-weight:400">${rates.length === 1 ? rates[0] : Math.min(...rates) + " to " + Math.max(...rates)} Hz</span></span></div>`;
  }).join("") || `<span style="color:var(--soft)">No input on.</span>`;
  $("net").innerHTML = displays.map((d, i) => {
    const v = valueAt(d, t), c = COLORS[i % COLORS.length];
    const shown = d.kind === "flag" ? `<span class="lamp" style="background:${v ? c : "transparent"}"></span>${v ? "on" : "off"}`
      : (v === null || (Array.isArray(v) && !v.length)) ? `<span style="color:var(--soft); font-weight:400">none</span>`
      : [].concat(v).map(x => esc(asShown(x))).join(", ");
    const link = EMBEDDED && d.pops && Object.keys(d.pops).length
      ? `<button class="link" data-i="${i}" title="open on the blueprint the populations of the value shown (all of the display's when none is)">link</button>` : "";
    return `<div class="row"><span><span class="dot" style="background:${c}"></span>${esc(d.label || d.stem)}</span><span class="v">${shown}${link}</span></div>`;
  }).join("") || `<span style="color:var(--soft)">The protocol has no display line.</span>`;
  drawLinks(t);
  let last = -1;
  logLines.forEach((m, k) => { const past = m.t <= t; m.el.className = (past ? "past " : "") + (m.cls || ""); if (past) last = k; });
  if (last >= 0 && last !== shownLast) { logLines[last].el.className += " now"; showInLog(logLines[last].el); }
  else if (last >= 0) logLines[last].el.className += " now";
  shownLast = last;
  $("clock").textContent = (t / 1000).toFixed(2) + " s";
  cursors.forEach(c => c());
}

let shownLast = -1;
function showInLog(el) {                   // the line read in the log's own box: scrollIntoView would move the page too
  const box = $("log"), top = el.offsetTop, bottom = top + el.offsetHeight;   // (and, in an iframe, the page around it)
  if (top < box.scrollTop) box.scrollTop = top;
  else if (bottom > box.scrollTop + box.clientHeight) box.scrollTop = bottom - box.clientHeight;
}
const logLines = world.filter(w => w.kind === "note").map(w => ({t: w.t, text: text(w.id)}))
  .concat(marks.map(m => ({t: m.t, text: m.text, cls: m.kind === "read" ? (m.ok ? "ok" : "bad") : "", head: m.kind === "question"})))
  .sort((a, b) => a.t - b.t);
for (const m of logLines) {
  m.el = document.createElement("div");
  m.el.innerHTML = `<span style="opacity:.6">${(m.t / 1000).toFixed(1)} s</span> ${m.head ? "<b>" + esc(m.text) + "</b>" : esc(m.text)}`;
  m.el.onclick = () => seek(m.t);
  m.el.style.cursor = "pointer";
  $("log").appendChild(m.el);
}

const cursors = [];
displays.forEach((d, i) => {               // one strip a display: where it is on (a flag) or holds a value
  const row = document.createElement("div"), cv = document.createElement("canvas");
  row.className = "strip";
  row.innerHTML = `<span>${esc(d.label || d.stem)}</span>`;
  row.appendChild(cv);
  $("shown").appendChild(row);
  cv.onclick = e => { const r = cv.getBoundingClientRect(); seek((e.clientX - r.left) / r.width * end); };
  cursors.push(() => {
    const w = cv.width = cv.clientWidth, h = cv.height = cv.clientHeight, g = cv.getContext("2d");
    const ch = d.changes || [];
    g.fillStyle = COLORS[i % COLORS.length];
    ch.forEach(([at, v], k) => {
      const on = d.kind === "flag" ? v : Array.isArray(v) ? v.length : v !== null;
      if (on) g.fillRect(at / end * w, 0, Math.max(1, ((k + 1 < ch.length ? ch[k + 1][0] : end) - at) / end * w), h);
    });
    g.fillStyle = getComputedStyle(document.body).color;
    g.fillRect(now / end * w - 1, 0, 2, h);
  });
});

const stems = [...new Set(Object.keys(inputs).map(stemOf))].sort();
stems.forEach(st => {                       // one strip an input (or array of inputs): when it is given
  const names = Object.keys(inputs).filter(n => stemOf(n) === st);
  const row = document.createElement("div"), cv = document.createElement("canvas");
  row.className = "strip";
  row.innerHTML = `<span title="an input">&#9655; ${esc(st)}</span>`;
  row.appendChild(cv);
  $("instrips").appendChild(row);
  cv.onclick = e => { const r = cv.getBoundingClientRect(); seek((e.clientX - r.left) / r.width * end); };
  cursors.push(() => {
    if ($("instrips").hidden) return;       // the inputs' strips: shown when asked (the button `inputs`)
    const w = cv.width = cv.clientWidth, h = cv.height = cv.clientHeight, g = cv.getContext("2d");
    g.fillStyle = "#888";
    for (const n of names) {
      const ch = inputs[n];
      ch.forEach(([at, r], k) => { if (r > 0) g.fillRect(at / end * w, 0, Math.max(1, ((k + 1 < ch.length ? ch[k + 1][0] : end) - at) / end * w), h); });
    }
    g.fillStyle = getComputedStyle(document.body).color;
    g.fillRect(now / end * w - 1, 0, 2, h);
  });
});

// inside the experiment's page (an iframe of its replay card): the time is the page's, both ways, and a display's
// link opens its populations on the page's blueprint. A time that comes from the page is not sent back to it.
const EMBEDDED = window.parent !== window;
const tell = message => { if (EMBEDDED) window.parent.postMessage({replay: true, ...message}, "*"); };
let now = 0, playing = false, before = null;
function seek(t, quiet) { now = Math.max(0, Math.min(end, t)); $("t").value = now; draw(now); if (!quiet) tell({time: now}); }
window.addEventListener("message", e => {
  if (e.source === window.parent && e.data && e.data.replay && typeof e.data.time === "number") seek(e.data.time, true);
});
$("net").addEventListener("click", e => {
  const b = e.target.closest("button.link");
  if (!b) return;
  const d = displays[+b.dataset.i], v = valueAt(d, now);
  const keys = d.kind === "flag" ? [""] : [].concat(v === null ? [] : v).map(text);
  let pops = keys.flatMap(k => d.pops[k] || []);
  if (!pops.length) pops = Object.values(d.pops).flat();
  tell({reveal: pops});
});
if (stores.length) {
  $("linkcard").hidden = false;
  $("linkmode").addEventListener("click", () => {
    linkGraph = !linkGraph;
    $("linkmode").textContent = linkGraph ? "list" : "graph";
    $("links").classList.toggle("graph", linkGraph);
    seek(now, true);
  });
  $("linkhead").textContent = groups.length > 1 ? "Links between tokens" : "Links between tokens (" + stores.map(st => st.label).join("; ") + ")";
  // a node dragged stays where it is put; the background dragged pans, the wheel zooms, a double click resets both
  const svgOf = gi => $("links").querySelector(`svg[data-g="${gi}"]`);
  const viewOf = lay => lay.view || (lay.view = fitted(lay.W, lay.H));
  const toSvg = (svg, e) => new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.getScreenCTM().inverse());
  $("links").addEventListener("mousedown", e => {
    const svg = e.target.closest("svg[data-g]");
    if (!svg || e.button !== 0) return;
    e.preventDefault();
    const n = e.target.closest("g.node"), gi = +svg.dataset.g;
    movedBy = 0;
    if (n) dragged = {gi, k: n.dataset.k};
    else panning = {gi, x: e.clientX, y: e.clientY, view: {...viewOf(layouts.get(gi))}, scale: viewOf(layouts.get(gi)).w / svg.clientWidth};
  });
  window.addEventListener("mousemove", e => {
    if (dragged) {
      const svg = svgOf(dragged.gi), lay = layouts.get(dragged.gi);
      if (!svg || !lay) return;
      const pt = toSvg(svg, e), p = lay.pos.get(dragged.k);
      movedBy += Math.abs(e.movementX) + Math.abs(e.movementY);
      p.x = pt.x; p.y = pt.y;
      lay.pinned.add(dragged.k);
      drawLinks(now);
    } else if (panning) {
      const lay = layouts.get(panning.gi), v = viewOf(lay);
      v.x = panning.view.x - (e.clientX - panning.x) * panning.scale;
      v.y = panning.view.y - (e.clientY - panning.y) * panning.scale;
      drawLinks(now);
    }
  });
  window.addEventListener("mouseup", () => { dragged = null; panning = null; });
  $("links").addEventListener("wheel", e => {
    const svg = e.target.closest("svg[data-g]");
    if (!svg) return;
    e.preventDefault();
    const lay = layouts.get(+svg.dataset.g), v = viewOf(lay), pt = toSvg(svg, e), f = Math.exp(e.deltaY * 0.0015);
    v.x = pt.x - (pt.x - v.x) * f; v.y = pt.y - (pt.y - v.y) * f; v.w *= f; v.h *= f;
    drawLinks(now);
  }, {passive: false});
  $("links").addEventListener("dblclick", e => {
    const svg = e.target.closest("svg[data-g]");
    if (!svg || e.target.closest("g.node")) return;
    const lay = layouts.get(+svg.dataset.g);
    lay.view = null; lay.pinned.clear();
    lay.ids.forEach(k => Object.assign(lay.pos.get(k), lay.base.get(k)));
    lay.sig = null;
    drawLinks(now);
  });
  $("links").addEventListener("click", e => {
    const b = e.target.closest("button.token, g.node");
    if (!b || (b.matches("g.node") && movedBy > 3)) return;
    const g = groups[+b.dataset.g], x = g && g.stores.map(i => stores[i].byK.get(b.dataset.k)).find(Boolean);
    if (x && x.pops.length) tell({reveal: x.pops});
  });
}
function frame(ts) {
  if (!playing) return;
  if (before !== null) seek(now + (ts - before) * +$("speed").value);
  before = ts;
  if (now >= end) { playing = false; $("play").textContent = "Play"; return; }
  requestAnimationFrame(frame);
}
$("play").onclick = () => {
  playing = !playing; before = null; $("play").textContent = playing ? "Pause" : "Play";
  if (playing) { if (now >= end) seek(0); requestAnimationFrame(frame); }
};
$("t").oninput = () => seek(+$("t").value);
if (!stems.length) $("more").hidden = true;
$("more").onclick = () => { $("instrips").hidden = !$("instrips").hidden; draw(now); };
document.onkeydown = e => { if (e.key === " ") { e.preventDefault(); $("play").click(); }
  if (e.key === "ArrowRight") seek(now + 250); if (e.key === "ArrowLeft") seek(now - 250); };
window.onresize = () => draw(now);
seek(0, true);
</script></body></html>
"""


if __name__ == "__main__":
    main()
