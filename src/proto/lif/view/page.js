// The page of an experiment (motifs.html): one time for the blueprint, the replay's cards, the score and the scene's
// cards. `D` is the page's data, `current` the run shown, `now` the time shown (ms), `setNow` changes it.
// The data comes compressed (`deflated`: JSON, deflate, then base64), and each run's activity apart (`blobs`: every
// population's bytes in the order of its `names`): inflated once as the page opens, each population's bytes then a
// view of them (`bytes`).
const inflate = async b64 => new Uint8Array(await new Response((await (await fetch("data:application/octet-stream;base64," + b64)).blob())
  .stream().pipeThrough(new DecompressionStream("deflate"))).arrayBuffer());
const P = JSON.parse(document.getElementById("data").textContent);
const D = P && typeof P.deflated === "string" ? JSON.parse(new TextDecoder().decode(await inflate(P.deflated))) : P;
for (const r of D.runs || []) {
  const a = r.activity;
  if (!a || typeof a.packed !== "number") continue;
  const raw = await inflate(P.blobs[a.packed]);
  a.bytes = {};
  a.names.forEach((n, k) => { a.bytes[n] = raw.subarray(k * a.n, (k + 1) * a.n); });
  delete a.packed;
}
const $ = id => document.getElementById(id);
const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const escHtml = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch { /* none */ } } };
let current = 0, now = 0, layout = null, view = "circuit";
let bp = null, replay = null, items = [];
const run = () => D.runs[current];

// ---- the header: what the page shows, its runs, its views ----
const heading = D.heading || D.title || "Motifs of the spiking core, step by step";
document.title = D.id ? `${D.id} ${heading}` : heading;
$("heading").innerHTML = (D.id ? `<b>${escHtml(D.id)}</b> ` : "") + escHtml(heading);
$("heading").title = heading;
if (D.short) { $("shortNote").hidden = false; $("shortNote").textContent = `Short version: ${D.short}`; }
function drawRuns() {
  const host = $("runs"), groups = [...new Set(D.runs.map(r => r.group || ""))];
  if (D.runs.length < 2) { host.hidden = true; return; }
  if (D.runs.length <= 4 && D.runs.reduce((n, r) => n + r.name.length, 0) < 70) {
    host.innerHTML = D.runs.map((r, i) => `<button data-i="${i}">${escHtml(r.name)}</button>`).join("");
    host.onclick = ev => { const b = ev.target.closest("button"); if (b) select(+b.dataset.i); };
    return;
  }
  host.innerHTML = `<select aria-label="The run shown">${groups.map(g => `<optgroup label="${escHtml(g || "runs")}">` + D.runs.map((r, i) => (r.group || "") === g
    ? `<option value="${i}">${escHtml(r.name)}</option>` : "").join("") + "</optgroup>").join("")}</select>`;
  host.firstChild.onchange = ev => select(+ev.target.value);
}
function viewsOf(r) {
  return [...(r.blueprint ? [["circuit", "Circuit"]] : []), ...(hasScene(r) ? [["scenes", "Scene"]] : []),
    ...(r.lines && r.windows ? [["rates", "Rates and leaks", (r.windows[0] || { leaks: [] }).leaks.length]] : []),
    ...(Object.keys(D.sources || {}).length ? [["sources", "Sources"]] : [])];
}
function show(name) {
  view = name;
  $("work").hidden = name !== "circuit";
  for (const id of ["scenes", "rates", "sources"]) $(id).hidden = name !== id;
  $("time").hidden = name === "rates" || name === "sources";
  $("full").hidden = name !== "circuit";
  if (name !== "circuit") solo(false);
  for (const b of $("views").children) { b.classList.toggle("on", b.dataset.view === name); b.setAttribute("aria-pressed", b.dataset.view === name); }
  if (name === "scenes") sceneAll(run());
  if (name === "rates") rateCard(run());
  if (name === "circuit" || name === "scenes") { drawScore(); moveTime(); }
}
$("views").onclick = ev => { const b = ev.target.closest("button"); if (b) show(b.dataset.view); };

