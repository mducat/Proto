// A circuit written with proto.lif.net, drawn as a blueprint: a node per motif, its inputs on the left, its outputs
// on the right, links between ports for the projections (Net.graph()). A node can be opened (⤢) to show its own
// populations and projections, its ports still on its border; the hold of a gate by disinhibition is drawn as a
// lock on its gate, unless "show holds" is ticked. Used by the standalone page (proto.lif.view.blueprint) and by the
// motif viewer's card. Needs elkjs (window.ELK) for the layout; without it, the parts are laid out in plain columns
// and nodes don't open.
//
// With a recording (options.activity: every population's rate, packed by the motif viewer, with options.phases and
// options.end), nodes, ports, populations and links are lit by their rates at the time shown, which the page gives
// (options.time, bp.setTime) and a click in a chart asks to change (options.onTime).
//
//   const bp = Blueprint(element, graph, { title, lesion, activity, phases, end, time, onTime, names, side, onChoose });
// options.names: what a population stands for ({at_0: "where it places itself: o10 (place 4)"}, from a protocol's
// `display` lines), shown beside its name. In a module's block, a copy's index is named by the module (`token k=3`).
// options.side: an element of the page for the details of what is chosen (else a panel of its own, on the right).
// graph.short: the parts' short names and groups (proto.lif.view.names).
//   bp.items: what a list or a score of the circuit has a row for: its parts (a large circuit) or its nodes, each
//     { key, name, full, group, pops, series (its highest rate, a byte a bin), median }; bp.level(item, t): 0 to 1
//   bp.choose(key), options.onChoose(key or null): the item chosen, from the page or from the drawing
//   bp.fit(), bp.setTime(t), bp.reveal(populations), bp.redraw() (the page's colours changed), bp.destroy(), bp.help
// bp.reveal opens the parts that hold the populations given, chooses their node (its details and chart in the panel)
// and centres the view on it; it returns false when no node holds them.
// Zoomed far out, a part's card is a plain node lit by its rate, with the names of the part chosen, of the one under
// the pointer and its neighbours, and of the parts firing well above their own median (`placeNames`).
function Blueprint(root, G, options = {}) {
  const NS = "http://www.w3.org/2000/svg", uid = "bp" + Math.random().toString(36).slice(2, 8);
  const css = name => getComputedStyle(root).getPropertyValue(name).trim();
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const MOTIF_COLOR = { "input": "--m-input", "population": "--m-population", "gate": "--m-gate", "latch": "--m-latch",
    "held register": "--m-register", "role register": "--m-register", "position register": "--m-register",
    "conjunction": "--m-binding", "association": "--m-binding", "phase ring": "--m-clock", "recruited pool": "--m-binding", "learning wave": "--m-binding", "recruited wave": "--m-binding", "pointers": "--m-latch", "written by hand": "--m-hand",
    // the kinds of statement of a circuit written as text (proto.lif.lang.viewer.graph)
    "state": "--m-latch", "register": "--m-register", "bus": "--m-population", "any": "--m-population",
    "not": "--m-not", "and": "--m-and", "until": "--m-population", "drive": "--m-population", "write": "--m-gate",
    "wta": "--m-binding", "atleast": "--m-binding" };
  const KIND_COLOR = kind => /input/.test(kind) ? "--m-input" : /gate/.test(kind) ? "--m-gate" : /latch/.test(kind) ? "--m-latch"
    : /competition|inhibition/.test(kind) ? "--m-population" : /conjunction|association|pool unit|comparator/.test(kind) ? "--m-binding"
    : /pointer|wave place|wave climb/.test(kind) ? "--m-latch" : /register|position/.test(kind) ? "--m-register" : /clock phase/.test(kind) ? "--m-clock" : "--m-hand";
  const HELP = "A node per motif: its inputs on the left, its outputs on the right; links for the projections between " +
    "them (several projections of the same ports are one link). Click a node for its ports, its populations and its " +
    "links; drag it to move it; open it (⤢) to see its own populations and projections. Nodes made in a loop are " +
    "folded (×N): click the badge to unfold them. Drag the background to pan (or anywhere with the middle or right " +
    "button), scroll to zoom. With a recording, a click on a node or a population charts its activity here, and a " +
    "right click tracks it in a window over the blueprint (move it by its title, resize it by its corner).";

  const STATEMENTS = "A node per line of circuit.net (per copy, for a line run in a module or a loop): the name it " +
    "defines, its text under it. Its inputs on the left are named by what reaches them: in (excitation), opener (what " +
    "opens a gate, dotted), inhibits (a veto, an until, a clear), reset (a state's first clear), tonic, floor. A " +
    "line's copies are folded (×N): click the badge to unfold them; open a node (⤢) to see its populations. " +
    "A large circuit starts with each part of circuit.net (a section under its comment, a module's block) as one card: " +
    "open it (▸, or a double click) for its lines. Between parts, one link per pair of parts, as wide as the " +
    "projections it stands for (grey when they are of several kinds); hover or click a node for its own links to " +
    "other parts, hover a card or a link between parts to bring its links forward. ";
  root.classList.add("bp");
  root.innerHTML = `
    <div class="bp-bar">
      ${options.title ? `<b class="bp-title">${esc(options.title)}</b>` : ""}
      <button class="bp-fit" title="the whole circuit in view">Fit</button>
      ${G.statements ? `<button class="bp-parts-open" title="every part opened: a node per line (the links between parts still one per pair; hover a node for its own)">Open parts</button>
      <button class="bp-parts-close" title="each part of circuit.net as one card, the links between parts one per pair">Close parts</button>` : ""}
      <input class="bp-find" type="search" placeholder="Find a node" aria-label="Find a node or a population in the drawing">
      <details class="bp-more"><summary>More</summary><div class="bp-more-in">
        <label>Lesion <select class="bp-lesion"></select></label>
        <div class="bp-pair"><button class="bp-unfold" title="the copies of a line, each its own node">Unfold copies</button><button class="bp-fold" title="the copies of a line back into one node">Fold copies</button></div>
        <div class="bp-pair"><button class="bp-open" title="open every node shown that has more than one population (families folded stay folded: unfold them first to open their members); the layout can take a few seconds">Open nodes</button>
        <button class="bp-close" title="close every node opened">Close nodes</button></div>
        <label title="a gate by disinhibition is a gate and its hold: drawn as a lock on the gate, or as two populations">
          <input type="checkbox" class="bp-holds"> Show holds</label>
        ${options.activity ? `<label title="off: the drawing without its activity"><input type="checkbox" class="bp-active" checked> Show activity</label>` : ""}
        <div class="bp-legend">
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="var(--accent)" stroke-width="2"/></svg>excites</span>
        <span><svg width="30" height="10"><path d="M2 5 H24" stroke="var(--bad)" stroke-width="2"/><path d="M26 1 V9" stroke="var(--bad)" stroke-width="2"/></svg>inhibits</span>
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="rgb(var(--learn))" stroke-width="2" stroke-dasharray="5 3"/></svg>learned</span>
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="var(--muted)" stroke-width="1.5" stroke-dasharray="1 3"/></svg>opens a gate (🔒)</span>
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="var(--muted)" stroke-width="2" stroke-dasharray="2 3" opacity=".5"/></svg>cut by the lesion</span>
        ${G.statements ? [["--m-input", "input"], ["--m-latch", "state"], ["--m-register", "register"], ["--m-gate", "gate, write"], ["--m-and", "a &amp; !b"], ["--m-not", "not"], ["--m-binding", "wta, atleast"], ["--m-population", "any, bus, +="]]
            .map(([c, name]) => `<span title="a part's card takes the colour of most of its lines (the inputs it declares and grey ones aside); the strip at its foot gives the share of each kind"><svg width="30" height="10"><rect x="9" width="10" height="10" rx="2" fill="rgb(var(${c}))"/></svg>${name}</span>`).join("") : ""}
        </div>
      </div></details>
    </div>
    <div class="bp-main">
      <div class="bp-view">
        <svg class="bp-canvas" aria-label="the circuit as a blueprint"><g class="bp-world"></g></svg><div class="bp-names"></div>
        <div class="bp-tip"></div><div class="bp-loading">laying out…</div><div class="bp-probes"></div>
      </div>
      ${options.side ? "" : `<aside class="bp-side"></aside>`}
    </div>`;
  const $ = sel => root.querySelector(sel);
  const svg = $(".bp-canvas"), world = $(".bp-world"), tip = $(".bp-tip"), side = options.side || $(".bp-side"), find = $(".bp-find");
  const loading = $(".bp-loading"), lesionMenu = $(".bp-lesion"), help = G.statements ? STATEMENTS + HELP.slice(HELP.indexOf("Drag the background")) : HELP;
  side.classList.add("bp-details");
  const empty = () => { side.innerHTML = options.side ? `<p class="bp-meta">Click a ${units === "parts" ? "part" : "node"}, in the drawing or in the list, for its details and its rate over the run.</p>` : `<p class="bp-meta">${help}</p>`; };

  // ---- activity: every population's rate (Hz, a byte per bin), decoded on demand ----
  const A = options.activity || null, phases = options.phases || [], end = options.end || (A ? A.n * A.bin : 0);
  let now = Math.max(0, Math.min(end - 1, options.time || 0));
  let stopped = false;  // stopped: the drawing as it is without a recording ("Show activity" unticked)
  const decoded = {};
  function series(pop) {
    if (!(pop in decoded)) {
      const b64 = A && A.rates[pop];  // a population's bytes already inflated by the page (A.bytes), else its base64
      decoded[pop] = A && A.bytes ? A.bytes[pop] || null : b64 ? Uint8Array.from(atob(b64), c => c.charCodeAt(0)) : null;
    }
    return decoded[pop];
  }
  function rateAt(pop, t = now) {  // the mean over three bins around t (the bin itself, from 50 ms a bin)
    const s = series(pop);
    if (!s) return 0;
    const i = Math.floor(t / A.bin), w = A.bin < 50 ? 1 : 0;
    let sum = 0, n = 0;
    for (let k = i - w; k <= i + w; k++) if (k >= 0 && k < s.length) { sum += s[k]; n++; }
    return n ? sum / n : 0;
  }
  const maxRate = (pops, t = now) => pops.reduce((m, p) => Math.max(m, rateAt(p, t)), 0);
  const lit = hz => Math.min(1, hz / 80);
  const elk = typeof ELK !== "undefined" ? new ELK() : null;

  let copyOf = new Map();  // a copy's block -> { module (its module's block), k }
  // ---- the parts' names, and the items a page's list and score have a row for ----
  const NAMED = (G.short || {}).names || {};
  function short(part) {
    if (NAMED[part]) return NAMED[part][0];
    const copy = copyOf.get(part);  // a copy of a module's block, unfolded: `tokens 3`
    return copy ? `${short(copy.module).replace(/ ×\d+$/, "")} ${copy.k}` : part;
  }
  // the highest rate among `pops` in each bin, a byte a bin
  function highest(pops) {
    const out = new Uint8Array(A ? A.n : 0);
    for (const p of pops) {
      const s = series(p);
      if (s) for (let i = 0; i < out.length; i++) if (s[i] > out[i]) out[i] = s[i];
    }
    return out;
  }
  const readable = name => name.replace(/\u200b/g, "");
  function itemsOf() {  // a part of a large circuit, a node (a family of copies) of a small one
    const found = new Map();
    for (const n of G.nodes) {
      const key = units === "parts" ? n.part : n.group ? `${n.part}|${n.group}` : "n" + n.id;
      if (!found.has(key)) found.set(key, { key, raws: [], pops: [], ...(units === "parts"
        ? { name: short(n.part), full: n.part, group: (NAMED[n.part] || [])[1] || "circuit" }
        : { name: readable(n.group || n.name), full: n.text || n.motif, group: short(n.part) }) });
      const it = found.get(key);
      it.raws.push(n);
      const outs = Object.values(n.outputs).flat();
      it.pops.push(...(outs.length ? outs : units === "parts" ? [] : n.pops));
    }
    const list = [...found.values()], rank = (G.short || {}).groups || [];
    for (const it of list) {
      if (!it.pops.length) it.pops = it.raws.flatMap(n => n.pops);
      if (units === "nodes" && it.raws.length > 1) it.name += ` ×${it.raws.length}`;
      if (!A) continue;
      it.series = highest(it.pops);
      it.median = Math.min(1, [...it.series].sort((a, b) => a - b)[it.series.length >> 1] / 80);
    }
    const written = p => (G.parts || []).indexOf(p) + 1 || 1e9;
    if (units === "parts") list.sort((a, b) => rank.indexOf(a.group) - rank.indexOf(b.group) || written(a.key) - written(b.key));
    return list;
  }
  function itemRate(it, t = now) {
    const i = Math.floor(t / A.bin), s = it.series;
    if (A.bin >= 50) return s[i] || 0;
    return ((s[i - 1] || 0) + (s[i] || 0) + (s[i + 1] || 0)) / 3;
  }
  const level = (it, t = now) => A && !stopped ? lit(itemRate(it, t)) : 0;
  const UNUSUAL = .42;  // a part is named when it is lit this much more than at its median

  // ---- the view: raw nodes, with folded families merged, and the nodes opened ----
  const unfolded = new Set(), opened = new Set();
  let lesion = options.lesion && G.lesions[options.lesion] ? options.lesion : "", showHolds = false;
  const NAMES = options.names || {};
  const meant = p => NAMES[p] ? ` = ${NAMES[p]}` : "";  // a population's name with what it stands for
  const named = p => esc(p) + (NAMES[p] ? ` <span class="bp-tag">= ${esc(NAMES[p])}</span>` : "");
  // a line's copy in a module's block: its index named by the module (`at · k=0` -> `at · token k=0`)
  const copyName = n => n.copy != null && (G.modules || {})[n.part] ? n.name.replace(/(^| )([a-z]\w*)=(\d+)/,
    (all, sp, v, k) => +k === n.copy ? `${sp}${G.modules[n.part].name} ${v}=${k}` : all) : n.name;
  let view = null, pos = {}, portRel = {}, selected = null, hovered = null, hoveredBox = null, layers = {}, generation = 0, destroyed = false;
  // a module's block (statements: `in token ×8`) unfolds into one block per copy (`token[3]`)
  const unfoldedModules = new Set(), MODULES = G.modules || {};
  const partOf = n => n.copy != null && unfoldedModules.has(n.part) ? `${MODULES[n.part].name}[${n.copy}]` : n.part;
  const familyKey = n => n.group ? `${partOf(n)}|${n.group}` : null;
  // a circuit written as text, past a few dozen nodes: each part (a section of circuit.net, a module's block) drawn
  // as one card until it is opened, and the links between parts drawn as one link per pair of parts (`partLinks`),
  // routed by ELK between the parts; the links between nodes of two parts are drawn only for the node hovered or chosen
  const expanded = new Set();
  const nodeCount = () => new Set(G.nodes.map(n => familyKey(n) || n.id)).size;
  let collapsing = !!G.statements && nodeCount() > 60;
  const units = collapsing ? "parts" : "nodes", items = itemsOf(), itemByKey = new Map(items.map(it => [it.key, it]));
  const itemOfRaw = new Map(items.flatMap(it => it.raws.map(n => [n.id, it])));
  let chosen = null;  // the key of the item chosen: kept when its part is opened or closed
  const tell = key => { if (key !== chosen) { chosen = key; if (options.onChoose) options.onChoose(key); } };
  empty();
  const isCollapsed = part => collapsing && !expanded.has(part);
  const LINK_KIND = l => l.plastic ? "learned" : l.kind === "opens" ? "opens" : l.sign;
  function buildView() {
    const nodes = new Map(), idOf = {}, partOfRaw = {};
    copyOf = new Map(G.nodes.filter(n => n.copy != null && unfoldedModules.has(n.part)).map(n => [partOf(n), { module: n.part, k: n.copy }]));
    for (const n of G.nodes) {
      const part = partOf(n);
      partOfRaw[n.id] = part;
      if (isCollapsed(part)) {  // the part's card
        const id = "P:" + part;
        idOf[n.id] = id;
        if (!nodes.has(id)) nodes.set(id, { id, card: true, name: part, motif: "", kind: "part", part, frame: null, family: null,
          folded: false, members: [], inputs: new Map([["in", []]]), outputs: new Map([["out", []]]), internal: [] });
        const v = nodes.get(id);
        v.members.push(n);
        for (const pops of Object.values(n.outputs)) v.outputs.get("out").push(...pops);
        v.internal.push(...n.internal);
        continue;
      }
      const key = familyKey(n), folded = key && !unfolded.has(key);
      const id = folded ? "g:" + key : "n" + n.id;
      idOf[n.id] = id;
      if (!nodes.has(id)) nodes.set(id, { id, name: folded ? n.group : copyName(n), motif: n.motif, kind: n.kind, text: n.text, where: n.where, values: n.values, frame: n.frame, part, family: key,
        folded, members: [], inputs: new Map(), outputs: new Map(), internal: [] });
      const v = nodes.get(id);
      v.members.push(n);
      for (const [p, pops] of Object.entries(n.inputs)) v.inputs.set(p, [...new Set((v.inputs.get(p) || []).concat(pops))]);
      for (const [p, pops] of Object.entries(n.outputs)) v.outputs.set(p, (v.outputs.get(p) || []).concat(pops));
      v.internal.push(...n.internal);
    }
    const links = new Map(), partLinks = new Map();
    for (const l of G.links) {
      const s = idOf[l.source], t = idOf[l.target], ps = partOfRaw[l.source], pt = partOfRaw[l.target];
      if (G.statements && ps !== pt) {  // one link per pair of parts, whatever is drawn of them
        const key = ps + "\u0000" + pt;
        if (!partLinks.has(key)) partLinks.set(key, { key, from: ps, to: pt, n: 0, kinds: {}, sources: new Set(), projections: [] });
        const pl = partLinks.get(key), k = LINK_KIND(l);
        pl.n += l.projections.length; pl.kinds[k] = (pl.kinds[k] || 0) + l.projections.length;
        l.ends.forEach(([src]) => pl.sources.add(src)); pl.projections.push(...l.projections);
      }
      if (s === t) { nodes.get(s).internal.push(...l.projections); continue; }  // within a folded family, or a card
      const sn = nodes.get(s), tn = nodes.get(t);
      if (sn.card && tn.card) continue;  // between two cards: their parts' link stands for it
      const out = sn.card ? "out" : l.out, into = tn.card ? "in" : l.into;
      if (tn.card) l.ends.forEach(([src]) => { const ins = tn.inputs.get("in"); if (!ins.includes(src)) ins.push(src); });
      const key = [s, out, t, into, l.sign, l.plastic, l.kind || "", l.clears || ""].join("|");
      if (!links.has(key)) links.set(key, { key, source: s, out, target: t, into, sign: l.sign,
        plastic: l.plastic, kind: l.kind || null, clears: !!l.clears && !tn.card, projections: [], ends: [], w: [Infinity, -Infinity],
        // between two parts, or two frames of a module's block: drawn for the node hovered or chosen only
        external: G.statements && (sn.part !== tn.part || (sn.frame || tn.frame || null) !== null && sn.frame !== tn.frame) });
      const v = links.get(key);
      v.projections.push(...l.projections); v.ends.push(...l.ends);
      v.w = [Math.min(v.w[0], l.w[0]), Math.max(v.w[1], l.w[1])];
    }
    const result = { nodes, links: [...links.values()], partLinks: [...partLinks.values()] };
    // a few links between parts (a few): drawn as they are, without the parts' links
    result.detailed = result.links.filter(l => l.external).length <= 12 && !collapsing;
    if (result.detailed) result.partLinks = [];
    for (const v of nodes.values()) {
      v.raw = v.members.length === 1 ? v.members[0] : null;
      v.openable = !!(elk && v.raw && v.raw.pops.length > 1);
      v.open = v.openable && opened.has(v.id);
      if (v.open) v.inside = inside(v, result.links);
    }
    return result;
  }
  // a node opened: its boxes (its populations, holds hidden in their gates unless shown), the projections between
  // them, the self-excitations, the locks (a gate, its hold, and what releases the hold), and the projections that
  // cross its border, from an input port to a box or from a box to an output port
  function inside(v, links) {
    const raw = v.raw, hidden = showHolds ? {} : raw.holds;
    const boxes = raw.pops.filter(p => !hidden[p]), locks = new Map(), edges = new Map(), self = [], cross = new Map();
    const add = (map, key, item, name, w) => {
      if (!map.has(key)) map.set(key, { ...item, projections: [], w: [Infinity, -Infinity] });
      const e = map.get(key); e.projections.push(name); e.w = [Math.min(e.w[0], w), Math.max(e.w[1], w)];
    };
    const addCross = (key, item, name, w, far) => {  // far: the population at the other end, outside this node
      add(cross, key, item, name, w);
      const c = cross.get(key);
      (c.far ||= new Set()).add(far);
    };
    const lock = gate => { if (!locks.has(gate)) locks.set(gate, { hold: Object.keys(hidden).find(h => hidden[h] === gate), releasers: [] }); return locks.get(gate); };
    for (const x of raw.inner) {
      if (hidden[x.source] && hidden[x.source] === x.target) { lock(x.target).held = x; continue; }  // the hold on its gate
      if (hidden[x.target]) {  // what releases a hold, from inside: it opens the gate
        lock(hidden[x.target]).releasers.push({ from: x.source, name: x.name, w: x.w });
        add(edges, `${x.source}|${hidden[x.target]}|opens`, { from: x.source, to: hidden[x.target], kind: "opens" }, x.name, x.w);
        continue;
      }
      if (x.source === x.target) { self.push(x); continue; }
      add(edges, `${x.source}|${x.target}|${x.sign}|${x.plastic}`, { from: x.source, to: x.target, kind: x.plastic ? "learned" : x.sign }, x.name, x.w);
    }
    for (const l of links) {
      if (l.clears) continue;  // a module's clear: drawn onto the module's block, no port of the node's
      l.ends.forEach(([s, t], k) => {
        const name = l.projections[k], w = l.w[0];
        if (l.target === v.id) {
          if (hidden[t]) {
            lock(hidden[t]).releasers.push({ from: s, port: l.into, name, w });
            addCross(`in|${l.into}|${hidden[t]}|opens`, { port: l.into, side: "in", box: hidden[t], kind: "opens" }, name, w, s);
          } else {
            addCross(`in|${l.into}|${t}|${l.sign}|${l.plastic}`, { port: l.into, side: "in", box: t, kind: l.plastic ? "learned" : l.sign }, name, w, s);
          }
        }
        if (l.source === v.id) addCross(`out|${l.out}|${s}|${l.sign}|${l.plastic}`, { port: l.out, side: "out", box: s, kind: l.plastic ? "learned" : l.sign }, name, w, t);
      });
    }
    return { boxes, locks, edges: [...edges.values()], self, cross: [...cross.values()] };
  }

  // ---- geometry ----
  const HEAD = G.statements ? 44 : 32, ROW = 17, PAD = 8, PORT_R = 4, BOX_H = 30;
  // a statement's values (circuit.params), in one line: `w_relay 8 · w_hold 30 · veto 30`, a set as `write{w_relay 20 …}`
  const flat = vs => Object.entries(vs).map(([k, x]) => x && typeof x === "object" ? `${k}{${flat(x)}}` : `${k} ${x}`).join(" · ");
  const valuesLine = v => v.values ? Object.values(v.values).map(flat).join("  |  ") : "";
  function size(v) {
    const rows = Math.max(v.inputs.size, v.outputs.size, 1);
    const longest = Math.max(10, ...[...v.inputs.keys()].map(p => p.length)) + Math.max(6, ...[...v.outputs.keys()].map(p => p.length));
    const title = (v.folded ? v.name + " ×" + v.members.length : v.name).length * 7.2 + 60;
    const motif = String(v.motif || "").length * 5.6 + 40, values = Math.min(64, valuesLine(v).length) * 5.6 + 40;
    return { w: Math.max(170, longest * 6.1 + 50, title, motif, values), h: HEAD + rows * ROW + PAD };
  }
  const boxW = name => Math.max(96, name.length * 6.6 + 30);
  const portY = i => HEAD + i * ROW + ROW / 2;
  const portId = (v, sideName, port) => `${v.id}::${sideName}::${port}`;
  const boxId = (v, pop) => `${v.id}::pop::${pop}`;
  function portAt(v, sideName, port) {
    const p = pos[v.id], r = portRel[portId(v, sideName, port)] || [sideName === "in" ? 0 : p.w, HEAD];
    return [p.x + r[0], p.y + r[1]];
  }

  // ---- layout (ELK, layered, left to right, the parts as frames, the nodes opened as nodes within nodes) ----
  async function layout() {
    const mine = ++generation;
    loading.style.display = "flex";
    const next = buildView();
    const parts = [...new Set([...next.nodes.values()].map(v => v.part))];
    const rank = p => G.parts.indexOf(p) >= 0 ? G.parts.indexOf(p) : copyOf.has(p)
      ? G.parts.indexOf(copyOf.get(p).module) + (copyOf.get(p).k + 1) / 1000 : 1e9;
    if (G.statements && G.parts) parts.sort((a, b) => rank(a) - rank(b));  // as written, a module's copies in order
    const linkOf = new Map();  // an ELK edge's id -> the link it routes (a link between nodes, or between parts)
    const edges = next.links.filter(l => !l.clears && !(G.statements && l.external)).map((l, k) => {
      linkOf.set("e" + k, l);
      return { id: "e" + k, sources: [portId({ id: l.source }, "out", l.out)], targets: [portId({ id: l.target }, "in", l.into)] };
    });
    const cardOf = part => next.nodes.get("P:" + part);
    const graph = { id: "root", layoutOptions: { "elk.algorithm": "layered", "elk.direction": "RIGHT",
        "elk.hierarchyHandling": "INCLUDE_CHILDREN", "elk.layered.spacing.nodeNodeBetweenLayers": "70",
        "elk.spacing.nodeNode": "22", "elk.layered.nodePlacement.strategy": "BRANDES_KOEPF",
      },
      children: parts.map((part, k) => cardOf(part) ? elkCard(cardOf(part)) : ({ id: "part" + k, layoutOptions: { "elk.padding": "[top=36,left=16,bottom=16,right=16]" },
        children: partChildren([...next.nodes.values()].filter(v => v.part === part), k, edges) })),
      edges };
    if (G.statements) {
      // each part laid out alone (its own links, routed), the parts laid out by the links between them, left to
      // right, each pair of parts joined by one link (`partLinks`); a card stands for a part not opened
      const LAYERED = { "elk.algorithm": "layered", "elk.direction": "RIGHT", "elk.hierarchyHandling": "INCLUDE_CHILDREN",
        "elk.layered.spacing.nodeNodeBetweenLayers": "60", "elk.spacing.nodeNode": "18", "elk.edgeRouting": "ORTHOGONAL" };
      const packed = (ratio, spacing) => ({ "elk.algorithm": "rectpacking", "elk.hierarchyHandling": "SEPARATE_CHILDREN",
        "elk.aspectRatio": ratio, "elk.spacing.nodeNode": spacing });
      // each of `boxes` gets the links that stay within it (between its nodes, `nodesOf(box)`), the others dropped
      const within = (boxes, links, nodesOf) => {
        const boxOf = new Map(boxes.flatMap(b => nodesOf(b).map(c => [c.id, b.id]))), at = id => boxOf.get(id.split("::")[0]);
        for (const b of boxes) b.edges = links.filter(e => at(e.sources[0]) === b.id && at(e.targets[0]) === b.id);
      };
      const boxes = graph.children.filter(c => !isCard(c));
      within(boxes, edges, part => part.children.flatMap(c => isFrame(c) ? c.children : [c]));
      graph.children.forEach((part, k) => {
        if (isCard(part)) return;
        Object.assign(part.layoutOptions, LAYERED);
        if (clearsOf(parts[k]).length) part.layoutOptions["elk.padding"] = "[top=58,left=16,bottom=16,right=16]";
        if (part.children.length && part.children.every(isFrame)) {
          // a module's block: its frames (the parts of its lines) each laid out alone, packed like the parts
          Object.assign(part.layoutOptions, packed("1.4", "28"));
          for (const f of part.children) Object.assign(f.layoutOptions, LAYERED);
          within(part.children, part.edges, f => f.children);
          part.edges = [];
        }
      });
      const itemOf = new Map(graph.children.map((c, k) => [parts[k], c.id]));
      graph.edges = next.partLinks.filter(pl => itemOf.has(pl.from) && itemOf.has(pl.to)).map((pl, k) => {
        linkOf.set("pe" + k, pl);
        return { id: "pe" + k, sources: [itemOf.get(pl.from)], targets: [itemOf.get(pl.to)] };
      });
      graph.layoutOptions = next.detailed && !graph.edges.length
        ? { ...packed("1.6", "40"), "elk.padding": "[top=50,left=20,bottom=20,right=20]" }
        : { "elk.algorithm": "layered", "elk.direction": "RIGHT", "elk.hierarchyHandling": "SEPARATE_CHILDREN",
            "elk.edgeRouting": "SPLINES", "elk.layered.spacing.nodeNodeBetweenLayers": "90", "elk.spacing.nodeNode": "28",
            "elk.layered.spacing.edgeNodeBetweenLayers": "20", "elk.layered.considerModelOrder.strategy": "NODES_AND_EDGES",
            "elk.aspectRatio": "1.6", "elk.padding": "[top=50,left=20,bottom=20,right=20]" };
    }
    const placed = {}, rel = {};
    // a frame within a part (statements) holds nodes: its children, offset by its place in the part
    const flat = part => part.children.flatMap(c => isFrame(c)
      ? c.children.map(d => ({ ...d, x: (c.x || 0) + (d.x || 0), y: (c.y || 0) + (d.y || 0) })) : [c]);
    // the routes ELK found, in the drawing's coordinates (an edge's are relative to the node that holds it)
    const routes = (holder, x0, y0) => {
      for (const e of holder.edges || []) {
        const s = e.sections && e.sections[0], l = linkOf.get(e.id);
        if (s && l) l.route = [s.startPoint, ...(s.bendPoints || []), s.endPoint].map(p => [x0 + p.x, y0 + p.y]);
      }
      for (const c of holder.children || []) if (c.children && c.children.length && !c.id.includes("::")) routes(c, x0 + c.x, y0 + c.y);
    };
    for (const l of [...next.links, ...next.partLinks]) delete l.route;
    if (elk) {
      const out = await elk.layout(graph), wider = G.statements && collapsing ? spread(out) : null;
      for (const part of out.children) {
        if (isCard(part)) {  // a part not opened: one node, its links in on its left, out on its right
          placed[part.id] = { x: part.x, y: part.y, w: part.width, h: part.height, boxes: {} };
          rel[portId({ id: part.id }, "in", "in")] = [0, part.height / 2];
          rel[portId({ id: part.id }, "out", "out")] = [part.width, part.height / 2];
          continue;
        }
        for (const c of flat(part)) {
          placed[c.id] = { x: part.x + c.x, y: part.y + c.y, w: c.width, h: c.height, boxes: {} };
          for (const p of c.ports || []) rel[p.id] = [p.x + p.width / 2, p.y + p.height / 2];
          if (c.children && c.children.length) inOrder(c);
          for (const b of c.children || []) placed[c.id].boxes[b.id] = { x: b.x, y: b.y, w: b.width, h: b.height };
        }
      }
      if (G.statements) routes(out, 0, 0);
      if (wider) for (const pl of next.partLinks) if (pl.route) pl.route = pl.route.map(([x, y]) => [wider(x), y]);
    } else {  // no ELK (offline): the parts in columns
      let x = 0;
      for (const part of graph.children) {
        let y = 40, w = 0;
        for (const c of isCard(part) ? [part] : flat(part)) {
          placed[c.id] = { x, y, w: c.width, h: c.height, boxes: {} };
          for (const p of c.ports || []) rel[p.id] = [p.x + 1, p.y + 1];
          if (isCard(c)) { rel[portId(c, "in", "in")] = [0, c.height / 2]; rel[portId(c, "out", "out")] = [c.width, c.height / 2]; }
          y += c.height + 20; w = Math.max(w, c.width);
        }
        x += w + 120;
      }
    }
    if (mine !== generation || destroyed) return;  // a newer layout, or the blueprint is gone
    view = next; pos = placed; portRel = rel; boxCache.clear();
    loading.style.display = "none";
    render();
  }
  // the layers of parts moved apart, for a drawing about as wide for its height as the view (ELK's is a tall column):
  // the gaps between layers widened alike, the parts themselves as they are. Gives where a point of a link goes
  function spread(out) {
    const r = svg.getBoundingClientRect(), wanted = Math.max(1.2, Math.min(2.6, r.width / Math.max(1, r.height)));
    const layers = [];
    for (const c of [...out.children].sort((a, b) => a.x - b.x)) {
      const last = layers[layers.length - 1];
      if (last && c.x <= last[1]) last[1] = Math.max(last[1], c.x + c.width); else layers.push([c.x, c.x + c.width]);
    }
    if (layers.length < 2) return null;
    const x0 = layers[0][0], width = layers[layers.length - 1][1] - x0, top = Math.min(...out.children.map(c => c.y));
    const height = Math.max(...out.children.map(c => c.y + c.height)) - top;
    const more = Math.min(420, (wanted * height - width) / (layers.length - 1));
    if (more <= 0) return null;
    const at = x => {
      let moved = 0;
      for (let k = 1; k < layers.length; k++) {
        const from = layers[k - 1][1], to = layers[k][0];
        moved += more * Math.max(0, Math.min(1, (x - from) / Math.max(1e-6, to - from)));
      }
      return x + moved;
    };
    for (const c of out.children) c.x = at(c.x);
    return at;
  }
  // a part's nodes for ELK; those with a frame (statements: in a module's block, the part of their line) framed
  const isFrame = c => c.id.startsWith("frame:");
  const isCard = c => c.id.startsWith("P:");
  // a part not opened, as a card: its title (the comment that opens the part in circuit.net) on up to three lines,
  // how many lines and populations it holds, and the names its lines define
  const wrap = (text, n, max) => {
    const words = String(text).split(/\s+/), lines = [];
    for (const w of words) {
      if (lines.length && (lines[lines.length - 1] + " " + w).length <= n) lines[lines.length - 1] += " " + w;
      else lines.push(w);
    }
    return lines.length > max ? [...lines.slice(0, max - 1), lines.slice(max - 1).join(" ").slice(0, n - 1) + "…"] : lines;
  };
  const CARD_W = 250, CARD_CH = 30;  // its width, and the characters of a line of its title
  function cardText(v) {
    if (v.cardText) return v.cardText;
    const m = moduleOf(v.part), copy = copyOf.get(v.part);
    const lines = new Set(v.members.map(n => n.where || n.text)).size, pops = v.members.reduce((s, n) => s + n.pops.length, 0);
    const names = [...new Set(v.members.map(n => (n.group || n.name).replace(/​/g, "").split(" · ")[0]))];
    const title = m ? [copy ? `${m.name} k=${copy.k} (module ${m.name}, copy k)` : `module ${m.name} ×${m.count} (k: the ${m.name}'s index)`, ...(m.cleared_by.length ? [`cleared by ${m.cleared_by.join(", ")}`] : [])]
      : wrap(v.part, CARD_CH, 4);
    const stats = `${lines} line${lines > 1 ? "s" : ""} · ${pops} population${pops > 1 ? "s" : ""}`;
    return (v.cardText = { title, stats, names: wrap(names.join(", "), CARD_CH + 12, 2), module: !!m });
  }
  // the kinds of its lines, by their colour, most first: [{ colour, n, kinds }]
  const GREY = "--m-population";
  function cardMix(v) {
    const lines = new Map(), by = new Map();
    for (const n of v.members) if (!lines.has(n.where || n.text)) lines.set(n.where || n.text, n.kind);
    for (const kind of lines.values()) {
      const colour = MOTIF_COLOR[kind] || GREY, m = by.get(colour) || { colour, n: 0, kinds: [] };
      m.n++; if (!m.kinds.includes(kind)) m.kinds.push(kind);
      by.set(colour, m);
    }
    return [...by.values()].sort((a, b) => b.n - a.n);
  }
  // the band of its title: 9 px above the capitals of the first line and below the descenders of the last
  const CARD_HEAD = t => 14 + t.title.length * 16;
  function elkCard(v) {
    const t = cardText(v);
    return { id: v.id, width: CARD_W, height: CARD_HEAD(t) + 18 + t.names.length * 14 + 20 };
  }
  function partChildren(nodes, k, edges) {
    const loose = nodes.filter(v => !v.frame).map(v => elkNode(v, edges)), framed = new Map();
    for (const v of nodes.filter(v => v.frame)) {
      if (!framed.has(v.frame)) framed.set(v.frame, []);
      framed.get(v.frame).push(elkNode(v, edges));
    }
    const written = name => (G.parts || []).indexOf(name) + 1 || 1e9;  // the frames in the order written
    return loose.concat([...framed].sort((a, b) => written(a[0]) - written(b[0])).map(([, children], j) => ({ id: `frame:${k}:${j}`,
      children, layoutOptions: { "elk.padding": "[top=34,left=14,bottom=14,right=14]" } })));
  }
  // inside a node opened, each column of boxes in the motif's order (its populations' order), in the same slots
  function inOrder(c) {
    const order = new Map(c.children.map((b, k) => [b.id, k])), columns = new Map();
    for (const b of c.children) {
      const x = Math.round(b.x);
      if (!columns.has(x)) columns.set(x, []);
      columns.get(x).push(b);
    }
    for (const column of columns.values()) {
      const slots = column.map(b => b.y).sort((a, b) => a - b);
      column.sort((a, b) => order.get(a.id) - order.get(b.id)).forEach((b, k) => { b.y = slots[k]; });
    }
  }
  function elkNode(v, edges) {
    const ins = [...v.inputs.keys()], outs = [...v.outputs.keys()];
    if (!v.open) {
      const s = size(v);
      return { id: v.id, width: s.w, height: s.h, layoutOptions: { "elk.portConstraints": "FIXED_POS" },
        ports: [...ins.map((p, i) => ({ id: portId(v, "in", p), x: -1, y: portY(i) - 1, width: 2, height: 2 })),
                ...outs.map((p, i) => ({ id: portId(v, "out", p), x: size(v).w - 1, y: portY(i) - 1, width: 2, height: 2 }))] };
    }
    // opened: its ports on its border (in order: ELK counts the west side from the bottom), its boxes inside
    const pad = Math.max(...ins.map(p => p.length), ...outs.map(p => p.length), 6) * 6.2 + 26;
    for (const e of v.inside.edges) edges.push({ id: `${v.id}::e::${edges.length}`, sources: [boxId(v, e.from)], targets: [boxId(v, e.to)] });
    for (const c of v.inside.cross) edges.push({ id: `${v.id}::c::${edges.length}`,
      sources: [c.side === "in" ? portId(v, "in", c.port) : boxId(v, c.box)], targets: [c.side === "in" ? boxId(v, c.box) : portId(v, "out", c.port)] });
    return { id: v.id, layoutOptions: { "elk.portConstraints": "FIXED_ORDER", "elk.padding": `[top=${HEAD + 18},left=${pad},bottom=18,right=${pad}]`,
        "elk.layered.spacing.nodeNodeBetweenLayers": "46", "elk.spacing.nodeNode": "12",
        "elk.layered.wrapping.strategy": "MULTI_EDGE", "elk.aspectRatio": "1.6",  // a long chain wraps into rows
        "elk.nodeSize.constraints": "MINIMUM_SIZE", "elk.nodeSize.minimum": `(${size(v).w + 2 * pad}, ${size(v).h})` },
      ports: [...ins.map((p, i) => ({ id: portId(v, "in", p), width: 2, height: 2, layoutOptions: { "elk.port.side": "WEST", "elk.port.index": String(ins.length - 1 - i) } })),
              ...outs.map((p, i) => ({ id: portId(v, "out", p), width: 2, height: 2, layoutOptions: { "elk.port.side": "EAST", "elk.port.index": String(i) } }))],
      children: v.inside.boxes.map(pop => ({ id: boxId(v, pop), width: boxW(pop), height: BOX_H })) };
  }

  // ---- drawing ----
  const el = (tag, attrs = {}, parent = null) => {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (parent) parent.appendChild(e);
    return e;
  };
  const titled = (e, text) => { const t = document.createElementNS(NS, "title"); t.textContent = text; e.appendChild(t); return e; };
  const cutSet = () => new Set(lesion ? G.lesions[lesion] : []);
  const STROKE = { "+": "var(--accent)", "-": "var(--bad)", learned: "rgb(var(--learn))", opens: "var(--muted)" };
  const MARK = { "+": "arrow", "-": "bar", learned: "learned", opens: "lock" };
  const MOD = [12, 30, 12, 12];  // a frame within a part, around its nodes: left, top, right, bottom
  function frames() {  // each part's box, and the frames within parts (a module block's parts), around their nodes
    const boxes = new Map(), inner = new Map();
    const grow = (map, key, x0, y0, x1, y1) => {
      const b = map.get(key) || [Infinity, Infinity, -Infinity, -Infinity];
      map.set(key, [Math.min(b[0], x0), Math.min(b[1], y0), Math.max(b[2], x1), Math.max(b[3], y1)]);
    };
    for (const v of view.nodes.values()) {
      const p = pos[v.id];
      if (v.card) continue;  // a part not opened: its card is its frame
      if (v.frame) {
        grow(inner, `${v.part}\u0000${v.frame}`, p.x, p.y, p.x + p.w, p.y + p.h);
        grow(boxes, v.part, p.x - MOD[0], p.y - MOD[1], p.x + p.w + MOD[2], p.y + p.h + MOD[3]);
      } else grow(boxes, v.part, p.x, p.y, p.x + p.w, p.y + p.h);
    }
    return { boxes, inner };
  }
  let T = { x: 40, y: 40, k: 1 };      // the view: where the drawing's origin is, and the zoom
  const FAR = .5;                       // under this zoom, a part's card is a plain node
  let distant = false, fitted = true;   // fitted: nobody has moved the view since it was fitted
  const boxCache = new Map();  // the box of each part, for the names of the drawing zoomed out
  function render() {
    world.innerHTML = "";
    const defs = el("defs", {}, world);
    const marker = (id, d, w, h, refX, refY, attrs) => {
      const m = el("marker", { id: `${uid}-${id}`, viewBox: `0 0 ${w} ${h}`, refX, refY, markerWidth: w, markerHeight: h,
        orient: "auto", markerUnits: "userSpaceOnUse" }, defs);
      el("path", { d, ...attrs }, m);
    };
    marker("arrow", "M0 0 L8 4 L0 8 z", 8, 8, 7, 4, { fill: "var(--accent)" });
    marker("learned", "M0 0 L8 4 L0 8 z", 8, 8, 7, 4, { fill: "rgb(var(--learn))" });
    marker("bar", "M1.5 0 V10", 3, 10, 2, 5, { stroke: "var(--bad)", "stroke-width": 2.5 });
    marker("lock", "M1 1 L7 4 L1 7", 8, 8, 7, 4, { stroke: "var(--muted)", fill: "none", "stroke-width": 1.2 });
    for (const [kind, colour] of Object.entries(STROKE)) if (kind !== "opens")  // the arrows of the parts' links
      marker(`part-${kind}`, "M0 0 L10 5 L0 10 z", 10, 10, 9, 5, { fill: colour });
    marker("part-mixed", "M0 0 L10 5 L0 10 z", 10, 10, 9, 5, { fill: "var(--muted)" });
    layers = { frames: el("g", {}, world), parts: el("g", {}, world), links: el("g", {}, world), nodes: el("g", {}, world) };
    drawFrames(); drawPartLinks(); drawLinks(); drawNodes(); emphasize(); paint();
  }
  function drawFrames() {
    layers.frames.innerHTML = "";
    framePorts.clear();
    const { boxes, inner } = frames();
    for (const [part, b] of boxes) {
      if (moduleOf(part)) { moduleFrame(part, b); continue; }
      el("rect", { x: b[0] - 16, y: b[1] - 36, width: b[2] - b[0] + 32, height: b[3] - b[1] + 52, rx: 10,
        fill: "var(--panel)", "fill-opacity": .55, stroke: part === chosen ? "var(--chosen)" : "var(--line)" }, layers.frames);
      const t = el("text", { x: b[0] - 6, y: b[1] - 14, class: "bp-frame-label" }, layers.frames);
      const room = Math.max(8, Math.floor((b[2] - b[0] + 20) / 6.6));  // the label cut to the frame's width
      t.textContent = part.length > room ? part.slice(0, room - 1) + "…" : part;
      titled(t, part);
      frameGrip(part, b[0] - 16, b[1] - 36, b[2] - b[0] + 32);
      if (collapsing) collapseButton(part, b[2] + 16 - 8, b[1] - 36 + 10);  // level with the label
    }
    for (const [key, b] of inner) {  // a frame within a part (a part of a module's block)
      const name = key.split("\u0000")[1];
      el("rect", { x: b[0] - MOD[0], y: b[1] - MOD[1], width: b[2] - b[0] + MOD[0] + MOD[2], height: b[3] - b[1] + MOD[1] + MOD[3],
        rx: 8, fill: "var(--panel)", "fill-opacity": .5, stroke: "var(--line)", "stroke-dasharray": "5 3" }, layers.frames);
      const t = el("text", { x: b[0] - MOD[0] + 8, y: b[1] - MOD[1] + 17, class: "bp-frame-label" }, layers.frames);
      const room = Math.max(8, Math.floor((b[2] - b[0] + MOD[0] + MOD[2] - 12) / 6.6));  // cut to the frame's width
      t.textContent = name.length > room ? name.slice(0, room - 1) + "…" : name;
      titled(t, name);
    }
  }
  // a module's block, or one of its copies: a solid frame with a header, and a button that unfolds it into its
  // copies (or folds the copies back into it)
  const framePorts = new Map();  // a module's block (or copy) -> where its clears come in
  const moduleOf = part => MODULES[part] || (copyOf.has(part) ? MODULES[copyOf.get(part).module] : null);  // a block's module
  const clearsOf = part => (moduleOf(part) || {}).cleared_by || [];
  function moduleFrame(part, b) {
    const extra = clearsOf(part).length ? 22 : 0;  // a row under the header for the clears' port
    const x = b[0] - 16, y = b[1] - 36 - extra, w = b[2] - b[0] + 32, h = b[3] - b[1] + 52 + extra;
    const copy = copyOf.get(part), module = copy ? copy.module : part, m = moduleOf(part);
    el("rect", { x, y, width: w, height: h, rx: 10, fill: "var(--panel)", "fill-opacity": .7, stroke: "var(--accent)",
      "stroke-width": 1.6 }, layers.frames);
    el("path", { d: `M${x} ${y + 10} a10 10 0 0 1 10 -10 H${x + w - 10} a10 10 0 0 1 10 10 V${y + 26} H${x} z`,
      fill: "var(--accent)", "fill-opacity": .18 }, layers.frames);
    const label = copy ? `${m.name} k=${copy.k} (module ${m.name}, copy k)` : `module ${m.name} ×${m.count} (k: the ${m.name}'s index)`;
    el("text", { x: x + 10, y: y + 17, class: "bp-frame-label", style: "font-weight:600;fill:var(--ink)" }, layers.frames).textContent = label;
    if (extra) {  // its clears: an input of the block, as a node's (a port on its border, its name beside it)
      el("circle", { cx: x, cy: y + 37, r: PORT_R, fill: "var(--panel)", stroke: "var(--bad)", "stroke-width": 1.5 }, layers.frames);
      el("text", { x: x + 9, y: y + 40.5, class: "bp-port" }, layers.frames).textContent = `cleared by ${m.cleared_by.join(", ")}`;
    }
    framePorts.set(part, [x, y + 37]);
    frameGrip(part, x, y, w);
    const text = copy ? "fold the copies" : `unfold ×${m.count}`, bw = text.length * 6.5 + 14;
    const button = el("g", { class: "bp-badge", transform: `translate(${x + w - bw - 8},${y + 5})`, style: "cursor:pointer" }, layers.frames);
    el("rect", { width: bw, height: 16, rx: 8, fill: "var(--accent)", "fill-opacity": .35 }, button);
    el("text", { x: bw / 2, y: 11.5, "text-anchor": "middle", class: "bp-node-motif", style: "fill:var(--ink)" }, button).textContent = text;
    titled(button, copy ? `the ${m.count} copies of ${m.name} back into one block, a node per line folded ×${m.count}`
      : `a block per copy of ${m.name}, each with its own nodes`);
    button.addEventListener("mousedown", ev => ev.stopPropagation());
    button.addEventListener("click", ev => {
      ev.stopPropagation();
      unfoldedModules.has(module) ? unfoldedModules.delete(module) : unfoldedModules.add(module);
      selected = null; layout().then(() => fit());
    });
    if (collapsing) collapseButton(part, x + w - bw - 12, y + 5);
  }
  // a part opened, back into its card: a button at the right of its header, ending at `right`
  function collapseButton(part, right, y) {
    const text = "◂ close the part", bw = text.length * 6.2 + 14;
    const b = el("g", { class: "bp-badge", transform: `translate(${right - bw},${y})`, style: "cursor:pointer" }, layers.frames);
    el("rect", { width: bw, height: 16, rx: 8, fill: "var(--muted)", "fill-opacity": .25 }, b);
    el("text", { x: bw / 2, y: 11.5, "text-anchor": "middle", class: "bp-node-motif", style: "fill:var(--ink)" }, b).textContent = text;
    titled(b, "draw the part as one card again");
    b.addEventListener("mousedown", ev => ev.stopPropagation());
    b.addEventListener("click", ev => { ev.stopPropagation(); setPart(part, false); });
  }
  // a part opened or closed: laid out again, the view kept on the part
  function setPart(part, open) {
    open ? expanded.add(part) : expanded.delete(part);
    selected = null;
    if (chosen !== part && itemByKey.has(part)) tell(part);
    layout().then(() => {
      if (itemByKey.has(part)) { const card = view.nodes.get("P:" + part); if (card) selected = card.id; cardDetails(partOfView(part)); drawNodes(); emphasize(); }
      const mine = [...view.nodes.values()].filter(v => v.part === part).map(v => pos[v.id]);
      if (open && mine.length) fitTo(mine, 1); else fit();
    });
  }
  // a frame's header: dragged, it moves the frame's nodes (a part, a module's block or one of its copies)
  function frameGrip(part, x, y, w) {
    const grip = el("rect", { x, y, width: w, height: 24, fill: "transparent", style: "cursor:move" }, layers.frames);
    titled(grip, "drag to move the frame with its nodes");
    grip.addEventListener("mousedown", ev => {
      if (ev.button !== 0) return;
      ev.stopPropagation();
      drag = { nodes: [...view.nodes.values()].filter(v => v.part === part), x: ev.clientX, y: ev.clientY, moved: false };
    });
  }
  const curve = (x1, y1, x2, y2) => {
    const c = Math.max(30, Math.abs(x2 - x1) / 2);
    return `M${x1} ${y1} C${x1 + c} ${y1}, ${x2 - c - 6} ${y2}, ${x2 - 6} ${y2}`;
  };
  // a route of ELK's (orthogonal, or the points of a spline), drawn with its corners rounded, ended `cut` short of its
  // last point (where the arrow is drawn)
  function routePath(points, cut = 6, spline = false) {
    const pts = points.map(p => [...p]), n = pts.length, [a, b] = [pts[n - 2], pts[n - 1]];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    pts[n - 1] = [b[0] - (b[0] - a[0]) / len * Math.min(cut, len / 2), b[1] - (b[1] - a[1]) / len * Math.min(cut, len / 2)];
    if (spline && n >= 4 && (n - 1) % 3 === 0) {  // ELK's splines: cubic Béziers, three points a piece
      let d = `M${pts[0][0]} ${pts[0][1]}`;
      for (let i = 1; i < n; i += 3) d += ` C${pts[i][0]} ${pts[i][1]}, ${pts[i + 1][0]} ${pts[i + 1][1]}, ${pts[i + 2][0]} ${pts[i + 2][1]}`;
      return d;
    }
    let d = `M${pts[0][0]} ${pts[0][1]}`;
    for (let i = 1; i < n - 1; i++) {
      const [p, q, r] = [pts[i - 1], pts[i], pts[i + 1]];
      const r1 = Math.min(8, Math.hypot(q[0] - p[0], q[1] - p[1]) / 2, Math.hypot(r[0] - q[0], r[1] - q[1]) / 2);
      const u = (s, t) => { const L = Math.hypot(t[0] - s[0], t[1] - s[1]) || 1; return [(t[0] - s[0]) / L, (t[1] - s[1]) / L]; };
      const [ux, uy] = u(q, p), [vx, vy] = u(q, r);
      d += ` L${q[0] + ux * r1} ${q[1] + uy * r1} Q${q[0]} ${q[1]}, ${q[0] + vx * r1} ${q[1] + vy * r1}`;
    }
    return d + ` L${pts[n - 1][0]} ${pts[n - 1][1]}`;
  }
  function linkPath(l) {
    if (l.route) return routePath(l.route);
    const t = view.nodes.get(l.target), port = l.clears && framePorts.get(t.part);
    const [x1, y1] = portAt(view.nodes.get(l.source), "out", l.out), [x2, y2] = port ? [port[0] + 6, port[1]] : portAt(t, "in", l.into);
    return curve(x1, y1, x2, y2);
  }
  function stroke(parent, d, kind, n, cut, attrs = {}) {
    const all = cut === n && n > 0;
    return el("path", { d, fill: "none", stroke: all ? "var(--muted)" : STROKE[kind],
      "stroke-width": kind === "opens" ? 1.2 : Math.min(4.5, 1.2 + Math.log2(Math.max(1, n)) * .45),
      "stroke-opacity": all ? .45 : kind === "opens" ? .9 : .8,
      "stroke-dasharray": all ? "2 4" : kind === "opens" ? "1 3" : kind === "learned" ? "6 4" : "none",
      "marker-end": all ? "" : `url(#${uid}-${MARK[kind]})`, ...attrs }, parent);
  }
  function drawLinks() {
    layers.links.innerHTML = "";
    const cut = cutSet();
    for (const l of view.links) {
      const n = l.projections.length, gone = l.projections.filter(p => cut.has(p)).length;
      l.el = stroke(layers.links, linkPath(l), l.plastic ? "learned" : l.kind === "opens" ? "opens" : l.sign, n, gone);
      l.sources = [...new Set(l.ends.map(([s]) => s))]; l.gone = gone === n;
      const hit = el("path", { d: linkPath(l), fill: "none", stroke: "transparent", "stroke-width": 10, style: "cursor:help" }, layers.links);
      hit.addEventListener("mousemove", ev => showTip(ev, linkTip(l, gone)));
      hit.addEventListener("mouseleave", () => { tip.style.display = "none"; });
      l.hit = hit;
      l.hidden = l.external && !view.detailed;  // between two parts: shown for the node hovered or chosen only
      if (l.hidden) { l.el.style.display = "none"; hit.style.display = "none"; }
    }
    paint();
  }
  // a part's box: its card, or the frame drawn around its nodes
  function partBox(part) {
    const card = view.nodes.get("P:" + part);
    if (card) { const p = pos[card.id]; return [p.x, p.y, p.x + p.w, p.y + p.h]; }
    const b = frames().boxes.get(part);
    if (!b) return null;
    const extra = moduleOf(part) && clearsOf(part).length ? 22 : 0;
    return [b[0] - 16, b[1] - 36 - extra, b[2] + 16, b[3] + 16];
  }
  // the links between parts: one per pair, as wide as the projections it stands for (on a log scale), coloured by
  // their kind (grey when they are of several kinds), along ELK's route between the two parts
  const partKind = pl => { const ks = Object.keys(pl.kinds); return ks.length === 1 ? ks[0] : "mixed"; };
  function partLinkPath(pl, boxes) {
    if (pl.route) return routePath(pl.route, 9, true);
    const a = boxes(pl.from), b = boxes(pl.to);
    if (!a || !b) return "";
    const [x1, y1] = [a[2], (a[1] + a[3]) / 2], [x2, y2] = [b[0], (b[1] + b[3]) / 2];
    const c = Math.max(40, Math.abs(x2 - x1) / 2);
    return `M${x1} ${y1} C${x1 + c} ${y1}, ${x2 - c - 9} ${y2}, ${x2 - 9} ${y2}`;
  }
  function drawPartLinks() {
    layers.parts.innerHTML = "";
    const boxes = new Map(), boxOf = part => { if (!boxes.has(part)) boxes.set(part, partBox(part)); return boxes.get(part); };
    for (const pl of view.partLinks) {
      const d = partLinkPath(pl, boxOf), kind = partKind(pl);
      if (!d) continue;
      // a link back (to a part drawn before its source, against the flow): drawn faint until its part is hovered
      const a = boxOf(pl.from), b = boxOf(pl.to);
      pl.back = !!(a && b) && b[0] + b[2] <= a[0] + a[2];
      pl.el = el("path", { d, class: "bp-wire", fill: "none", stroke: kind === "mixed" ? "var(--muted)" : STROKE[kind],
        "stroke-width": Math.min(7, 1.2 + Math.log2(Math.max(1, pl.n)) * .55), "stroke-opacity": .9,
        "stroke-dasharray": kind === "learned" ? "7 4" : kind === "opens" ? "2 4" : "none",
        "marker-end": kind === "opens" ? "" : `url(#${uid}-part-${kind})` }, layers.parts);
      pl.hit = el("path", { d, fill: "none", stroke: "transparent", "stroke-width": 12, style: "cursor:help" }, layers.parts);
      pl.hit.addEventListener("mousemove", ev => showTip(ev, partLinkTip(pl)));
      pl.hit.addEventListener("mouseleave", () => { tip.style.display = "none"; });
      pl.hit.addEventListener("mouseenter", () => hover(null, null, pl));
      pl.hit.addEventListener("mouseleave", unhover);
      pl.srcs = [...pl.sources];
    }
  }
  const KIND_WORD = { "+": "excite", "-": "inhibit", learned: "learned", opens: "open a gate" };
  function partLinkTip(pl) {
    const cut = cutSet(), gone = lesion ? pl.projections.filter(p => cut.has(p)).length : 0;
    return `<b>${esc(short(pl.from))}</b> → <b>${esc(short(pl.to))}</b><br>${pl.n} projection${pl.n > 1 ? "s" : ""}: ` +
      Object.entries(pl.kinds).map(([k, n]) => `${n} ${KIND_WORD[k] || k}`).join(", ") +
      (gone ? `<br><span style="color:var(--bad)">${gone} cut by the lesion “${esc(lesion)}”</span>` : "") +
      `<br><span class="bp-tag">open the parts (their cards, ▸) to see which lines they join</span>`;
  }
  const kindWord = l => l.plastic || l.kind === "learned" ? "learned excitation" : l.kind === "opens" ? "opens a gate (inhibits its hold)"
    : (l.sign || l.kind) === "-" ? "inhibition" : "excitation";
  const weights = (w, plastic) => plastic ? "learned (from 0)" : w[0] === w[1] ? `${w[0]} mV` : `${w[0]} to ${w[1]} mV`;
  function linkTip(l, gone) {
    const s = view.nodes.get(l.source), t = view.nodes.get(l.target), n = l.projections.length;
    return `<b>${esc(s.name)}</b>.${esc(l.out)} → <b>${esc(t.name)}</b>.${esc(l.into)}<br>` +
      `${kindWord(l)} · ${n} projection${n > 1 ? "s" : ""} · ${weights(l.w, l.plastic)}` +
      (gone ? `<br><span style="color:var(--bad)">${gone} cut by the lesion “${esc(lesion)}”</span>` : "") +
      `<br><span class="bp-tag">${l.projections.slice(0, 5).map(esc).join(", ")}${n > 5 ? ", …" : ""}</span>`;
  }
  function header(g, v, w, color) {
    v.band = el("path", { d: `M0 7 a7 7 0 0 1 7 -7 H${w - 7} a7 7 0 0 1 7 7 V${HEAD} H0 z`, fill: `rgba(${color}, .2)` }, g);
    el("text", { x: 9, y: 14, class: "bp-node-title" }, g).textContent = v.name;
    const motif = el("text", { x: 9, y: 25, class: "bp-node-motif" }, g);
    const cutInside = v.internal.filter(x => cutSet().has(x)).length;
    motif.textContent = v.motif + (cutInside ? `  ·  ✂ ${cutInside} inside` : "");
    if (cutInside) motif.setAttribute("style", "fill:var(--bad)");
    const line = valuesLine(v);
    if (line) {
      const t = el("text", { x: 9, y: 37, class: "bp-node-motif bp-node-values" }, g);
      t.textContent = line.length > 64 ? line.slice(0, 63) + "…" : line;
      titled(t, line);
    }
    let right = w - 6;
    const button = (label, title, onClick) => {
      const bw = label.length * 6.5 + 12;
      right -= bw;
      const b = el("g", { class: "bp-badge", transform: `translate(${right},6)` }, g);
      el("rect", { width: bw, height: 16, rx: 8, fill: `rgba(${color}, .35)` }, b);
      el("text", { x: bw / 2, y: 11.5, "text-anchor": "middle", class: "bp-node-motif", style: "fill:var(--ink)" }, b).textContent = label;
      titled(b, title);
      b.addEventListener("mousedown", ev => ev.stopPropagation());
      b.addEventListener("click", ev => { ev.stopPropagation(); onClick(); });
      right -= 4;
    };
    if (v.family) button(v.folded ? `×${v.members.length} ▸` : "◂ fold", v.folded ? "unfold the family" : "fold the family", () => {
      unfolded.has(v.family) ? unfolded.delete(v.family) : unfolded.add(v.family); selected = null; layout();
    });
    if (v.openable) button(v.open ? "⤡ close" : "⤢", v.open ? "close the node" : "open the node: its populations and projections", () => {
      v.open ? opened.delete(v.id) : opened.add(v.id); selected = v.id; layout();
    });
  }
  function drawNodes() {
    layers.nodes.innerHTML = "";
    for (const v of view.nodes.values()) {
      const p = pos[v.id], color = css(MOTIF_COLOR[v.kind || v.motif] || "--m-hand");
      const g = el("g", { transform: `translate(${p.x},${p.y})`, style: "cursor:pointer" }, layers.nodes);
      v.g = g;
      if (v.card) {
        drawCard(g, v, p);
        g.addEventListener("mousedown", ev => startDrag(ev, v));
        v.item = itemByKey.get(v.part);  // none for a copy of a module's block: its own outputs' rates
        g.addEventListener("dblclick", ev => { ev.stopPropagation(); setPart(v.part, true); });
        g.addEventListener("mouseenter", () => hover(v.id, null));
        g.addEventListener("mouseleave", unhover);
        g.dataset.node = v.id;
        continue;
      }
      el("rect", { width: p.w, height: p.h, rx: 7, fill: v.open ? `rgba(${color}, .05)` : "var(--panel)", stroke: `rgb(${color})`,
        "stroke-width": selected === v.id ? 2.5 : 1.2 }, g);
      header(g, v, p.w, color);
      v.color = color; v.portEls = [];
      for (const [sideName, ports] of [["in", v.inputs], ["out", v.outputs]]) for (const port of ports.keys()) {
        const r = portRel[portId(v, sideName, port)];
        if (!r) continue;
        const dot = el("circle", { cx: r[0], cy: r[1], r: PORT_R, fill: sideName === "in" ? "var(--panel)" : `rgb(${color})`, stroke: `rgb(${color})`, "stroke-width": 1.5 }, g);
        v.portEls.push({ dot, pops: ports.get(port), side: sideName });
        const t = el("text", { x: r[0] + (sideName === "in" ? 9 : -9), y: r[1] + 3.5, "text-anchor": sideName === "in" ? "start" : "end", class: "bp-port" }, g);
        titled(t, ports.get(port).join(", ")).insertBefore(document.createTextNode(port), t.firstChild);
      }
      if (v.open) drawInside(g, v);
      g.addEventListener("mousedown", ev => startDrag(ev, v));
      g.addEventListener("mouseenter", () => { if (!v.open) hover(v.id, null); });  // a node opened: on a click only
      g.addEventListener("mouseleave", unhover);
      g.dataset.node = v.id;
    }
    paint();
  }
  // a part not opened: its title, what it holds, the names its lines define, a button that opens it
  function drawCard(whole, v, p) {
    v.far = el("rect", { class: "bp-far-node", rx: 4 }, whole);  // the part as a plain node, drawn far out
    sizeFar(v);
    const g = el("g", { class: "bp-card" }, whole);
    const t = cardText(v), mix = cardMix(v);
    // coloured by what its lines compute: the kind most of them are (the inputs it declares, then grey ones, only
    // when there is nothing else), and a strip along its foot with the share of each kind
    const main = (mix.find(m => m.colour !== GREY && m.colour !== "--m-input") || mix.find(m => m.colour !== GREY)
      || mix[0] || { colour: GREY }).colour;
    v.color = css(main); v.portEls = [];
    const accent = `rgb(${v.color})`;
    el("rect", { width: p.w, height: p.h, rx: 9, fill: "var(--panel)", stroke: accent,
      class: selected === v.id ? "bp-chosen" : "", "stroke-width": selected === v.id ? 2.6 : t.module ? 2.2 : 1.5 }, g);
    v.band = el("path", { d: `M0 9 a9 9 0 0 1 9 -9 H${p.w - 9} a9 9 0 0 1 9 9 V${CARD_HEAD(t)} H0 z`,
      fill: `rgba(${v.color}, .32)` }, g);
    const total = mix.reduce((n, m) => n + m.n, 0), strip = el("g", {}, g);
    let x = 10;
    for (const m of mix) {
      const w = (p.w - 20) * m.n / total;
      el("rect", { x, y: p.h - 9, width: Math.max(1, w - 1.5), height: 4, rx: 2, fill: `rgb(${css(m.colour)})` }, strip);
      x += w;
    }
    titled(strip, mix.map(m => `${m.n} ${m.kinds.join("/")}`).join(" · "));
    t.title.forEach((line, k) => {
      el("text", { x: 12, y: 18 + k * 16, class: "bp-card-title" }, g).textContent = line;
    });
    const y0 = CARD_HEAD(t);
    el("text", { x: 12, y: y0 + 15, class: "bp-card-stats" }, g).textContent = t.stats;
    t.names.forEach((line, k) => {
      el("text", { x: 12, y: y0 + 30 + k * 14, class: "bp-node-motif" }, g).textContent = line;
    });
    for (const [side, x] of [["in", 0], ["out", p.w]]) {  // where the links of its lines come in and go out
      const dot = el("circle", { cx: x, cy: p.h / 2, r: PORT_R, fill: side === "in" ? "var(--panel)" : accent, stroke: accent, "stroke-width": 1.4 }, g);
      v.portEls.push({ dot, pops: side === "in" ? v.inputs.get("in") : v.outputs.get("out"), side });
    }
    const label = "open ▸", bw = label.length * 6.5 + 14;
    const b = el("g", { class: "bp-badge", transform: `translate(${p.w - bw - 8},${y0 + 3})` }, g);
    el("rect", { width: bw, height: 16, rx: 8, fill: accent, "fill-opacity": .3 }, b);
    el("text", { x: bw / 2, y: 11.5, "text-anchor": "middle", class: "bp-node-motif", style: "fill:var(--ink)" }, b).textContent = label;
    titled(b, "open the part: a node per line, with the links between them (or double-click the card)");
    b.addEventListener("mousedown", ev => ev.stopPropagation());
    b.addEventListener("click", ev => { ev.stopPropagation(); setPart(v.part, true); });
    titled(whole, v.part);
  }
  function sizeFar(v) {  // its size on the screen at least that of a small node, whatever the zoom
    const p = pos[v.id], w = Math.max(p.w, 22 / T.k), h = Math.max(Math.min(p.h, (16 + 200 * Math.max(0, T.k - .15)) / T.k), 8 / T.k);
    for (const [k, x] of [["x", (p.w - w) / 2], ["y", (p.h - h) / 2], ["width", w], ["height", h]]) v.far.setAttribute(k, x.toFixed(1));
    v.far.setAttribute("rx", (Math.min(4 / T.k, h / 3)).toFixed(1));
  }
  // inside a node opened, in the node's own coordinates (so that it moves with the node)
  function drawInside(g, v) {
    const ins = v.inside, boxes = pos[v.id].boxes, kinds = G.kinds, cut = cutSet();
    const at = pop => boxes[boxId(v, pop)];
    const edgesG = el("g", {}, g), boxesG = el("g", {}, g);
    const lockAt = b => [b.x + b.w - 10, b.y + 2];
    v.innerEls = []; v.boxEls = {};  // each drawn with the populations it touches, for emphasize
    for (const e of ins.edges) {
      const a = at(e.from), b = at(e.to);
      if (!a || !b) continue;
      const [x2, y2] = e.kind === "opens" ? lockAt(b) : [b.x, b.y + b.h / 2];
      const path = stroke(edgesG, curve(a.x + a.w, a.y + a.h / 2, x2 + (e.kind === "opens" ? 6 : 0), y2), e.kind, e.projections.length, e.projections.filter(x => cut.has(x)).length);
      titled(path, `${e.from} → ${e.to}: ${kindWord(e)}, ${e.projections.length} projection${e.projections.length > 1 ? "s" : ""}, ${weights(e.w, e.kind === "learned")}`);
      v.innerEls.push({ el: path, pops: [e.from, e.to], src: [e.from], kind: e.kind });
    }
    for (const c of ins.cross) {
      const b = at(c.box), r = portRel[portId(v, c.side, c.port)];
      if (!b || !r) continue;
      const d = c.side === "in"
        ? curve(r[0], r[1], ...(c.kind === "opens" ? [lockAt(b)[0] + 6, lockAt(b)[1]] : [b.x, b.y + b.h / 2]))
        : curve(b.x + b.w, b.y + b.h / 2, r[0] + 6, r[1]);
      const path = stroke(edgesG, d, c.kind, c.projections.length, c.projections.filter(x => cut.has(x)).length, c.side === "out" ? { "marker-end": "" } : {});
      titled(path, `${c.side === "in" ? `${c.port} → ${c.box}` : `${c.box} → ${c.port}`}: ${kindWord(c)}, ${c.projections.length} projection${c.projections.length > 1 ? "s" : ""}`);
      v.innerEls.push({ el: path, pops: [c.box], far: c.far, src: c.side === "in" ? [...c.far] : [c.box], kind: c.kind });
    }
    for (const x of ins.self) {  // self-excitation: a loop over the box
      const b = at(x.source);
      if (!b) continue;
      const path = el("path", { d: `M${b.x + b.w - 26} ${b.y} c0 -14, 18 -14, 18 0`, fill: "none", stroke: STROKE[x.sign], "stroke-width": 1.4,
        "marker-end": `url(#${uid}-${MARK[x.sign]})` }, edgesG);
      titled(path, `${x.source} onto itself: ${x.sign === "-" ? "inhibition" : "excitation"} (${x.w} mV)`);
      v.innerEls.push({ el: path, pops: [x.source], src: [x.source] });
    }
    for (const pop of ins.boxes) {
      const b = at(pop);
      if (!b) continue;
      const kind = kinds[pop] || "?", color = css(KIND_COLOR(kind));
      const bg = el("g", { transform: `translate(${b.x},${b.y})`, style: "cursor:pointer" }, boxesG);
      const rect = el("rect", { width: b.w, height: b.h, rx: 5, fill: "var(--panel)", stroke: `rgb(${color})`,
        "stroke-width": selected === boxId(v, pop) ? 2.2 : 1 }, bg);
      v.boxPaint = v.boxPaint || {};
      v.boxPaint[pop] = { rect, color };
      el("text", { x: 7, y: 13, class: "bp-box-title" }, bg).textContent = pop;
      if (NAMES[pop]) titled(bg, pop + meant(pop));
      el("text", { x: 7, y: 24, class: "bp-node-motif" }, bg).textContent = kind;
      const lk = ins.locks.get(pop);
      if (lk) {
        const icon = el("text", { x: b.w - 15, y: 13, class: "bp-lock" }, bg);
        icon.textContent = "🔒";
        v.boxPaint[pop].lock = icon; v.boxPaint[pop].openers = [...new Set(lk.releasers.map(r => r.from))];
        titled(icon, `a gate by disinhibition: ${lk.hold || "its hold"} keeps it shut` +
          (lk.held ? ` (${lk.held.w} mV)` : "") + `; opened by ${lk.releasers.map(r => r.port ? `${r.from} (port ${r.port})` : r.from).join(", ") || "nothing"}`);
      }
      v.boxEls[pop] = bg;
      bg.dataset.node = v.id; bg.dataset.pop = pop;
      bg.addEventListener("mousedown", ev => {
        ev.stopPropagation();
        drag = { box: true, x: ev.clientX, y: ev.clientY, moved: false, v, pop };
      });
      bg.addEventListener("mouseenter", () => hover(null, boxId(v, pop)));
      bg.addEventListener("mouseleave", unhover);
    }
  }
  // hovering: the emphasis follows at most once a frame, and leaving waits a moment, so that going from one node or
  // population to the next changes only the links of the two (when all is opened, a change over the whole drawing
  // repaints thousands of elements)
  let leaving = 0, emphasizing = 0;
  const emphasizeSoon = () => { if (!emphasizing) emphasizing = requestAnimationFrame(() => { emphasizing = 0; emphasize(); }); };
  let hoveredPart = null;  // a link between parts, hovered
  function hover(node, box, partLink = null) {
    clearTimeout(leaving); leaving = 0; hovered = node; hoveredBox = box; hoveredPart = partLink; emphasizeSoon();
  }
  function unhover() {
    clearTimeout(leaving);
    leaving = setTimeout(() => { leaving = 0; hovered = null; hoveredBox = null; hoveredPart = null; emphasizeSoon(); }, 120);
  }
  // shown or hidden (a link between parts drawn line by line: only for the node hovered or chosen)
  const showEl = (e, on) => { const v = on ? "" : "none"; if (e && e.style.display !== v) e.style.display = v; };
  // an opacity set only when it changes: the elements whose emphasis is the same are not repainted
  const fade = (e, v) => { if (e.bpFade !== v) { e.bpFade = v; e.style.opacity = v; } };
  // the links of the node hovered or chosen, and the nodes found; or, for a population of a node opened (hovered
  // or chosen), its links inside, across the border and outside, and the populations they join
  function emphasize() {
    if (!view || !layers.nodes) return;
    const box = hoveredBox || (selected && selected.includes("::pop::") ? selected : null);
    const [boxNode, boxPop] = box ? box.split("::pop::") : [null, null];
    // a gate drawn with a lock stands for its hold too: what releases the hold (from other nodes, too) is its link
    const boxRaw = box && view.nodes.get(boxNode) && view.nodes.get(boxNode).raw;
    const theBox = new Set(box ? [boxPop, ...(boxRaw && !showHolds ? Object.keys(boxRaw.holds).filter(h => boxRaw.holds[h] === boxPop) : [])] : []);
    const focus = hovered || (selected && selected.split("::pop::")[0]), q = find.value.trim().toLowerCase();
    const along = pl => l => view.nodes.get(l.source).part === pl.from && view.nodes.get(l.target).part === pl.to;
    const onPart = hoveredPart && along(hoveredPart);
    for (const l of view.links) if (l.el) {
      const on = onPart ? onPart(l) : box
        ? (l.source === boxNode || l.target === boxNode) && l.ends.some(([s, t]) => theBox.has(s) || theBox.has(t))
        : !focus || l.source === focus || l.target === focus;
      if (l.hidden) { showEl(l.el, on && (onPart || box || focus)); showEl(l.hit, on && (onPart || box || focus)); }
      fade(l.el, on && !(onPart && !l.hidden) ? "" : .1);
    }
    // the links between parts: those of the part hovered or chosen (its card, or a node of it) brought forward
    const focusPart = box ? view.nodes.get(boxNode).part : focus && view.nodes.get(focus) ? view.nodes.get(focus).part : null;
    const focusCard = focus && view.nodes.get(focus) && view.nodes.get(focus).card;
    for (const pl of view.partLinks) if (pl.el) {
      const mine = hoveredPart ? pl === hoveredPart : focusPart && (pl.from === focusPart || pl.to === focusPart);
      const from = !hoveredPart && pl.from === focusPart, to = !hoveredPart && pl.to === focusPart;
      pl.el.classList.toggle("bp-outof", from || pl === hoveredPart); pl.el.classList.toggle("bp-into", to && !from);
      fade(pl.el, hoveredPart || focusPart ? (mine ? (focusCard || hoveredPart ? 1 : .35) : .07) : pl.back ? .14 : .55);
    }
    // inside the nodes opened: in the population's own node, what touches it; in the others, the links across their
    // border whose far end is the population, and the populations they reach. A node focused (hovered or chosen, not
    // a population of it) does the same with all its populations, in the nodes opened other than itself
    const node = !box && focus && view.nodes.get(focus);
    const from = box ? theBox : node ? new Set(node.members.flatMap(m => m.pops)) : null;
    for (const v of view.nodes.values()) {
      if (!v.innerEls) continue;
      const mine = box ? v.id === boxNode : node && v.id === node.id, lit = from && !(node && mine);
      const near = new Set(box && mine ? [boxPop] : []);
      for (const e of v.innerEls) {
        const on = !lit || (box && mine ? e.pops.includes(boxPop) : !!(e.far && [...e.far].some(p => from.has(p))));
        fade(e.el, on ? "" : .08);
        if (lit && on) e.pops.forEach(p => near.add(p));
      }
      for (const [pop, bg] of Object.entries(v.boxEls)) fade(bg, !lit || near.has(pop) ? "" : .35);
    }
    for (const v of view.nodes.values()) {
      if (!v.g) continue;
      const match = !q || v.name.toLowerCase().includes(q) || v.members.some(m => m.pops.some(p => p.toLowerCase().includes(q)));
      fade(v.g, match ? "" : .25);
      if (v.far) v.far.classList.toggle("bp-chosen", selected === v.id);
    }
    if (distant) placeNames();
  }
  // the names shown over the drawing zoomed far out, in this order while there is room: the part chosen, the one under
  // the pointer, its neighbours, and the parts lit well above their own median now
  const names = $(".bp-names");
  function placeNames() {
    if (!distant || !view || !view.partLinks) { names.innerHTML = ""; return; }
    const over = hovered && view.nodes.get(hovered) ? view.nodes.get(hovered).part : null, order = new Map();
    const want = (part, cls) => { if (part && !order.has(part)) order.set(part, cls); };
    if (units === "parts") want(chosen, "bp-name-chosen");
    want(over, "bp-name-over");
    if (hoveredPart) { want(hoveredPart.from, "bp-name-over"); want(hoveredPart.to, "bp-name-over"); }
    if (over) for (const pl of view.partLinks) {
      if (pl.to === over) want(pl.from, "bp-name-in");
      if (pl.from === over) want(pl.to, "bp-name-out");
    }
    if (A && !stopped && units === "parts") {
      const lit_ = items.map(it => [level(it) - it.median, it]).filter(x => x[0] >= UNUSUAL).sort((a, b) => b[0] - a[0]);
      for (const [, it] of lit_) want(it.key, "bp-name-lit");
    }
    if (!A) for (const part of G.parts || []) want(part, "");  // nothing recorded: every name there is room for
    const W = svg.clientWidth, H = svg.clientHeight, put = [], html = [];
    for (const [part, cls] of order) {
      const b = boxIn(part);
      if (!b) continue;
      const card = view.nodes.has("P:" + part), half = card ? Math.max((b[2] - b[0]) * T.k, 22) / 2 : (b[2] - b[0]) * T.k / 2;
      const cx = T.x + (b[0] + b[2]) / 2 * T.k, y = card ? T.y + (b[1] + b[3]) / 2 * T.k : T.y + b[1] * T.k - 10;
      if (cx < 0 || cx > W || y < 0 || y > H) continue;
      const text = short(part), w = text.length * 6.9 + 12;
      const sides = card ? [cx + half + 3, cx - half - 3 - w] : [cx - half];
      const x = sides.find(x => x >= 0 && x + w <= W && !put.some(q => Math.abs(q.y - y) < 18 && x < q.x1 && x + w > q.x0));
      if (x === undefined) continue;
      put.push({ y, x0: x, x1: x + w });
      html.push(`<span class="${cls}" style="${x < cx && card ? `right:${(W - x - w).toFixed(0)}px` : `left:${x.toFixed(0)}px`};top:${(y - 9).toFixed(0)}px">${esc(text)}</span>`);
    }
    names.innerHTML = html.join("");
  }
  function boxIn(part) {
    if (!boxCache.has(part)) {
      const b = partBox(part);
      if (b) boxCache.set(part, b); else return null;
    }
    return boxCache.get(part);
  }
  function showTip(ev, html) {
    const r = $(".bp-view").getBoundingClientRect();
    tip.innerHTML = html; tip.style.display = "block";
    tip.style.left = Math.max(4, Math.min(ev.clientX - r.left + 14, r.width - 370)) + "px"; tip.style.top = (ev.clientY - r.top + 14) + "px";
  }

  // ---- the side panel: a node's ports, populations and links; or a population of a node opened ----
  const list = (arr, max = 14) => arr.slice(0, max).map(named).join(", ") + (arr.length > max ? `, … (${arr.length})` : "");
  const none = "<li class='bp-tag'>none</li>";
  // what a node's activity is read from: its outputs (else all its populations), at most 12
  const watched = v => (v.outputs.size ? [...v.outputs.values()].flat() : v.members.flatMap(m => m.pops)).slice(0, 12);
  function cardDetails(v) {
    const t = cardText(v), lines = new Map(), it = itemByKey.get(v.part), copy = copyOf.get(v.part);
    for (const n of v.members) if (!lines.has(n.where || n.text)) lines.set(n.where || n.text, n);
    const joined = dir => view.partLinks.filter(pl => (dir === "in" ? pl.to : pl.from) === v.part).sort((a, b) => b.n - a.n);
    const byPart = dir => joined(dir).map(pl => { const other = dir === "in" ? pl.from : pl.to; return `<li title="${esc(other)}">${esc(short(other))} <span class="bp-tag">(${
        Object.entries(pl.kinds).map(([k, n]) => `${n} ${KIND_WORD[k] || k}`).join(", ")})</span></li>`; }).join("");
    const isOpen = !view.nodes.has("P:" + v.part), m = moduleOf(v.part), group = (NAMED[copy ? copy.module : v.part] || [])[1];
    side.innerHTML = `<h3 class="bp-name">${esc(short(v.part))}</h3><div class="bp-meta">${group ? esc(group) + " · " : ""}${esc(t.stats)}</div>` +
      `<p class="bp-says">${esc(m ? t.title.join(", ") : v.part)}</p>` +
      (A ? `<div class="bp-panel-chart" title="the highest rate among its outputs; a click sets the time"></div>` : "") +
      `<p class="bp-meta"><span class="bp-in">${joined("in").length} parts in</span>, <span class="bp-out">${joined("out").length} parts out</span> ` +
      `<button class="bp-open-part">${isOpen ? "Close the part" : "Open the part"}</button></p>` +
      `<h4>its lines (${lines.size})</h4><ul>${[...lines.values()].slice(0, 60).map(n =>
        `<li><b>${esc(readable(n.group || n.name).split(" · ")[0])}</b> <span class="bp-tag">${esc(n.text || "")}</span></li>`).join("")}${lines.size > 60 ? "<li>…</li>" : ""}</ul>` +
      `<h4>from the parts</h4><ul>${byPart("in") || none}</ul><h4>to the parts</h4><ul>${byPart("out") || none}</ul>`;
    side.querySelector(".bp-open-part").onclick = () => setPart(v.part, !isOpen);
    if (it) panelChart([it.name], [it.series]); else panelChart(watched(v));
  }
  // a part as its card has it, whether it is drawn closed or opened
  const partOfView = part => view.nodes.get("P:" + part) || { part, card: true, outputs: new Map([["out", []]]),
    members: G.nodes.filter(n => n.part === part || partOf(n) === part) };
  // an item chosen from the page: its details, its node marked and brought into view where it isn't
  function choose(key) {
    const it = itemByKey.get(key);
    if (!it || !view) return;
    const raws = new Set(it.raws), shown = [...view.nodes.values()].filter(v => v.members.some(m => raws.has(m)));
    if (!shown.length) return;
    tell(key);
    selected = units === "nodes" || shown[0].card ? shown[0].id : null;
    units === "parts" ? cardDetails(partOfView(it.key)) : details(shown[0]);
    drawFrames(); drawNodes(); emphasize();
    const r = svg.getBoundingClientRect(), xs = shown.map(v => pos[v.id]);
    const cx = T.x + (Math.min(...xs.map(p => p.x)) + Math.max(...xs.map(p => p.x + p.w))) / 2 * T.k;
    const cy = T.y + (Math.min(...xs.map(p => p.y)) + Math.max(...xs.map(p => p.y + p.h))) / 2 * T.k;
    if (cx < 20 || cy < 20 || cx > r.width - 20 || cy > r.height - 20) { T.x += r.width / 2 - cx; T.y += r.height / 2 - cy; fitted = false; apply(); }
  }
  function details(v) {
    if (v.card) return cardDetails(v);
    const kinds = G.kinds, cut = cutSet();
    const pops = v.members.flatMap(m => m.pops), byKind = {};
    pops.forEach(p => { (byKind[kinds[p] || "?"] ||= []).push(p); });
    const ports = m => [...m.entries()].map(([p, xs]) => `<li><b>${esc(p)}</b>: ${list(xs, 8)}</li>`).join("");
    const links = dir => view.links.filter(l => (dir === "in" ? l.target : l.source) === v.id).map(l => {
      const other = view.nodes.get(dir === "in" ? l.source : l.target);
      return `<li>${dir === "in" ? `${esc(other.name)}.${esc(l.out)} → ${esc(l.into)}` : `${esc(l.out)} → ${esc(other.name)}.${esc(l.into)}`}` +
        ` <span class="bp-tag">(${l.plastic ? "learned" : l.sign === "-" ? "inhibits" : "excites"}, ${l.projections.length})</span></li>`;
    }).join("");
    const cutInside = v.internal.filter(x => cut.has(x));
    side.innerHTML =
      `<h3 class="bp-name">${esc(v.name)}${v.folded ? ` ×${v.members.length}` : ""}</h3><div class="bp-meta">${v.text ? `${esc(v.kind)} · ${esc(v.where)}` : esc(v.motif)} · ${esc(short(v.part))}</div>` +
      (v.text ? `<pre class="bp-line">${esc(v.text)}</pre>` : "") +
      (v.values && Object.keys(v.values).length ? `<h4>values (circuit.params, resolved)</h4><ul>${Object.entries(v.values).map(([role, vs]) =>
        `<li><b>${esc(role)}</b>: ${esc(flat(vs))}</li>`).join("")}</ul>` : "") +
      (A ? `<h4>activity (${v.outputs.size ? "its outputs" : "its populations"}, Hz)</h4><div class="bp-panel-chart"></div>` : "") +
      (v.folded ? `<h4>members</h4><div>${list(v.members.map(m => m.name), 30)}</div>` : "") +
      `<h4>inputs</h4><ul>${ports(v.inputs) || none}</ul><h4>outputs</h4><ul>${ports(v.outputs) || none}</ul>` +
      `<h4>populations (${pops.length})</h4><ul>${Object.entries(byKind).map(([k, xs]) => `<li><b>${esc(k)}</b> (${xs.length}): ${list(xs, 10)}</li>`).join("")}</ul>` +
      `<h4>inside</h4><div>${v.internal.length} projections between its own populations` +
      (cutInside.length ? `; <span style="color:var(--bad)">${cutInside.length} cut by “${esc(lesion)}”: ${list(cutInside, 6)}</span>` : "") +
      (v.openable && !v.open ? ` · open it (⤢) to see them` : "") + `</div>` +
      `<h4>links in</h4><ul>${links("in") || none}</ul><h4>links out</h4><ul>${links("out") || none}</ul>`;
    panelChart([...watched(v)]);
  }
  function popDetails(v, pop) {
    const raw = v.raw, kind = G.kinds[pop] || "?", cut = cutSet();
    const hold = raw.holds && Object.keys(raw.holds).find(h => raw.holds[h] === pop);
    const named = x => `${esc(x.name)}${cut.has(x.name) ? ` <span style="color:var(--bad)">(cut)</span>` : ""}`;
    const inner = dir => raw.inner.filter(x => (dir === "in" ? x.target : x.source) === pop).map(x =>
      `<li>${dir === "in" ? esc(x.source) : esc(x.target)} <span class="bp-tag">(${x.plastic ? "learned" : x.sign === "-" ? "inhibits" : "excites"}, ${x.w} mV; ${named(x)})</span></li>`).join("");
    const outer = dir => G.links.filter(l => (dir === "in" ? l.target : l.source) === raw.id).flatMap(l => l.ends
      .map(([s, t], k) => [s, t, l.projections[k], l]).filter(([s, t]) => (dir === "in" ? t : s) === pop))
      .map(([s, t, name, l]) => `<li>${dir === "in" ? esc(s) : esc(t)} <span class="bp-tag">(${l.plastic ? "learned" : l.sign === "-" ? "inhibits" : "excites"}; ${named({ name })})</span></li>`).join("");
    side.innerHTML = `<h3 class="bp-name">${esc(pop)}</h3><div class="bp-meta">${esc(kind)} · in ${esc(raw.name)} (${esc(raw.motif)})</div>` +
      (NAMES[pop] ? `<div class="bp-meta">stands for <b>${esc(NAMES[pop])}</b> (the protocol's display)</div>` : "") +
      (A ? `<h4>activity (Hz)</h4><div class="bp-panel-chart"></div>` : "") +
      (hold ? `<h4>its hold</h4><div>${esc(hold)} keeps it shut; what inhibits ${esc(hold)} opens it:</div><ul>${
        raw.inner.filter(x => x.target === hold).map(x => `<li>${esc(x.source)} <span class="bp-tag">(${x.w} mV)</span></li>`).join("") +
        G.links.filter(l => l.target === raw.id).flatMap(l => l.ends.filter(([, t]) => t === hold).map(([s]) => `<li>${esc(s)} <span class="bp-tag">(from outside)</span></li>`)).join("") || none}</ul>` : "") +
      `<h4>from inside the node</h4><ul>${inner("in") || none}</ul><h4>to inside the node</h4><ul>${inner("out") || none}</ul>` +
      `<h4>from outside</h4><ul>${outer("in") || none}</ul><h4>to outside</h4><ul>${outer("out") || none}</ul>`;
    panelChart([pop]);
  }

  // ---- interaction: drag nodes, pan, zoom ----
  let drag = null;
  const pinned = new Set();  // probe windows pinned to the canvas: their place in the drawing's coordinates
  const placePinned = w => {
    const s = T.k / w.k0;  // the zoom since the window was pinned
    w.win.style.left = (T.x + w.wx * T.k) + "px"; w.win.style.top = (T.y + w.wy * T.k) + "px";
    w.win.style.transformOrigin = "0 0"; w.win.style.transform = `scale(${s})`;
    if (Math.abs((w.chart.scale || 1) - s) > 1e-3) { w.chart.scale = s; w.chart.draw(); }
  };
  // the view moved: at most once a frame (a wheel or a drag sends several events a frame). Zoomed out, the small
  // labels (ports, kinds, populations, locks: under 4 px on screen) are hidden, so the many nodes draw faster
  let applying = 0;
  const applyNow = () => {
    applying = 0;
    world.setAttribute("transform", `translate(${T.x},${T.y}) scale(${T.k})`);
    svg.classList.toggle("bp-far", T.k < .4);
    const far = T.k < FAR && !!view && [...view.nodes.values()].some(v => v.card);
    if (far !== distant) { distant = far; svg.classList.toggle("bp-distant", far); paint(); }
    if (far) for (const v of view.nodes.values()) if (v.far) sizeFar(v);
    placeNames();
    for (const w of pinned) placePinned(w);
  };
  const apply = () => { if (!applying) applying = requestAnimationFrame(applyNow); };
  function startDrag(ev, v) { ev.stopPropagation(); drag = { node: v, x: ev.clientX, y: ev.clientY, moved: false }; }
  // pan: the left button on the background, or the middle or right button anywhere (over a node too, without moving it)
  svg.addEventListener("mousedown", ev => {
    if (ev.button === 0) return;
    ev.preventDefault(); ev.stopPropagation();
    drag = { pan: true, other: true, x: ev.clientX, y: ev.clientY, x0: ev.clientX, y0: ev.clientY, target: ev.target };
    svg.classList.add("bp-panning");
  }, true);
  svg.addEventListener("mousedown", ev => {
    if (ev.button !== 0) return;
    drag = { pan: true, x: ev.clientX, y: ev.clientY }; svg.classList.add("bp-panning");
  });
  svg.addEventListener("contextmenu", ev => ev.preventDefault());
  svg.addEventListener("auxclick", ev => ev.preventDefault());
  const onMove = ev => {
    if (!drag) return;
    const dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
    if (Math.abs(dx) + Math.abs(dy) > 2) drag.moved = true;
    drag.x = ev.clientX; drag.y = ev.clientY;
    if (drag.pan) { T.x += dx; T.y += dy; fitted = false; apply(); return; }
    if (drag.box) return;
    // a node, or a frame with its nodes: moved, the frames drawn again, and the links that end on them or on a
    // frame's port (a module's clears) traced again
    const moved = drag.nodes || [drag.node], ids = new Set(moved.map(v => v.id));
    for (const v of moved) {
      const p = pos[v.id]; p.x += dx / T.k; p.y += dy / T.k;
      v.g.setAttribute("transform", `translate(${p.x},${p.y})`);
    }
    boxCache.clear(); drawFrames(); if (distant) placeNames();
    // a route of ELK's moves with its two ends, and is given up for a curve when only one of them moves
    const shift = l => { l.route = l.route.map(([x, y]) => [x + dx / T.k, y + dy / T.k]); };
    for (const l of view.links) if (l.clears || ids.has(l.source) || ids.has(l.target)) {
      if (l.route) ids.has(l.source) && ids.has(l.target) ? shift(l) : delete l.route;
      const d = linkPath(l); l.el.setAttribute("d", d); l.hit.setAttribute("d", d);
    }
    const parts = new Set(moved.map(v => v.part)), whole = !!drag.nodes || moved[0].card;
    const boxes = new Map(), boxOf = part => { if (!boxes.has(part)) boxes.set(part, partBox(part)); return boxes.get(part); };
    for (const pl of view.partLinks) if (pl.el && (parts.has(pl.from) || parts.has(pl.to))) {
      if (pl.route) whole && parts.has(pl.from) && parts.has(pl.to) ? shift(pl) : delete pl.route;
      const d = partLinkPath(pl, boxOf); pl.el.setAttribute("d", d); pl.hit.setAttribute("d", d);
    }
  };
  const onUp = ev => {
    if (drag && drag.other && !drag.moved && ev && ev.button === 2) menu(drag.target, drag.x0, drag.y0);
    const pick = v => tell((itemOfRaw.get(v.members[0].id) || {}).key || null);
    if (drag && drag.box && !drag.moved) { selected = boxId(drag.v, drag.pop); popDetails(drag.v, drag.pop); drawNodes(); emphasize(); pick(drag.v); }
    else if (drag && drag.node && !drag.moved) { selected = drag.node.id; pick(drag.node); details(drag.node); drawNodes(); emphasize(); }
    else if (drag && drag.pan && !drag.other && !drag.moved && (selected || chosen)) { selected = null; tell(null); empty(); drawFrames(); drawNodes(); emphasize(); }
    drag = null; svg.classList.remove("bp-panning");
  };
  window.addEventListener("mousemove", onMove);
  window.addEventListener("mouseup", onUp);
  svg.addEventListener("wheel", ev => {
    ev.preventDefault();
    const r = svg.getBoundingClientRect(), mx = ev.clientX - r.left, my = ev.clientY - r.top;
    const k = Math.min(3, Math.max(.05, T.k * Math.exp(-ev.deltaY * .0015)));
    T.x = mx - (mx - T.x) * k / T.k; T.y = my - (my - T.y) * k / T.k; T.k = k; fitted = false; apply();
  }, { passive: false });
  function fit() { fitTo(Object.values(pos)); fitted = true; }  // the whole graph
  function fitTo(xs, most = 1.2) {  // the boxes `xs` in view, zoomed in at most `most`
    fitted = false;
    const r = svg.getBoundingClientRect();
    if (!xs.length || !xs[0] || !r.width) return;
    const x0 = Math.min(...xs.map(p => p.x)) - 40, y0 = Math.min(...xs.map(p => p.y)) - 60;
    const x1 = Math.max(...xs.map(p => p.x + p.w)) + 40, y1 = Math.max(...xs.map(p => p.y + p.h)) + 40;
    const top = Math.max(0, $(".bp-bar").getBoundingClientRect().bottom - r.top), high = r.height - top;  // a bar over the drawing
    T.k = Math.min(most, r.width / (x1 - x0), high / (y1 - y0));
    T.x = (r.width - (x1 - x0) * T.k) / 2 - x0 * T.k; T.y = top + (high - (y1 - y0) * T.k) / 2 - y0 * T.k; apply();
  }

  const resized = new ResizeObserver(() => { if (fitted && view) fit(); else apply(); });
  resized.observe($(".bp-view"));

  // ---- charts: a population's rate over the run, the phases behind, the time chosen as a line; a click sets it ----
  const PALETTE = ["#4e79a7", "#f28e2b", "#e15759", "#59a14f", "#b07aa1", "#76b7b2", "#edc948", "#ff9da7", "#9c755f", "#bab0ac", "#2f8fd0", "#d0602f"];
  const charts = new Set();
  function chart(host, pops, given = null) {  // given: the series to draw, else each population's own
    const canvas = document.createElement("canvas"), legend = document.createElement("div");
    canvas.className = "bp-chart"; legend.className = "bp-chart-legend";
    host.appendChild(canvas); host.appendChild(legend);
    legend.innerHTML = pops.length > 1 ? pops.map((p, k) => `<span><i style="background:${PALETTE[k % PALETTE.length]}"></i>${esc(p + meant(p))}</span>`).join("") : "";
    const c = { host, canvas, pops, draw() {
      if (!canvas.isConnected) { charts.delete(c); return; }
      const w = canvas.clientWidth, h = canvas.clientHeight, dpr = window.devicePixelRatio || 1;
      if (!w || !h) return;
      const sharp = dpr * Math.min(4, c.scale || 1);  // drawn at the scale it is shown at (a pinned probe zoomed)
      canvas.width = Math.round(w * sharp); canvas.height = Math.round(h * sharp);
      const ctx = canvas.getContext("2d"); ctx.setTransform(sharp, 0, 0, sharp, 0, 0); ctx.clearRect(0, 0, w, h);
      const left = 30, bottom = 14, pw = w - left - 4, ph = h - bottom - 4, x = tt => left + tt / end * pw;
      phases.forEach((p, k) => { if (k % 2) { ctx.fillStyle = css("--grid"); ctx.fillRect(x(p.start), 2, x(p.end) - x(p.start), ph); } });
      const data = given || pops.map(series);
      if (c.top === undefined) c.top = Math.max(20, ...data.map(s => s ? s.reduce((m, v) => Math.max(m, v), 0) : 0));
      const top = c.top;
      ctx.fillStyle = css("--muted"); ctx.font = `11px ${getComputedStyle(root).fontFamily}`;
      ctx.fillText(`${Math.round(top)}`, 2, 10); ctx.fillText("0", 2, ph + 2); ctx.fillText(`${Math.round(end)} ms`, w - 52, h - 2);
      data.forEach((s, k) => {
        if (!s) return;
        if (given) {  // the highest rate of a part: an area, a column a pixel (the highest of the bins under it)
          ctx.fillStyle = css("--area");
          for (let px = 0; px < pw; px++) {
            let v = 0;
            for (let i = Math.floor(px / pw * s.length), to = Math.max(i + 1, Math.floor((px + 1) / pw * s.length)); i < to; i++) if (s[i] > v) v = s[i];
            if (v) ctx.fillRect(left + px, 2 + ph - v / top * ph, 1, v / top * ph);
          }
          return;
        }
        ctx.strokeStyle = PALETTE[k % PALETTE.length]; ctx.lineWidth = 1.3; ctx.beginPath();
        for (let i = 0; i < s.length; i++) { const xx = x((i + .5) * A.bin), yy = 2 + ph - s[i] / top * ph; i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); }
        ctx.stroke();
      });
      ctx.strokeStyle = css("--now"); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x(now), 2); ctx.lineTo(x(now), ph + 2); ctx.stroke();
      ctx.fillStyle = css("--ink");
      const i = Math.floor(now / A.bin), at = pops.map((p, k) => [k, given ? given[k][i] || 0 : rateAt(p)]).sort((a, b) => b[1] - a[1]).slice(0, 3);
      const says = at.map(([k, r]) => `${pops.length > 1 ? pops[k] + " " : ""}${Math.round(r)} Hz`).join(" · ");
      ctx.strokeStyle = css("--panel"); ctx.lineWidth = 3; ctx.lineJoin = "round"; ctx.strokeText(says, left + 4, 11);  // readable over the rates
      ctx.fillText(says, left + 4, 11);
    } };
    canvas.addEventListener("click", ev => {
      const r = canvas.getBoundingClientRect(), left = 30, pw = r.width - left - 4;
      setNow((ev.clientX - r.left - left) / pw * end);
    });
    charts.add(c); c.draw();
    return c;
  }
  function panelChart(pops, given = null) {
    const host = side.querySelector(".bp-panel-chart");
    if (A && host) chart(host, pops, given);
  }

  // ---- probes: windows over the blueprint, each tracking a node's or a population's activity ----
  const probes = $(".bp-probes");
  let menuEl = null, probeCount = 0;
  function closeMenu() { if (menuEl) { menuEl.remove(); menuEl = null; } }
  function menu(target, cx, cy) {
    closeMenu();
    const boxEl = target && target.closest && target.closest("[data-pop]"), nodeEl = target && target.closest && target.closest("[data-node]");
    if (!nodeEl) return;
    const v = view.nodes.get(nodeEl.dataset.node), pop = boxEl ? boxEl.dataset.pop : null;
    if (!v) return;
    const r = $(".bp-view").getBoundingClientRect();
    menuEl = document.createElement("div");
    menuEl.className = "bp-menu";
    menuEl.style.left = (cx - r.left) + "px"; menuEl.style.top = (cy - r.top) + "px";
    const item = (label, onClick) => {
      const b = document.createElement("button"); b.textContent = label;
      b.onclick = () => { closeMenu(); onClick(); }; menuEl.appendChild(b);
    };
    if (!A) item("no recording: nothing to track", () => {});
    else if (pop) item(`track the activity of ${pop}`, () => probe(pop, [pop], cx - r.left, cy - r.top));
    else item(`track the activity of ${v.name}${v.folded ? ` ×${v.members.length}` : ""} (${v.outputs.size ? "its outputs" : "its populations"})`,
      () => probe(v.name, watched(v), cx - r.left, cy - r.top));
    $(".bp-view").appendChild(menuEl);
  }
  window.addEventListener("mousedown", ev => { if (menuEl && !menuEl.contains(ev.target)) closeMenu(); });
  function probe(name, pops, x, y) {
    const win = document.createElement("div");
    win.className = "bp-probe";
    const k = probeCount++ % 6;
    win.style.left = Math.max(4, x + 12 + k * 14) + "px"; win.style.top = Math.max(4, y + 12 + k * 14) + "px";
    win.innerHTML = `<div class="bp-probe-head"><b>${esc(name)}</b><span class="bp-meta">${pops.length > 1 ? pops.length + " populations" : "Hz"}</span>
      <button class="bp-probe-min" title="minimize: the title bar only">–</button>
      <button class="bp-probe-pin" title="pin to the canvas: it moves with the drawing">📌</button>
      <button class="bp-probe-close" title="stop tracking">×</button></div><div class="bp-probe-body"></div>`;
    probes.appendChild(win);
    const c = chart(win.querySelector(".bp-probe-body"), pops);
    const head = win.querySelector(".bp-probe-head");
    head.addEventListener("mousedown", ev => {  // move the window by its title bar
      if (ev.target.closest("button")) return;
      ev.preventDefault(); ev.stopPropagation();
      const x0 = ev.clientX - win.offsetLeft, y0 = ev.clientY - win.offsetTop;
      const move = e => {
        win.style.left = (e.clientX - x0) + "px"; win.style.top = (e.clientY - y0) + "px";
        if (w.pinned) { w.wx = (win.offsetLeft - T.x) / T.k; w.wy = (win.offsetTop - T.y) / T.k; }
      };
      const up = () => { window.removeEventListener("mousemove", move); window.removeEventListener("mouseup", up); };
      window.addEventListener("mousemove", move); window.addEventListener("mouseup", up);
    });
    win.addEventListener("mousedown", ev => ev.stopPropagation());
    const w = { win, chart: c, pinned: false, wx: 0, wy: 0, k0: 1, height: null };
    win.querySelector(".bp-probe-close").onclick = () => { charts.delete(c); pinned.delete(w); win.remove(); };
    win.querySelector(".bp-probe-min").onclick = ev => {
      const min = !win.classList.contains("bp-min");
      if (min) w.height = win.style.height || win.offsetHeight + "px";
      win.classList.toggle("bp-min", min);
      win.style.height = min ? "" : w.height;
      ev.target.textContent = min ? "▢" : "–"; ev.target.title = min ? "restore" : "minimize: the title bar only";
      if (!min) c.draw();
    };
    win.querySelector(".bp-probe-pin").onclick = ev => {
      w.pinned = !w.pinned;
      if (w.pinned) { w.wx = (win.offsetLeft - T.x) / T.k; w.wy = (win.offsetTop - T.y) / T.k; w.k0 = T.k; pinned.add(w); placePinned(w); }
      else { pinned.delete(w); win.style.transform = ""; c.scale = 1; c.draw(); }
      win.classList.toggle("bp-pinned", w.pinned);
      ev.target.title = w.pinned ? "unpin: it stays where it is on the screen" : "pin to the canvas: it moves with the drawing";
    };
    new ResizeObserver(() => c.draw()).observe(win);  // resized by its corner
  }

  // ---- painting the activity at the time chosen ----
  // an attribute set only when its value changes: most of the drawing keeps its look from one frame to the next
  const set = (e, k, v) => { const m = e.bpPainted || (e.bpPainted = {}); if (m[k] !== v) { m[k] = v; e.setAttribute(k, v); } };
  let ramp = [];  // the colours of a rate, from silent to 80 Hz and above (--ramp)
  function paint() {
    ramp = css("--ramp").split(/\s*,\s*(?=#)/);
    if (!view || !layers.nodes) return;
    root.classList.toggle("bp-stopped", stopped);
    if (!A || stopped) { for (const v of view.nodes.values()) if (v.far) set(v.far, "fill", ramp[0]); return; }
    for (const l of view.links) if (l.el && !l.gone) set(l.el, "stroke-opacity", (.12 + .83 * lit(maxRate(l.sources))).toFixed(3));
    if (!distant) for (const pl of view.partLinks) if (pl.el) set(pl.el, "stroke-opacity", (.3 + .7 * lit(maxRate(pl.srcs))).toFixed(3));
    for (const v of view.nodes.values()) {
      if (!v.band) continue;
      const own = v.item ? null : v.outputs.size ? [...v.outputs.values()].flat() : v.members.flatMap(m => m.pops);
      const glow = v.item ? level(v.item) : lit(maxRate(own));
      if (v.far) {
        set(v.far, "fill", ramp[Math.round(glow * (ramp.length - 1))]);
        const bright = !!v.item && glow - v.item.median >= UNUSUAL;
        if (v.far.bpBright !== bright) { v.far.bpBright = bright; v.far.classList.toggle("bp-bright", bright); }
        if (distant) continue;  // the card itself isn't shown: painted when the view comes nearer
      }
      set(v.band, "fill", `rgba(${v.color}, ${(.1 + .7 * glow).toFixed(3)})`);
      if (v.g && (v.g.bpLit || false) !== glow > .3) { v.g.bpLit = glow > .3; v.g.classList.toggle("bp-lit", v.g.bpLit); }
      for (const p of v.portEls || []) {
        const a = lit(maxRate(p.pops));
        set(p.dot, "fill", p.side === "in" ? `rgba(${v.color}, ${(.9 * a).toFixed(3)})` : `rgba(${v.color}, ${(.2 + .8 * a).toFixed(3)})`);
      }
      if (v.open && v.innerEls) for (const e of v.innerEls) {
        const a = lit(maxRate(e.src));
        set(e.el, "stroke-opacity", (.12 + .83 * a).toFixed(3));
        if (e.kind === "opens") {  // what releases a hold (it inhibits it): faint dots at rest, a solid stroke while it fires
          const on = a > .25;
          set(e.el, "stroke", on ? "var(--bad)" : "var(--muted)");
          set(e.el, "stroke-width", on ? (1.2 + 1.8 * a).toFixed(2) : "1.2");
          set(e.el, "stroke-dasharray", on ? "6 3" : "1 3");
        }
      }
      if (v.open && v.boxPaint) for (const [pop, b] of Object.entries(v.boxPaint)) {
        set(b.rect, "fill", `rgba(${b.color}, ${(.04 + .7 * lit(rateAt(pop))).toFixed(3)})`);
        // what releases the hold firing: the gate is opened (its hold is weakened, not silenced: the lock shows the opening)
        if (b.lock) { const icon = maxRate(b.openers) > 20 ? "🔓" : "🔒"; if (b.lock.firstChild.nodeValue !== icon) b.lock.firstChild.nodeValue = icon; }
      }
    }
    for (const c of charts) c.draw();
    if (distant) placeNames();
  }
  const setNow = t => { t = Math.max(0, Math.min(end - 1, t)); if (options.onTime) options.onTime(t); else { now = t; paint(); } };
  if (A) $(".bp-active").addEventListener("change", ev => { stopped = !ev.target.checked; render(); });

  // ---- controls ----
  lesionMenu.innerHTML = `<option value="">none</option>` + Object.entries(G.lesions)
    .map(([c, xs]) => `<option value="${esc(c)}">${esc(c)} (${xs.length} cut)</option>`).join("");
  lesionMenu.value = lesion;
  lesionMenu.addEventListener("change", () => {
    lesion = lesionMenu.value; drawLinks(); drawNodes(); emphasize();
    if (selected && view.nodes.get(selected)) details(view.nodes.get(selected));
  });
  $(".bp-fold").onclick = () => { unfolded.clear(); selected = null; layout().then(() => fit()); };
  $(".bp-unfold").onclick = () => { G.nodes.forEach(n => { if (familyKey(n)) unfolded.add(familyKey(n)); }); selected = null; layout().then(() => fit()); };
  $(".bp-open").onclick = () => {
    for (const v of view.nodes.values()) if (v.openable) opened.add(v.id);
    selected = null; loading.textContent = "laying out every node opened…";
    layout().then(() => { loading.textContent = "laying out…"; fit(); });
  };
  $(".bp-close").onclick = () => { opened.clear(); selected = null; layout().then(() => fit()); };
  $(".bp-fit").onclick = () => fit();
  if (G.statements) {
    $(".bp-parts-close").onclick = () => { collapsing = true; expanded.clear(); selected = null; layout().then(() => fit()); };
    $(".bp-parts-open").onclick = () => {
      collapsing = true; G.nodes.forEach(n => expanded.add(partOf(n))); selected = null;
      loading.textContent = "laying out every part…";
      layout().then(() => { loading.textContent = "laying out…"; fit(); });
    };
  }
  $(".bp-holds").addEventListener("change", ev => { showHolds = ev.target.checked; if (opened.size) layout(); });
  find.addEventListener("input", emphasize);
  if (!elk) loading.textContent = "ELK could not be loaded (offline?): a plain layout instead, and nodes don't open";
  root.addEventListener("click", ev => {  // the menu closes on a click elsewhere, not on one inside it
    const more = $(".bp-more"); if (more && more.open && !more.contains(ev.target)) more.open = false; });
  layout().then(() => fit());
  return {
    fit: () => fit(),
    setTime(t) { now = Math.max(0, Math.min(end - 1, t)); paint(); },
    items, units, help, choose, level,
    chosen: () => chosen,
    redraw() { if (view) render(); },
    reveal(populations) {
      const want = new Set(populations), raws = new Set(G.nodes.filter(n => n.pops.some(p => want.has(p))));
      if (!raws.size) return false;
      let changed = false;
      if (collapsing) for (const n of raws) if (!expanded.has(partOf(n))) { expanded.add(partOf(n)); changed = true; }
      (changed ? layout() : Promise.resolve()).then(() => {
        if (destroyed) return;
        const shown = [...view.nodes.values()].filter(v => v.members.some(m => raws.has(m)));
        if (!shown.length) return;
        selected = shown[0].id; tell((itemOfRaw.get([...raws][0].id) || {}).key || null); details(shown[0]); drawFrames(); drawNodes(); emphasize();
        fitTo(shown.map(v => pos[v.id]), 1);
      });
      return true;
    },
    destroy() {
      destroyed = true; closeMenu(); resized.disconnect(); if (applying) cancelAnimationFrame(applying);
      if (emphasizing) cancelAnimationFrame(emphasizing); clearTimeout(leaving);
      window.removeEventListener("mousemove", onMove); window.removeEventListener("mouseup", onUp);
      root.innerHTML = ""; root.classList.remove("bp");
    },
  };
}
