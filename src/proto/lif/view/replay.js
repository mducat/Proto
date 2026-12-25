// A run replayed in its world, from the data of `proto.lif.lang.viewer.replay` (`replay_data`): the scene, what the
// network holds (the protocol's displays), the inputs given, the links between tokens and the log of what happened.
// Used by the replay's own page and by an experiment's page (motifs.html), each with its own time bar.
//
//   const r = Replay({scene, legend, others, worldcard, images, given, net, links, linkcard, linkhead, linkmode, log},
//                    DATA, { onTime, onReveal, colors, tall, row });
//   r.draw(t), r.destroy(); r.displays, r.inputs, r.stems, r.end, r.log, r.valueAt(display, t)
// `at`: the elements to draw in, by name; what a page leaves out is not shown. onTime(t): a line of the log clicked;
// onReveal(populations): a display's value or a token to open on the blueprint (no such buttons without it); tall and
// row: the scene's height at most, and a row of places' height, in pixels.
function Replay(at_, DATA, options = {}) {
const $ = id => at_[id] || (at_[id] = document.createElement("div"));
const COLORS = options.colors || ["#2f6fde", "#8e44ad", "#16a085", "#d35400", "#c2185b", "#5d7a00", "#00838f", "#795548"];
const onTime = options.onTime || (() => {}), onReveal = options.onReveal || null;
const heard = [], listen = (type, f) => { window.addEventListener(type, f); heard.push([type, f]); };
let now = 0;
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
// a display's label without what it says in parentheses (there whole on hover)
const brief = d => String(d.label || d.stem).replace(/ \(.*\)$/, "");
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
if (world.some(w => w.kind === "agent"))
  $("legend").innerHTML = `<b style="color:var(--agent)">■</b> the agent, where the world has it. ` +
    `An outline: a place the network points to, in the colour of its line in the network's card (dashed: the ` +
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
if (!places0.length) $("scene").style.display = "none";
if (!world.length) $("worldcard").style.display = "none";   // a protocol with no `world` line: the inputs and the network
// the scene is drawn at the size it is shown at, so that its text keeps its size: a place is a box around its name,
// cut to the room there is between two places (its whole name on hover)
const pen = document.createElement("canvas").getContext("2d");
const apart = vs => { const u = [...new Set(vs)].sort((a, b) => a - b); return Math.min(1e9, ...u.slice(1).map((v, i) => v - u[i])); };
const stepX = Math.min(apart(xs), x1 - x0), stepY = Math.min(apart(ys), y1 - y0);
const BOX = 20, SIDE = 6;                  // a place's height; the least room between two places
function geometry() {
  const el = $("scene"), W = Math.max(220, Math.round(el.clientWidth) || 520);
  const rows = (y1 - y0) / (stepY || 1) + 1, cols = (x1 - x0) / (stepX || 1) + 1;
  const H = Math.round(Math.max(110, Math.min(options.tall || 520, rows * (options.row || 84) + 16)));
  const pitch = W / cols, room = pitch - SIDE;
  const left = pitch / 2, top = 38, bottom = 22;
  return {W, H, room, high: (H - top - bottom) / Math.max(1, rows - 1), font: getComputedStyle(el).fontFamily,
          x: v => left + (v - x0) / Math.max(1e-9, x1 - x0) * (W - 2 * left),
          y: v => top + (v - y0) / Math.max(1e-9, y1 - y0) * (H - top - bottom)};
}
// a name cut to `room` pixels at a size: [the text shown, its width]
function cutTo(name, room, size, font) {
  pen.font = `${size}px ${font}`;
  const wide = t => pen.measureText(t).width;
  if (wide(name) <= room) return [name, wide(name)];
  let n = name.length;
  while (n > 1 && wide(name.slice(0, n) + "…") > room) n--;
  return [name.slice(0, n) + "…", wide(name.slice(0, n) + "…")];
}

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
  if (!stores.length || !$("links").offsetParent) return;  // not shown (folded): drawn when it is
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
function sceneAt(t, g, place, at, edges, agents, things, thing) {
  let s = "";
  const nameOf = (e, id) => text(e.fields.label === undefined ? id : e.fields.label);
  const boxes = new Map();                 // each place's name as it is written, and the size of its box
  for (const [id, e] of place) {
    const [name, w] = cutTo(nameOf(e, id), g.room - 12, 13, g.font);
    boxes.set(id, {name, w: Math.max(26, w + 12)});
  }
  for (const e of edges) {
    const a = at(e.fields.a), b = at(e.fields.b);
    if (!a || !b) continue;
    s += `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="var(--${e.fields.shut ? "shut" : "way"})"
      stroke-width="${e.fields.shut ? 2.5 : 2}" ${e.fields.shut ? 'stroke-dasharray="5 5"' : ""} stroke-linecap="round"/>`;
    if (e.fields.label !== undefined) {   // what the way is: written along it, in the room between the two places
      const vertical = Math.abs(b[1] - a[1]) > Math.abs(b[0] - a[0]);
      const between = Math.abs(b[0] - a[0]) - (boxes.get(text(e.fields.a)).w + boxes.get(text(e.fields.b)).w) / 2 - 4;
      const [name] = cutTo(text(e.fields.label), vertical ? g.room / 2 : Math.max(8, between), 11, g.font);
      s += `<text x="${(a[0] + b[0]) / 2 + (vertical ? 6 : 0)}" y="${(a[1] + b[1]) / 2 + (vertical ? 4 : -5)}" text-anchor="${vertical ? "start" : "middle"}"
        style="fill:var(--soft); font-size:11px">${esc(name)}<title>${esc(e.fields.label)}</title></text>`;
    }
  }
  const where = v => place.has(text(v)) ? text(v) : thing.has(text(v)) && !thing.get(text(v)).fields.held
    && place.has(text(thing.get(text(v)).fields.at)) ? text(thing.get(text(v)).fields.at) : null;
  const rings = new Map();                 // a display's value that is a place, or a thing on one: a ring there
  displays.forEach((d, i) => { for (const v of [].concat(valueAt(d, t) || [])) { const w = where(v);
    const ring = COLORS[i % COLORS.length] + (place.has(text(v)) ? "" : " dashed");   // dashed: a thing on the place
    if (w !== null && !(rings.get(w) || []).includes(ring))
      rings.set(w, (rings.get(w) || []).concat(ring)); } });
  const here = new Map();                  // the agents at each place
  for (const a of agents) here.set(text(a.fields.at), (here.get(text(a.fields.at)) || []).concat(text(a.id)));
  for (const [id, e] of place) {
    const [x, y] = at(id), b = boxes.get(id), me = here.get(id), full = nameOf(e, id);
    (rings.get(id) || []).forEach((r, k) => { const [c, dashed] = r.split(" "), o = 3 + 3.5 * k;
      s += `<rect x="${x - b.w / 2 - o}" y="${y - BOX / 2 - o}" width="${b.w + 2 * o}" height="${BOX + 2 * o}" rx="${4 + o}" fill="none" stroke="${c}" stroke-width="2.2"${dashed ? ' stroke-dasharray="4 4"' : ""}/>`; });
    s += `<g><title>${esc(full)}${full === id ? "" : ` (place ${esc(id)})`}${me ? `: ${esc(me.join(", "))} here` : ""}</title>` +
      `<rect x="${x - b.w / 2}" y="${y - BOX / 2}" width="${b.w}" height="${BOX}" rx="4" fill="var(--${me ? "agent" : "panel"})" stroke="var(--${me ? "agent" : e.fields.lit ? "accent" : "place"})" stroke-width="${e.fields.lit ? 2.5 : 1.2}"/>` +
      `<text x="${x}" y="${y + 4.5}" text-anchor="middle" style="font-size:13px${me ? "; fill:var(--on-agent); font-weight:600" : ""}">${esc(b.name)}</text></g>`;
    const under = [full !== id && g.high >= 48 ? id : "", e.fields.note ? text(e.fields.note) : "", me && agents.length > 1 ? me.join(", ") : ""].filter(Boolean).join(" · ");
    if (under) s += `<text x="${x}" y="${y + BOX / 2 + 11}" text-anchor="middle" style="fill:var(--soft); font-size:11px">${esc(cutTo(under, g.room, 11, g.font)[0])}<title>${esc(under)}</title></text>`;
  }
  const stack = new Map();
  for (const e of things) {                // a thing: a tag over its place, or over the agent that holds it, filled
    const holder = e.fields.held ? agents[0] && at(agents[0].fields.at) : at(e.fields.at);
    if (!holder) continue;
    const k = holder.join(), n = stack.get(k) || 0, full = text(e.fields.label === undefined ? e.id : e.fields.label);
    stack.set(k, n + 1);
    const [name, wide] = cutTo(full, g.room - 8, 12, g.font), w = wide + 8, x = holder[0], y = holder[1] - BOX / 2 - 10 - 16 * n;
    s += `<g><title>${esc(full)}${e.fields.held ? ", held" : ""}</title><rect x="${x - w / 2}" y="${y - 8}" width="${w}" height="15" rx="4" fill="${e.fields.held ? "var(--agent)" : "var(--panel)"}" stroke="var(--agent)"/>` +
      `<text x="${x}" y="${y + 3.5}" text-anchor="middle" style="font-size:12px${e.fields.held ? "; fill:var(--on-agent)" : ""}">${esc(name)}</text></g>`;
  }
  $("scene").setAttribute("viewBox", `0 0 ${g.W} ${g.H}`);
  $("scene").style.height = g.H + "px";
  return s;
}
function draw(t) {
  const now = worldAt(t), by = k => now.filter(e => e.kind === k);
  const place = new Map(by("place").map(e => [text(e.id), e]));
  const g = places0.length ? geometry() : null;
  const at = id => { const p = place.get(text(id)); return g && p ? [g.x(+p.fields.x), g.y(+p.fields.y)] : null; };
  const agents = by("agent"), things = by("thing");
  const thing = new Map(things.map(e => [text(e.id), e]));
  if (g) $("scene").innerHTML = sceneAt(t, g, place, at, by("edge"), agents, things, thing);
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
    $("images").innerHTML = images.map((d, i) => `<figure title="${esc(d.label || d.stem)}"><canvas></canvas>${esc(brief(d))}</figure>`).join("");
  images.forEach((d, i) => {                // each input of the array a cell, as bright as the rate it is given
    const n = Math.max(1, ...(d.changes || []).map(c => (c[1] || []).length)), v = valueAt(d, t) || [];
    const w = d.width || Math.ceil(Math.sqrt(n)), h = Math.ceil(n / w);
    const cv = $("images").querySelectorAll("canvas")[i], cell = Math.max(4, Math.floor(160 / Math.max(w, h)));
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
    const link = onReveal && d.pops && Object.keys(d.pops).length
      ? `<button class="link" data-i="${i}" title="open on the blueprint the populations of the value shown (all of the display's when none is)">link</button>` : "";
    return `<div class="row"><span title="${esc(d.label || d.stem)}"><span class="dot" style="background:${c}"></span>${esc(brief(d))}</span><span class="v">${shown}${link}</span></div>`;
  }).join("") || `<span style="color:var(--soft)">The protocol has no display line.</span>`;
  drawLinks(t);
  let last = -1;
  logLines.forEach((m, k) => { const past = m.t <= t; m.el.className = (past ? "past " : "") + (m.cls || ""); if (past) last = k; });
  if (last >= 0 && last !== shownLast) { logLines[last].el.className += " now"; showInLog(logLines[last].el); }
  else if (last >= 0) logLines[last].el.className += " now";
  shownLast = last;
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
  m.el.onclick = () => onTime(m.t);
  m.el.style.cursor = "pointer";
  $("log").appendChild(m.el);
}

$("net").addEventListener("click", e => {
  const b = e.target.closest("button.link");
  if (!b) return;
  const d = displays[+b.dataset.i], v = valueAt(d, now);
  const keys = d.kind === "flag" ? [""] : [].concat(v === null ? [] : v).map(text);
  let pops = keys.flatMap(k => d.pops[k] || []);
  if (!pops.length) pops = Object.values(d.pops).flat();
  onReveal(pops);
});
if (stores.length) {
  $("linkcard").hidden = false;
  $("linkmode").addEventListener("click", () => {
    linkGraph = !linkGraph;
    $("linkmode").textContent = linkGraph ? "list" : "graph";
    $("links").classList.toggle("graph", linkGraph);
    draw(now);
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
  listen("mousemove", e => {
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
  listen("mouseup", () => { dragged = null; panning = null; });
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
    if (x && x.pops.length && onReveal) onReveal(x.pops);
  });
}
const stems = [...new Set(Object.keys(inputs).map(stemOf))].sort();
return {draw(t) { now = Math.max(0, Math.min(end, t)); draw(now); }, displays, images, brief, inputs, stems, stemOf, end, valueAt,
        colors: COLORS, log: logLines, links: stores.length > 0, world: world.length > 0,
        destroy() { heard.forEach(([type, f]) => window.removeEventListener(type, f)); logLines.forEach(m => m.el.remove()); }};
}