// ---- a run chosen ----
function select(i) {
  const first = !bp && !replay && !items.length;
  current = i;
  const r = run(), views = viewsOf(r);
  play(false);
  $("size").textContent = [(r.summary || "").match(/[\d,]+ populations, [\d,]+ neurons/)?.[0].replace(/\d+/g, n => (+n).toLocaleString("en")).replace(", ", " · "),
    D.seed === undefined ? null : `seed ${D.seed}`].filter(Boolean).join(" · ");
  for (const b of $("runs").querySelectorAll("button")) b.classList.toggle("on", +b.dataset.i === i);
  if ($("runs").firstChild && $("runs").firstChild.tagName === "SELECT") $("runs").firstChild.value = i;
  $("views").innerHTML = views.map(([id, name, n]) => `<button data-view="${id}">${name}${n ? ` <span class="n">${n}</span>` : ""}</button>`).join("");
  $("views").hidden = views.length < 2;
  drawAbout(r);
  if (first || r.binding || now >= r.end) now = opening(r);
  drawReplay(r); drawBlueprint(r); drawList(); buildScore(r);
  $("slide").max = r.end; $("slide").hidden = !$("score").hidden;
  $("ask").hidden = !questions(r).length;
  sceneRun(r);
  show(views.some(v => v[0] === view) ? view : views[0][0]);
  setNow(now);
}
// the time a run opens at: its first question (before, the network is mostly at rest); a question answered, for a binding
function opening(r) {
  const q = r.phases.find(isAsk);
  if (r.binding && q) return q.end - 60;
  if (r.fact_graph) return 0;
  const shown = r.phases.find(p => p.inputs && p.inputs.some(n => n !== "tonic"));  // no question: the first inputs given
  return questions(r)[0] ?? (shown ? Math.min(shown.start + 100, (shown.start + shown.end) / 2) : 0);
}
function questions(r) {
  const marks = ((r.replay || {}).marks || []).filter(m => m.kind === "question").map(m => m.t);
  return marks.length ? marks : r.phases.filter(isAsk).map(p => p.start);
}
function drawAbout(r) {
  const p = t => t ? `<p>${escHtml(t)}</p>` : "";
  $("aboutText").innerHTML = `<h2>${$("heading").innerHTML}</h2>${p(D.description)}<h3>This run</h3>${p(r.summary)}` +
    p(r.expect && (r.expect.length > 900 ? r.expect.slice(0, 900) + "… (all of them under “What happened”)" : r.expect)) + p(D.meta) +
    `<h3>The page</h3><p>One time for everything: play it, or click and drag in the score at the bottom, where each group of parts has a thin row per part
    (brighter: its highest rate is higher; from 80 Hz the brightest). Click a group for its named rows, a name for the part's details. Space plays and stops,
    the left and right arrows move the time by a tenth of a second (a second with Shift).</p>` +
    (bpHelp ? `<h3>The blueprint</h3><p>Zoomed out, a part is a plain node lit by its rate; named are the part chosen, the one under the pointer with its neighbours, and the parts firing well above their own median.</p>${p(bpHelp)}` : "");
}
let bpHelp = "";
$("about").onclick = () => $("aboutBox").showModal();
$("aboutBox").addEventListener("click", ev => { if (ev.target === $("aboutBox")) $("aboutBox").close(); });

