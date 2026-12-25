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
    """The page, alone in its file: the component that draws it (`proto.lif.view.replay.js`) and the data inside it."""
    from importlib import resources

    script = resources.files("proto.lif.view").joinpath("replay.js").read_text(encoding="utf-8")
    return PAGE.replace("/*REPLAY_JS*/", script).replace("/*DATA*/", json.dumps(data).replace("</", "<\\/"))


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
  --bad:#c0392b; --agent:#b85a00; --shut:#c0392b; --way:#a8a49a; --place:#8d8a82; --on-agent:#fff; }
@media (prefers-color-scheme: dark) { :root { --bg:#17181b; --panel:#202226; --ink:#ececec; --soft:#9a9aa2;
  --line:#3a3c42; --accent:#6ea0ff; --ok:#5fc88f; --bad:#ff7b6b; --agent:#ffab40; --shut:#ff7b6b;
  --way:#6b6e76; --place:#80838c; --on-agent:#17181b; } }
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
#scene { height:360px; }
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
/*REPLAY_JS*/
</script>
<script>
const DATA = /*DATA*/;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
$("title").textContent = DATA.title || "Replay";
$("sub").textContent = [DATA.condition, DATA.seed === undefined ? "" : "seed " + DATA.seed].filter(Boolean).join(", ");
if (DATA.about) $("about").innerHTML = DATA.about.split(/\n\s*\n/).map(p => `<p>${esc(p)}</p>`).join("");
const at = Object.fromEntries(["worldcard", "scene", "legend", "others", "images", "given", "net", "linkcard", "linkhead",
  "linkmode", "links", "log"].map(id => [id, $(id)]));
const replay = Replay(at, DATA, {onTime: t => seek(t), tall: Math.max(260, window.innerHeight * .79 - 195)});
const {displays, inputs, stems, stemOf, end, colors} = replay;
$("t").max = end;
const cursors = [];
function strip(host, label, title, colour, spans) {   // one strip: a row of the footer, filled over [from, to] each
  const row = document.createElement("div"), cv = document.createElement("canvas");
  row.className = "strip";
  row.innerHTML = `<span title="${esc(title)}">${label}</span>`;
  row.appendChild(cv);
  host.appendChild(row);
  cv.onclick = e => { const r = cv.getBoundingClientRect(); seek((e.clientX - r.left) / r.width * end); };
  cursors.push(() => {
    if (host.hidden) return;               // the inputs' strips: shown when asked (the button `inputs`)
    const w = cv.width = cv.clientWidth, h = cv.height = cv.clientHeight, g = cv.getContext("2d");
    g.fillStyle = colour;
    spans.forEach(([from, to]) => g.fillRect(from / end * w, 0, Math.max(1, (to - from) / end * w), h));
    g.fillStyle = getComputedStyle(document.body).color;
    g.fillRect(now / end * w - 1, 0, 2, h);
  });
}
const spansOf = (changes, on) => changes.map(([at, v], k) => [at, k + 1 < changes.length ? changes[k + 1][0] : end, on(v)]).filter(x => x[2]);
displays.forEach((d, i) => strip($("shown"), esc(d.label || d.stem), d.label || d.stem, colors[i % colors.length],
  spansOf(d.changes || [], v => d.kind === "flag" ? v : Array.isArray(v) ? v.length : v !== null)));
stems.forEach(st => strip($("instrips"), "&#9655; " + esc(st), "an input", "#888",
  Object.keys(inputs).filter(n => stemOf(n) === st).flatMap(n => spansOf(inputs[n], r => r > 0))));
let now = 0, playing = false, before = null;
function seek(t) {
  now = Math.max(0, Math.min(end, t));
  $("t").value = now; $("clock").textContent = (now / 1000).toFixed(2) + " s";
  replay.draw(now); cursors.forEach(c => c());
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
$("more").onclick = () => { $("instrips").hidden = !$("instrips").hidden; seek(now); };
document.onkeydown = e => { if (e.key === " ") { e.preventDefault(); $("play").click(); }
  if (e.key === "ArrowRight") seek(now + 250); if (e.key === "ArrowLeft") seek(now - 250); };
window.onresize = () => seek(now);
seek(0);
</script></body></html>
"""


if __name__ == "__main__":
    main()