// ---- the moment: the world, what the network holds, the inputs, the links, the log (replay.js) ----
// a run of several agents is a run of the page per agent, its blueprint under the names of the agent's own circuit: the
// replay names populations as the run does (`a_found`), so the agent's are taken and their prefix dropped
function ownPops(r, pops) {
  if (!r.agent) return pops;
  const p = r.agent + "_";
  return pops.filter(n => n.startsWith(p)).map(n => n.slice(p.length));
}
function ownNames(r, names) {
  if (!r.agent || !names) return names;
  const p = r.agent + "_", out = {};
  for (const [n, v] of Object.entries(names)) if (n.startsWith(p)) out[n.slice(p.length)] = v;
  return out;
}
let foldOpen = null;  // the fold opened by the user, kept from a run to the next
function drawReplay(r) {
  if (replay) { replay.destroy(); replay = null; }
  const host = $("replay");
  host.innerHTML = ""; $("legend").textContent = "";
  $("moment").classList.toggle("alone", !r.replay);
  if (!r.replay) return;
  host.innerHTML = `<div id="worldcard"><svg id="scene" aria-label="the world at the time shown"></svg><div id="others"></div></div>
    <div id="holds"><div id="net"></div><div id="images"></div></div>
    <div id="folds"><button data-fold="inputsFold">Inputs</button><button data-fold="linkcard">Links</button><button data-fold="logFold">What happened</button></div>
    <div id="inputsFold" class="fold" hidden><div id="given"></div></div>
    <div id="linkcard" class="fold" hidden><div class="meta"><span id="linkhead"></span><button id="linkmode" class="link" title="the links as a list (a row a token) or as a graph (a node a token, an arrow a link)">graph</button></div><div id="links"></div></div>
    <div id="logFold" class="fold" hidden><div id="log"></div></div>`;
  replay = Replay(Object.fromEntries(["worldcard", "scene", "legend", "others", "images", "given", "net", "linkcard", "linkhead", "linkmode",
    "links", "log"].map(id => [id, $(id)])), r.replay, { onTime: t => setNow(t), tall: 300, row: 62, colors: displayColours(),
    onReveal: r.blueprint ? pops => { show("circuit"); if (bp) bp.reveal(ownPops(r, pops)); } : null });
  $("holds").hidden = !replay.displays.length && !replay.images.length;
  $("net").hidden = !replay.displays.length;
  const has = { inputsFold: replay.stems.length, linkcard: replay.links, logFold: replay.log.length };
  const fold = id => {
    for (const b of $("folds").children) { const on = b.dataset.fold === id; b.classList.toggle("on", on); b.setAttribute("aria-expanded", on); $(b.dataset.fold).hidden = !on; }
    if (id && replay) replay.draw(now);
  };
  for (const b of $("folds").children) {
    b.hidden = !has[b.dataset.fold];
    b.onclick = () => { foldOpen = b.classList.contains("on") ? "" : b.dataset.fold; fold(foldOpen); };
  }
  // nothing else to see in the panel: what happened is opened
  fold(foldOpen && has[foldOpen] ? foldOpen : foldOpen === null && !replay.world && !replay.displays.length && has.logFold ? "logFold" : "");
}
const displayColours = () => css("--tracks").split(",").map(c => c.trim());

// ---- the blueprint, and the list of its parts ----
function drawBlueprint(r) {
  if (bp) { bp.destroy(); bp = null; }
  items = []; bpHelp = "";
  if (!r.blueprint) return;
  bp = Blueprint($("bpRoot"), r.blueprint, { lesion: r.blueprint_lesion, activity: r.activity, phases: r.phases, end: r.end, time: now,
    onTime: setNow, side: $("side"), onChoose: marked, names: r.replay && ownNames(r, r.replay.names) });
  items = bp.items; bpHelp = bp.help;
  for (const it of items) it.found = [it.name, it.full, ...it.raws.flatMap(n => [n.name, ...n.pops])].join(" ").toLowerCase();
  drawAbout(r);
}
const grouped = () => { const m = new Map(); for (const it of items) m.set(it.group, (m.get(it.group) || []).concat(it)); return m; };
function drawList() {
  $("list").innerHTML = [...grouped()].map(([g, its]) => `<section><h3>${escHtml(g)}</h3>${its.map(it =>
    `<button data-key="${escHtml(it.key)}" title="${escHtml(it.full)}"><i></i><span>${escHtml(it.name)}</span></button>`).join("")}</section>`).join("") + `<p id="nothing" class="meta" hidden>No part matches.</p>`;
  const rows = new Map([...$("list").querySelectorAll("button")].map(b => [b.dataset.key, b]));
  for (const it of items) { it.row = rows.get(it.key); it.dot = it.row.firstChild; it.shade = -1; }
  $("find").placeholder = bp && bp.units === "nodes" ? "Find a line or population" : "Find a part or population";
  filterList();
}
function filterList() {
  const q = $("find").value.trim().toLowerCase();
  for (const it of items) it.row.hidden = !!q && !it.found.includes(q);
  for (const s of $("list").querySelectorAll("section")) s.hidden = ![...s.querySelectorAll("button")].some(b => !b.hidden);
  $("nothing").hidden = !items.length || items.some(it => !it.row.hidden);
}
$("find").addEventListener("input", filterList);
$("find").addEventListener("keydown", ev => { const it = ev.key === "Enter" && items.find(it => !it.row.hidden); if (it) bp.choose(it.key); });
$("list").onclick = ev => { const b = ev.target.closest("button"); if (b && bp) bp.choose(b.dataset.key); };
function marked(key) {  // the part chosen, in the list and in the score
  for (const it of items) {
    it.row.classList.toggle("on", it.key === key);
    if (it.key === key) it.row.scrollIntoView({ block: "nearest" });
  }
  if (key) requestAnimationFrame(() => {  // its details in view, once written
    const panel = $("moment").getBoundingClientRect(), side = $("side").getBoundingClientRect();
    if (side.top > panel.top + panel.height * .55) $("moment").scrollTop += side.top - panel.top - panel.height * .3;
  });
  for (const b of $("groups").querySelectorAll("button.r")) b.classList.toggle("on", b.dataset.key === key);
}

// ---- the score: the displays' tracks, then a row per part over the whole run, drawn once per width and theme ----
const opened = new Set();  // the groups opened, by name
let shownInputs = false, tracks = [], ramp = [], groupsOf = new Map();
const spansOf = (changes, end) => {  // where a display holds something: [from, to], cut where its value changes
  const out = [];
  (changes || []).forEach(([t, v], k) => {
    if (v === null || v === false || (Array.isArray(v) && !v.some(Boolean))) return;
    out.push([t, k + 1 < changes.length ? changes[k + 1][0] : end]);
  });
  return out;
};
function inputSpans(r, stem) {
  const on = [];
  for (const [n, ch] of Object.entries(replay.inputs)) if (replay.stemOf(n) === stem) on.push(...spansOf(ch.map(([t, v]) => [t, v > 0]), r.end));
  return on;
}
function buildScore(r) {
  tracks = [];
  const marks = ((r.replay || {}).marks || []);
  if (marks.length) tracks.push({ name: "Questions and answers", title: "a line where a question starts; an answer as expected in green, otherwise in red", marks });
  if (replay) {
    replay.displays.forEach((d, i) => tracks.push({ name: replay.brief(d), title: d.label || d.stem, spans: spansOf(d.changes, r.end), colour: replay.colors[i % replay.colors.length] }));
    replay.images.forEach(d => tracks.push({ name: replay.brief(d), title: d.label || d.stem, spans: spansOf(d.changes, r.end), colour: null }));
    for (const s of replay.stems) tracks.push({ name: s, title: `the inputs ${s}`, spans: inputSpans(r, s), colour: null, input: true });
  }
  $("inputTracks").hidden = !tracks.some(t => t.input);
  groupsOf = new Map([...grouped()].filter(([, its]) => its.some(it => it.series)));
  if (items.length <= 12) for (const g of groupsOf.keys()) opened.add(g);
  $("score").hidden = !groupsOf.size && !tracks.length;
  $("grip").hidden = $("score").hidden;
  $("unfold").hidden = !groupsOf.size;
}
const NAMES = () => parseInt(getComputedStyle($("score")).getPropertyValue("--names"));
const plotWidth = () => Math.max(50, $("rows").clientWidth - NAMES());
function sheet(cv, w, h) {  // a canvas at the size it is shown at
  const dpr = window.devicePixelRatio || 1;
  cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cv.style.height = h + "px";
  const ctx = cv.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return ctx;
}
function shades(it, w) {  // the ramp's step of each pixel: the highest rate of the bins under it
  if (it.shades && it.shades.length === w) return it.shades;
  const s = it.series, out = new Uint8Array(w), end = run().end, bin = run().activity.bin, most = ramp.length - 1;
  for (let x = 0; x < w; x++) {
    let v = 0;
    const from = Math.floor(x / w * end / bin), to = Math.max(from + 1, Math.floor((x + 1) / w * end / bin));
    for (let i = from; i < to && i < s.length; i++) if (s[i] > v) v = s[i];
    out[x] = Math.round(Math.min(1, v / 80) * most);
  }
  return (it.shades = out);
}
function drawScore() {
  ramp = css("--ramp").split(",").map(c => c.trim());
  if ($("score").hidden || $("time").hidden) return;
  const w = plotWidth(), end = run().end, shown = tracks.filter(t => !t.input || shownInputs);
  $("tracks").innerHTML = shown.map(t => `<div class="track"><span title="${escHtml(t.title || t.name)}">${escHtml(t.name)}</span><canvas></canvas></div>`).join("");
  shown.forEach((t, k) => {
    const g = sheet($("tracks").children[k].lastChild, w, 12);
    if (t.marks) for (const m of t.marks) { g.fillStyle = m.kind === "read" ? css(m.ok ? "--good" : "--bad") : css("--ink"); g.fillRect(m.t / end * w - 1, m.kind === "read" ? 3 : 0, 2, m.kind === "read" ? 9 : 12); }
    else { g.fillStyle = t.colour || css("--muted"); for (const [from, to] of t.spans) g.fillRect(from / end * w, 1, Math.max(1, (to - from) / end * w - .6), 10); }
  });
  const chosen = bp && bp.chosen();
  $("groups").innerHTML = [...groupsOf].map(([g, its]) => `<div class="grp${opened.has(g) ? " open" : ""}"><div><button data-group="${escHtml(g)}" aria-expanded="${opened.has(g)}" title="${escHtml(g)}: ${opened.has(g) ? "back to thin rows" : "a named row per part"}">${opened.has(g) ? "▾" : "▸"} ${escHtml(g)} <span class="meta">${its.length}</span></button>${
    opened.has(g) ? its.map(it => `<button class="r${it.key === chosen ? " on" : ""}" data-key="${escHtml(it.key)}" title="${escHtml(it.full)}">${escHtml(it.name)}</button>`).join("") : ""}</div><div><canvas></canvas></div></div>`).join("");
  [...groupsOf].forEach(([g, its], k) => {
    const open = opened.has(g), h = open ? 18 : Math.max(2, Math.ceil(20 / its.length));
    const ctx = sheet($("groups").children[k].querySelector("canvas"), w, h * its.length);
    ctx.fillStyle = ramp[0]; ctx.fillRect(0, 0, w, h * its.length);
    its.forEach((it, row) => {
      const s = shades(it, w), thick = open ? h - 2 : Math.max(1, h > 3 ? h - 1 : h);
      for (let x = 0, from = 0; x < w; x = from) {
        while (from < w && s[from] === s[x]) from++;
        if (s[x]) { ctx.fillStyle = ramp[s[x]]; ctx.fillRect(x, row * h + (open ? 1 : 0), from - x, thick); }
      }
      if (open) { ctx.fillStyle = css("--field"); ctx.fillRect(0, (row + 1) * h - 1, w, 1); }
    });
  });
  $("unfold").textContent = [...groupsOf.keys()].every(g => opened.has(g)) ? "Fold all rows" : "Open all rows";
  $("inputTracks").classList.toggle("on", shownInputs);
}
$("groups").addEventListener("click", ev => {
  const b = ev.target.closest("button");
  if (!b) return;
  if (b.dataset.key) { if (bp) { show("circuit"); bp.choose(b.dataset.key); } return; }
  opened.has(b.dataset.group) ? opened.delete(b.dataset.group) : opened.add(b.dataset.group);
  drawScore(); moveTime();
  const at = [...groupsOf.keys()].indexOf(b.dataset.group);
  $("groups").children[at].scrollIntoView({ block: "nearest" });
});
$("unfold").onclick = () => {
  const all = [...groupsOf.keys()].every(g => opened.has(g));
  for (const g of groupsOf.keys()) all ? opened.delete(g) : opened.add(g);
  drawScore(); moveTime();
};
$("inputTracks").onclick = () => { shownInputs = !shownInputs; drawScore(); moveTime(); };
// a click or a drag in the score sets the time; over it, the part and its rate there
const timeUnder = ev => { const r = $("rows").getBoundingClientRect(), n = NAMES(); return (ev.clientX - r.left - n) / (r.width - n) * run().end; };
let scrubbing = false;
$("rows").addEventListener("pointerdown", ev => {
  if (ev.button !== 0 || timeUnder(ev) < 0 || ev.target.closest("button")) return;
  scrubbing = true; $("rows").setPointerCapture(ev.pointerId); setNow(timeUnder(ev)); ev.preventDefault();
});
$("rows").addEventListener("pointermove", ev => {
  const t = timeUnder(ev);
  if (scrubbing) setNow(t);
  const cv = ev.target.closest(".grp canvas"), hint = $("hint");
  if (!cv || scrubbing || t < 0) { hint.style.display = "none"; return; }
  const its = [...groupsOf.values()][[...$("groups").children].indexOf(cv.closest(".grp"))], r = cv.getBoundingClientRect();
  const it = its[Math.min(its.length - 1, Math.max(0, Math.floor((ev.clientY - r.top) / r.height * its.length)))];
  hint.textContent = `${it.name}, ${(t / 1000).toFixed(1)} s: ${it.series[Math.floor(t / run().activity.bin)] || 0} Hz`;
  hint.style.display = "block";
  hint.style.left = Math.min(ev.clientX + 14, window.innerWidth - hint.offsetWidth - 6) + "px"; hint.style.top = ev.clientY - 34 + "px";
});
$("rows").addEventListener("pointerleave", () => { $("hint").style.display = "none"; });
for (const type of ["pointerup", "pointercancel"]) $("rows").addEventListener(type, () => { scrubbing = false; });
$("grip").addEventListener("pointerdown", ev => {  // the score's height
  const y = ev.clientY, h = $("score").offsetHeight;
  $("grip").setPointerCapture(ev.pointerId); $("grip").classList.add("on"); ev.preventDefault();
  $("grip").onpointermove = e => { $("score").style.maxHeight = Math.max(60, Math.min(window.innerHeight - 260, h + y - e.clientY)) + "px"; };
  $("grip").onpointerup = $("grip").onpointercancel = () => { $("grip").onpointermove = null; $("grip").classList.remove("on"); store.set("proto-score", $("score").style.maxHeight); };
});
if (store.get("proto-score")) $("score").style.maxHeight = store.get("proto-score");

// ---- the time ----
function setNow(t) {
  const r = run();
  now = Math.max(0, Math.min(r.end - 1, t));
  if (view === "circuit") {
    if (bp) bp.setTime(now);
    if (replay) replay.draw(now);
    const steps = ramp.length - 1;
    if (bp && r.activity) for (const it of items) {
      const k = Math.round(bp.level(it, now) * steps);
      if (k !== it.shade) { it.shade = k; it.dot.style.background = ramp[k]; }
    }
  }
  if (view === "scenes") sceneTime(r);
  moveTime();
}
function moveTime() {  // the clock, the line over the score, the last event
  const r = run(), log = replay ? replay.log : [];
  $("clock").textContent = `${(now / 1000).toFixed(1)} s`;
  $("slide").value = now;
  if (!$("score").hidden) $("nowline").style.left = `calc(var(--names) + ${now / r.end} * (100% - var(--names)))`;
  let last = null;
  for (const m of log) { if (m.t > now) break; last = m; }
  const phase = r.phases.find(p => now >= p.start && now < p.end), label = phase ? phase.label : "";
  $("event").innerHTML = (last ? `<span class="${last.cls || ""}">${escHtml(last.text)}</span> <span class="meta">${((now - last.t) / 1000).toFixed(1)} s ago</span>` : "") +
    (!last || !log.length ? `<span class="meta">${last ? " · " : ""}Phase: ${escHtml(label.slice(0, 160))}</span>` : "");
  $("event").title = `phase: ${label.slice(0, 400)}`;
}
let playing = 0;
function play(on) {
  if (playing) cancelAnimationFrame(playing);
  playing = 0;
  $("play").textContent = on ? "Pause" : "Play";
  if (!on) return;
  if (now >= run().end - 2) now = 0;
  let was = performance.now();
  const step = at => {
    const t = now + Math.min(200, at - was) * +$("speed").value;
    was = at;
    setNow(t);
    if (t >= run().end - 1) return play(false);
    playing = requestAnimationFrame(step);
  };
  playing = requestAnimationFrame(step);
}
$("play").onclick = () => play(!playing);
$("slide").oninput = ev => setNow(+ev.target.value);
$("prev").onclick = () => setNow([...run().phases].reverse().find(p => p.start < now - 1)?.start ?? 0);
$("next").onclick = () => { const p = run().phases.find(p => p.start > now + 1); if (p) setNow(p.start); };
$("ask").onclick = () => { const q = questions(run()); setNow(q.find(t => t > now + 1) ?? q[0]); };
document.addEventListener("keydown", ev => {
  if (ev.key === "Escape" && document.body.classList.contains("solo")) solo(false);
  if (ev.ctrlKey || ev.altKey || ev.metaKey || $("time").hidden || $("aboutBox").open || ev.target.closest("input, select, textarea, dialog")) return;
  if (ev.key === " ") { ev.preventDefault(); if (ev.target.blur) ev.target.blur(); play(!playing); }
  if (ev.key === "ArrowLeft" || ev.key === "ArrowRight") { ev.preventDefault(); setNow(now + (ev.key === "ArrowLeft" ? -1 : 1) * (ev.shiftKey ? 1000 : 100)); }
});

// ---- the blueprint alone, the theme, the window's size ----
function solo(on) {
  if (document.body.classList.contains("solo") === on) return;
  document.body.classList.toggle("solo", on);
  $("full").textContent = on ? "Leave full screen" : "Full screen";
  if (on && document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {});
  if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => {});
  if (!on) { drawScore(); moveTime(); }
}
$("full").onclick = () => solo(!document.body.classList.contains("solo"));
document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) solo(false); });
const nameTheme = () => { $("theme").textContent = document.documentElement.dataset.theme === "dark" ? "Light" : "Dark"; };
nameTheme();
$("theme").onclick = () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = theme; store.set("proto-theme", theme); nameTheme();
  drawReplay(run()); buildScore(run()); drawScore();
  for (const it of items) it.shade = -1;
  if (bp) bp.redraw();
  if (view === "scenes") sceneAll(run());
  if (view === "rates") rateCard(run());
  setNow(now);
};
let sizing = 0;
window.addEventListener("resize", () => { cancelAnimationFrame(sizing); sizing = requestAnimationFrame(() => { drawScore(); if (view === "scenes") sceneAll(run()); setNow(now); }); });

// ---- the rates by line and the leaks, over a window (the whole run, or a read's) ----
let rateRun = null;
function rateCard(r) {
  const pick = $("rateWindow");
  if (!r.lines || !r.windows) return;
  if (rateRun !== r) {
    pick.innerHTML = r.windows.map((w, k) => `<option value="${k}">${escHtml(w.label)} (${Math.round(w.t0)} to ${Math.round(w.t1)} ms)${w.leaks.length ? ` · ${w.leaks.length} leak${w.leaks.length > 1 ? "s" : ""}` : ""}</option>`).join("");
    rateRun = r;
  }
  const w = r.windows[+pick.value || 0], filter = $("rateFilter").value.trim().toLowerCase(), quiet = $("rateQuiet").checked, heat = css("--heat");
  const chip = (v, n) => `<span class="chip" style="background:rgba(${heat},${(0.05 + 0.6 * Math.min(1, v / 150)).toFixed(3)})">${n}</span>`;
  const link = n => `<a href="#" data-name="${escHtml(n)}">${escHtml(n)}</a>`, families = w.families || w.leaks.map((l, i) => ({ name: l[0], rows: [i], top: l[1] }));
  const most = Math.max(1, ...families.map(f => f.top)), open = new Set([...document.querySelectorAll("#rateLeaks details[open]")].map(d => d.dataset.name));
  $("rateLeaks").innerHTML = w.leaks.length ? families.map(f => `<details class="family" data-name="${escHtml(f.name)}"${open.has(f.name) ? " open" : ""}><summary><b title="${escHtml(f.name)}">${escHtml(f.name)}</b><span class="meta">${f.rows.length} gate${f.rows.length > 1 ? "s" : ""}</span><span class="bar"><i style="width:${(100 * f.top / most).toFixed(0)}%"></i></span><span>up to ${f.top} Hz</span></summary>
    <table><tr><th>gate</th><th>relays</th><th>while shut</th><th>source</th><th>its rate</th><th>hold (mV)</th></tr>${f.rows.map(i => w.leaks[i]).map(([g, out, o, src, rate, hold]) =>
      `<tr><td>${link(g)}</td><td>${out} Hz</td><td>${link(o)}</td><td>${link(src)}</td><td>${rate} Hz</td><td>${hold === null ? "?" : hold}</td></tr>`).join("")}</table></details>`).join("")
    : `<span class="ok">No gate leaks over this window.</span>`;
  let k = 0, rows = "";
  r.lines.forEach(line => {
    const groups = line.groups.map(g => ({ g, v: w.rates[k++] }));
    const top = Math.max(...groups.map(x => x.v[2]));
    const hay = (line.text + " " + line.groups.map(g => g.members.join(" ") + " " + g.label).join(" ")).toLowerCase();
    if ((!quiet && top < 1) || (filter && !hay.includes(filter))) return;
    const shown = groups.map(({ g, v }) => {
      const n = g.members.length, title = escHtml(g.members.slice(0, 12).join(", ") + (n > 12 ? ", ..." : ""));
      const text = n === 1 ? `${escHtml(g.label)} ${Math.round(v[0])}` : `${escHtml(g.label)} ${Math.round(v[0])}/${Math.round(v[1])}/${Math.round(v[2])} (×${n})`;
      return `<span title="${title}">${chip(v[2], text)}</span>`;
    }).join(" ");
    rows += `<tr><td class="meta" style="white-space:nowrap">${escHtml(line.file)}:${line.n}</td><td><code>${escHtml(line.text)}</code><div>${shown}</div></td></tr>`;
  });
  $("rateLines").innerHTML = rows ? `<table>${rows}</table>` : `<span class="meta">No line ${filter ? "matches" : "fires"}.</span>`;
}
$("rateLeaks").addEventListener("click", ev => { const a = ev.target.closest("a"); if (a) { ev.preventDefault(); $("rateFilter").value = a.dataset.name; rateCard(run()); } });
for (const [id, type] of [["rateWindow", "change"], ["rateFilter", "input"], ["rateQuiet", "change"]]) $(id).addEventListener(type, () => rateCard(run()));

// ---- the source files, coloured: comments, keywords, the language's primitives, strings, numbers (as the grammars of
// editors/proto-dsl) ----
const KEYWORDS = new Set(("part module in state bus input register lesion for if else def while schedule experiment " +
  "conditions seeds measure pulse wait on off read over above as expect label reset until floor cleared by use " +
  "index default not and or None True False").split(" "));
const PRIMITIVES = new Set("any atleast slow encode decode permute unpermute wta".split(" "));
function colour(text) {
  const esc = escHtml;
  return text.split("\n").map(line => {
    const hash = line.search(/#(?=(?:[^"]*"[^"]*")*[^"]*$)/), code = hash < 0 ? line : line.slice(0, hash);
    const body = code.split(/("[^"]*"|\b\d+(?:\.\d+)?\b|\b[A-Za-z_]\w*\b)/).map(tok =>
      /^"/.test(tok) ? `<span class="s">${esc(tok)}</span>` : /^\d/.test(tok) ? `<span class="n">${tok}</span>`
      : KEYWORDS.has(tok) ? `<span class="k">${tok}</span>` : PRIMITIVES.has(tok) ? `<span class="f">${tok}</span>`
      : esc(tok)).join("");
    return body + (hash < 0 ? "" : `<span class="c">${esc(line.slice(hash))}</span>`);
  }).join("\n");
}
{
  const names = Object.keys(D.sources || {}), bar = $("srcTabs");
  const open = name => { $("srcText").innerHTML = colour(D.sources[name]); for (const b of bar.children) b.classList.toggle("on", b.textContent === name); };
  for (const name of names) { const b = document.createElement("button"); b.textContent = name; b.onclick = () => open(name); bar.appendChild(b); }
  if (names.length) open(names[0]);
}
function start() { drawRuns(); select(0); }
