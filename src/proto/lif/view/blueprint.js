// A circuit written with proto.lif.net, drawn as a blueprint: a node per motif, its inputs on the left, its outputs
// on the right, links between ports for the projections (Net.graph()). A node can be opened (⤢) to show its own
// populations and projections, its ports still on its border; the hold of a gate by disinhibition is drawn as a
// lock on its gate, unless "show holds" is ticked. Used by the standalone page (proto.lif.view.blueprint) and by the
// motif viewer's card. Needs elkjs (window.ELK) for the layout; without it, the parts are laid out in plain columns
// and nodes don't open.
//
// With a recording (options.activity: every population's rate, packed by the motif viewer, with options.phases and
// options.end), a time bar lights nodes, ports, populations and links by their rates at the time chosen; the time
// can be shared with a page (options.time, options.onTime, bp.setTime).
//
//   const bp = Blueprint(element, graph, { title, lesion, activity, phases, end, time, onTime });
//   bp.fit(), bp.setTime(t), bp.destroy()
function Blueprint(root, G, options = {}) {
  const NS = "http://www.w3.org/2000/svg", uid = "bp" + Math.random().toString(36).slice(2, 8);
  const css = name => getComputedStyle(root).getPropertyValue(name).trim();
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const MOTIF_COLOR = { "input": "--m-input", "population": "--m-population", "gate": "--m-gate", "latch": "--m-latch",
    "held register": "--m-register", "role register": "--m-register", "position register": "--m-register",
    "conjunction": "--m-binding", "association": "--m-binding", "phase ring": "--m-clock", "recruited pool": "--m-binding", "learning wave": "--m-binding", "recruited wave": "--m-binding", "pointers": "--m-latch", "written by hand": "--m-hand",
    // the kinds of statement of a circuit written as text (proto.lif.lang.graph)
    "state": "--m-latch", "register": "--m-register", "bus": "--m-population", "any": "--m-population",
    "not": "--m-population", "until": "--m-population", "drive": "--m-population", "write": "--m-gate",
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
    "line's copies are folded (×N): click the badge to unfold them; open a node (⤢) to see its populations. ";
  root.classList.add("bp");
  root.innerHTML = `
    <div class="bp-bar">
      ${options.title ? `<b class="bp-title">${esc(options.title)}</b>` : ""}
      <label class="bp-meta">lesion <select class="bp-lesion"></select></label>
      <button class="bp-fold">fold all</button><button class="bp-unfold">unfold all</button>
      <button class="bp-open" title="open every node shown that has more than one population (families folded stay folded: unfold them first to open their members); the layout can take a few seconds">open all</button>
      <button class="bp-close" title="close every node opened">close all</button><button class="bp-fit">fit</button>
      <label class="bp-meta" title="a gate by disinhibition is a gate and its hold: drawn as a lock on the gate, or as two populations">
        <input type="checkbox" class="bp-holds"> show holds</label>
      <input class="bp-find" placeholder="find a node" aria-label="find a node" size="14">
      <span class="bp-legend">
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="var(--accent)" stroke-width="2"/></svg>excites</span>
        <span><svg width="30" height="10"><path d="M2 5 H24" stroke="var(--bad)" stroke-width="2"/><path d="M26 1 V9" stroke="var(--bad)" stroke-width="2"/></svg>inhibits</span>
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="rgb(var(--learn))" stroke-width="2" stroke-dasharray="5 3"/></svg>learned</span>
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="var(--muted)" stroke-width="1.5" stroke-dasharray="1 3"/></svg>opens a gate (🔒)</span>
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="var(--muted)" stroke-width="2" stroke-dasharray="2 3" opacity=".5"/></svg>cut by the lesion</span>
      </span>
    </div>
    ${options.activity ? `<div class="bp-timebar">
      <button class="bp-play">play</button>
      <button class="bp-stop" title="stop: the drawing without its activity; moving the time or playing brings it back">stop</button>
      <select class="bp-speed" title="the speed of play, in the run's time per second" aria-label="speed of play">
        <option value="100">×0.1</option><option value="250">×0.25</option><option value="500" selected>×0.5</option>
        <option value="1000">×1</option><option value="2000">×2</option><option value="4000">×4</option></select>
      <button class="bp-step" data-dir="-1" title="the phase before">◀</button>
      <button class="bp-step" data-dir="1" title="the phase after">▶</button>
      <input type="range" class="bp-time" min="0" step="10" aria-label="time in the run">
      <span class="bp-at bp-meta"></span></div>` : ""}
    <div class="bp-main">
      <div class="bp-view">
        <svg class="bp-canvas" aria-label="the circuit as a blueprint"><g class="bp-world"></g></svg>
        <div class="bp-tip"></div><div class="bp-loading">laying out…</div><div class="bp-probes"></div>
      </div>
      <aside class="bp-side"><p class="bp-meta">${G.statements ? STATEMENTS + HELP.slice(HELP.indexOf("Drag the background")) : HELP}</p></aside>
    </div>`;
  const $ = sel => root.querySelector(sel);
  const svg = $(".bp-canvas"), world = $(".bp-world"), tip = $(".bp-tip"), side = $(".bp-side"), find = $(".bp-find");
  const loading = $(".bp-loading"), lesionMenu = $(".bp-lesion");

  // ---- activity: every population's rate (Hz, a byte per bin), decoded on demand ----
  const A = options.activity || null, phases = options.phases || [], end = options.end || (A ? A.n * A.bin : 0);
  let now = Math.max(0, Math.min(end - 1, options.time || 0)), playing = null;
  let stopped = false;  // stopped: the drawing as it is without a recording (the time bar or play bring it back)
  const decoded = {};
  function series(pop) {
    if (!(pop in decoded)) {
      const b64 = A && A.rates[pop];
      decoded[pop] = b64 ? Uint8Array.from(atob(b64), c => c.charCodeAt(0)) : null;
    }
    return decoded[pop];
  }
  function rateAt(pop, t = now) {  // the mean over three bins around t
    const s = series(pop);
    if (!s) return 0;
    const i = Math.floor(t / A.bin);
    let sum = 0, n = 0;
    for (let k = i - 1; k <= i + 1; k++) if (k >= 0 && k < s.length) { sum += s[k]; n++; }
    return n ? sum / n : 0;
  }
  const maxRate = (pops, t = now) => pops.reduce((m, p) => Math.max(m, rateAt(p, t)), 0);
  const lit = hz => Math.min(1, hz / 80);
  const elk = typeof ELK !== "undefined" ? new ELK() : null;

  // ---- the view: raw nodes, with folded families merged, and the nodes opened ----
  const unfolded = new Set(), opened = new Set();
  let lesion = options.lesion && G.lesions[options.lesion] ? options.lesion : "", showHolds = false;
  let view = null, pos = {}, portRel = {}, selected = null, hovered = null, hoveredBox = null, layers = {}, generation = 0, destroyed = false;
  // a module's block (statements: `in token ×8`) unfolds into one block per copy (`token[3]`)
  const unfoldedModules = new Set(), MODULES = G.modules || {};
  let copyOf = new Map();  // a copy's block -> { module (its module's block), k }
  const partOf = n => n.copy != null && unfoldedModules.has(n.part) ? `${MODULES[n.part].name}[${n.copy}]` : n.part;
  const familyKey = n => n.group ? `${partOf(n)}|${n.group}` : null;
  function buildView() {
    const nodes = new Map(), idOf = {};
    copyOf = new Map(G.nodes.filter(n => n.copy != null && unfoldedModules.has(n.part)).map(n => [partOf(n), { module: n.part, k: n.copy }]));
    for (const n of G.nodes) {
      const key = familyKey(n), folded = key && !unfolded.has(key);
      const id = folded ? "g:" + key : "n" + n.id;
      idOf[n.id] = id;
      if (!nodes.has(id)) nodes.set(id, { id, name: folded ? n.group : n.name, motif: n.motif, kind: n.kind, text: n.text, where: n.where, values: n.values, frame: n.frame, part: partOf(n), family: key,
        folded, members: [], inputs: new Map(), outputs: new Map(), internal: [] });
      const v = nodes.get(id);
      v.members.push(n);
      for (const [p, pops] of Object.entries(n.inputs)) v.inputs.set(p, [...new Set((v.inputs.get(p) || []).concat(pops))]);
      for (const [p, pops] of Object.entries(n.outputs)) v.outputs.set(p, (v.outputs.get(p) || []).concat(pops));
      v.internal.push(...n.internal);
    }
    const links = new Map();
    for (const l of G.links) {
      const s = idOf[l.source], t = idOf[l.target];
      if (s === t) { nodes.get(s).internal.push(...l.projections); continue; }  // within a folded family
      const key = [s, l.out, t, l.into, l.sign, l.plastic, l.kind || "", l.clears || ""].join("|");
      if (!links.has(key)) links.set(key, { key, source: s, out: l.out, target: t, into: l.into, sign: l.sign,
        plastic: l.plastic, kind: l.kind || null, clears: !!l.clears, projections: [], ends: [], w: [Infinity, -Infinity] });
      const v = links.get(key);
      v.projections.push(...l.projections); v.ends.push(...l.ends);
      v.w = [Math.min(v.w[0], l.w[0]), Math.max(v.w[1], l.w[1])];
    }
    const result = { nodes, links: [...links.values()] };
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
    const edges = next.links.filter(l => !l.clears).map((l, k) => ({ id: "e" + k, sources: [portId({ id: l.source }, "out", l.out)],
      targets: [portId({ id: l.target }, "in", l.into)] }));
    const graph = { id: "root", layoutOptions: { "elk.algorithm": "layered", "elk.direction": "RIGHT",
        "elk.hierarchyHandling": "INCLUDE_CHILDREN", "elk.layered.spacing.nodeNodeBetweenLayers": "70",
        "elk.spacing.nodeNode": "22", "elk.layered.nodePlacement.strategy": "BRANDES_KOEPF",
      },
      children: parts.map((part, k) => ({ id: "part" + k, layoutOptions: { "elk.padding": "[top=36,left=16,bottom=16,right=16]" },
        children: partChildren([...next.nodes.values()].filter(v => v.part === part), k, edges) })),
      edges };
    if (G.statements) {  // a few dozen nodes: each part laid out alone (its own links), the parts packed in rows
      const partOf = new Map([...next.nodes.values()].map(v => [v.id, "part" + parts.indexOf(v.part)]));
      const at = id => partOf.get(id.split("::")[0]);
      graph.layoutOptions = { "elk.algorithm": "rectpacking", "elk.hierarchyHandling": "SEPARATE_CHILDREN",
        "elk.aspectRatio": "1.6", "elk.spacing.nodeNode": "40", "elk.padding": "[top=50,left=20,bottom=20,right=20]" };
      graph.children.forEach((part, k) => {
        if (clearsOf(parts[k]).length) part.layoutOptions["elk.padding"] = "[top=58,left=16,bottom=16,right=16]";
      });
      for (const part of graph.children) {
        Object.assign(part.layoutOptions, { "elk.algorithm": "layered", "elk.direction": "RIGHT",
          "elk.hierarchyHandling": "INCLUDE_CHILDREN", "elk.layered.spacing.nodeNodeBetweenLayers": "60", "elk.spacing.nodeNode": "18" });
        part.edges = edges.filter(e => at(e.sources[0]) === part.id && at(e.targets[0]) === part.id);
        if (part.children.length && part.children.every(c => c.id.startsWith("mod:"))) {
          // a module's block: its frames (the parts of its lines) each laid out alone, packed like the parts
          const frameOf = new Map(part.children.flatMap(f => f.children.map(c => [c.id, f.id])));
          const inFrame = id => frameOf.get(id.split("::")[0]);
          Object.assign(part.layoutOptions, { "elk.algorithm": "rectpacking", "elk.hierarchyHandling": "SEPARATE_CHILDREN",
            "elk.aspectRatio": "1.4", "elk.spacing.nodeNode": "28" });
          for (const f of part.children) {
            Object.assign(f.layoutOptions, { "elk.algorithm": "layered", "elk.direction": "RIGHT",
              "elk.hierarchyHandling": "INCLUDE_CHILDREN", "elk.layered.spacing.nodeNodeBetweenLayers": "60", "elk.spacing.nodeNode": "18" });
            f.edges = part.edges.filter(e => inFrame(e.sources[0]) === f.id && inFrame(e.targets[0]) === f.id);
          }
          part.edges = [];
        }
      }
      graph.edges = [];
    }
    const placed = {}, rel = {};
    // a frame within a part (statements) holds nodes: its children, offset by its place in the part
    const flat = part => part.children.flatMap(c => c.id.startsWith("mod:")
      ? c.children.map(d => ({ ...d, x: (c.x || 0) + (d.x || 0), y: (c.y || 0) + (d.y || 0) })) : [c]);
    if (elk) {
      const out = await elk.layout(graph);
      for (const part of out.children) for (const c of flat(part)) {
        placed[c.id] = { x: part.x + c.x, y: part.y + c.y, w: c.width, h: c.height, boxes: {} };
        for (const p of c.ports || []) rel[p.id] = [p.x + p.width / 2, p.y + p.height / 2];
        if (c.children && c.children.length) inOrder(c);
        for (const b of c.children || []) placed[c.id].boxes[b.id] = { x: b.x, y: b.y, w: b.width, h: b.height };
      }
    } else {  // no ELK (offline): the parts in columns
      let x = 0;
      for (const part of graph.children) {
        let y = 40, w = 0;
        for (const c of flat(part)) {
          placed[c.id] = { x, y, w: c.width, h: c.height, boxes: {} };
          for (const p of c.ports) rel[p.id] = [p.x + 1, p.y + 1];
          y += c.height + 20; w = Math.max(w, c.width);
        }
        x += w + 120;
      }
    }
    if (mine !== generation || destroyed) return;  // a newer layout, or the blueprint is gone
    view = next; pos = placed; portRel = rel;
    loading.style.display = "none";
    render();
  }
  // a part's nodes for ELK; those with a frame (statements: in a module's block, the part of their line) framed
  function partChildren(nodes, k, edges) {
    const loose = nodes.filter(v => !v.frame).map(v => elkNode(v, edges)), modules = new Map();
    for (const v of nodes.filter(v => v.frame)) {
      if (!modules.has(v.frame)) modules.set(v.frame, []);
      modules.get(v.frame).push(elkNode(v, edges));
    }
    const written = name => (G.parts || []).indexOf(name) + 1 || 1e9;  // the frames in the order written
    return loose.concat([...modules].sort((a, b) => written(a[0]) - written(b[0])).map(([name, children], j) => ({ id: `mod:${k}:${j}`, children,
      layoutOptions: { "elk.padding": "[top=34,left=14,bottom=14,right=14]" } })));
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
  function frames() {  // each part's box, its modules' frames inside it
    const boxes = new Map(), modules = new Map();
    const grow = (map, key, x0, y0, x1, y1) => {
      const b = map.get(key) || [Infinity, Infinity, -Infinity, -Infinity];
      map.set(key, [Math.min(b[0], x0), Math.min(b[1], y0), Math.max(b[2], x1), Math.max(b[3], y1)]);
    };
    for (const v of view.nodes.values()) {
      const p = pos[v.id];
      if (v.frame) {
        grow(modules, `${v.part}\u0000${v.frame}`, p.x, p.y, p.x + p.w, p.y + p.h);
        grow(boxes, v.part, p.x - MOD[0], p.y - MOD[1], p.x + p.w + MOD[2], p.y + p.h + MOD[3]);
      } else grow(boxes, v.part, p.x, p.y, p.x + p.w, p.y + p.h);
    }
    boxes.modules = modules;
    return boxes;
  }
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
    layers = { frames: el("g", {}, world), links: el("g", {}, world), nodes: el("g", {}, world) };
    drawFrames(); drawLinks(); drawNodes(); emphasize(); paint();
  }
  function drawFrames() {
    layers.frames.innerHTML = "";
    for (const [part, b] of frames()) {
      if (MODULES[part] || copyOf.has(part)) { moduleFrame(part, b); continue; }
      el("rect", { x: b[0] - 16, y: b[1] - 36, width: b[2] - b[0] + 32, height: b[3] - b[1] + 52, rx: 10,
        fill: "var(--panel)", "fill-opacity": .55, stroke: "var(--line)" }, layers.frames);
      const t = el("text", { x: b[0] - 6, y: b[1] - 14, class: "bp-frame-label" }, layers.frames);
      const room = Math.max(8, Math.floor((b[2] - b[0] + 20) / 6.6));  // the label cut to the frame's width
      t.textContent = part.length > room ? part.slice(0, room - 1) + "…" : part;
      titled(t, part);
      frameGrip(part, b[0] - 16, b[1] - 36, b[2] - b[0] + 32);
    }
    for (const [key, b] of frames().modules) {  // a frame within a part (a part of a module's block)
      const name = key.split("\u0000")[1];
      el("rect", { x: b[0] - MOD[0], y: b[1] - MOD[1], width: b[2] - b[0] + MOD[0] + MOD[2], height: b[3] - b[1] + MOD[1] + MOD[3],
        rx: 8, fill: "var(--panel)", "fill-opacity": .5, stroke: "var(--line)", "stroke-dasharray": "5 3" }, layers.frames);
      el("text", { x: b[0] - MOD[0] + 8, y: b[1] - MOD[1] + 17, class: "bp-frame-label" }, layers.frames).textContent = name;
    }
  }
  // a module's block, or one of its copies: a solid frame with a header, and a button that unfolds it into its
  // copies (or folds the copies back into it)
  const framePorts = new Map();  // a module's block (or copy) -> where its clears come in
  const clearsOf = part => { const m = MODULES[part] || (copyOf.has(part) && MODULES[copyOf.get(part).module]); return (m && m.cleared_by) || []; };
  function moduleFrame(part, b) {
    const extra = clearsOf(part).length ? 22 : 0;  // a row under the header for the clears' port
    const x = b[0] - 16, y = b[1] - 36 - extra, w = b[2] - b[0] + 32, h = b[3] - b[1] + 52 + extra, copy = copyOf.get(part);
    const module = copy ? copy.module : part, m = MODULES[module];
    el("rect", { x, y, width: w, height: h, rx: 10, fill: "var(--panel)", "fill-opacity": .7, stroke: "var(--accent)",
      "stroke-width": 1.6 }, layers.frames);
    el("path", { d: `M${x} ${y + 10} a10 10 0 0 1 10 -10 H${x + w - 10} a10 10 0 0 1 10 10 V${y + 26} H${x} z`,
      fill: "var(--accent)", "fill-opacity": .18 }, layers.frames);
    const label = copy ? `module ${m.name} · k=${copy.k}` : `module ${m.name} ×${m.count}`;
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
  function linkPath(l) {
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
    }
    paint();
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
  function hover(node, box) { clearTimeout(leaving); leaving = 0; hovered = node; hoveredBox = box; emphasizeSoon(); }
  function unhover() {
    clearTimeout(leaving);
    leaving = setTimeout(() => { leaving = 0; hovered = null; hoveredBox = null; emphasizeSoon(); }, 120);
  }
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
    for (const l of view.links) if (l.el) fade(l.el, box
      ? ((l.source === boxNode || l.target === boxNode) && l.ends.some(([s, t]) => theBox.has(s) || theBox.has(t)) ? "" : .1)
      : !focus || l.source === focus || l.target === focus ? "" : .12);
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
    }
  }
  function showTip(ev, html) {
    const r = $(".bp-view").getBoundingClientRect();
    tip.innerHTML = html; tip.style.display = "block";
    tip.style.left = Math.max(4, Math.min(ev.clientX - r.left + 14, r.width - 370)) + "px"; tip.style.top = (ev.clientY - r.top + 14) + "px";
  }

  // ---- the side panel: a node's ports, populations and links; or a population of a node opened ----
  const list = (arr, max = 14) => arr.slice(0, max).map(esc).join(", ") + (arr.length > max ? `, … (${arr.length})` : "");
  const none = "<li class='bp-tag'>none</li>";
  // what a node's activity is read from: its outputs (else all its populations), at most 12
  const watched = v => (v.outputs.size ? [...v.outputs.values()].flat() : v.members.flatMap(m => m.pops)).slice(0, 12);
  function details(v) {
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
      `<h3 class="bp-name">${esc(v.name)}${v.folded ? ` ×${v.members.length}` : ""}</h3><div class="bp-meta">${v.text ? `${esc(v.kind)} · ${esc(v.where)}` : esc(v.motif)} · ${esc(v.part)}</div>` +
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
      (A ? `<h4>activity (Hz)</h4><div class="bp-panel-chart"></div>` : "") +
      (hold ? `<h4>its hold</h4><div>${esc(hold)} keeps it shut; what inhibits ${esc(hold)} opens it:</div><ul>${
        raw.inner.filter(x => x.target === hold).map(x => `<li>${esc(x.source)} <span class="bp-tag">(${x.w} mV)</span></li>`).join("") +
        G.links.filter(l => l.target === raw.id).flatMap(l => l.ends.filter(([, t]) => t === hold).map(([s]) => `<li>${esc(s)} <span class="bp-tag">(from outside)</span></li>`)).join("") || none}</ul>` : "") +
      `<h4>from inside the node</h4><ul>${inner("in") || none}</ul><h4>to inside the node</h4><ul>${inner("out") || none}</ul>` +
      `<h4>from outside</h4><ul>${outer("in") || none}</ul><h4>to outside</h4><ul>${outer("out") || none}</ul>`;
    panelChart([pop]);
  }

  // ---- interaction: drag nodes, pan, zoom ----
  let T = { x: 40, y: 40, k: 1 }, drag = null;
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
    if (drag.pan) { T.x += dx; T.y += dy; apply(); return; }
    if (drag.box) return;
    if (drag.nodes) {  // a frame and its nodes
      const ids = new Set(drag.nodes.map(v => v.id));
      for (const v of drag.nodes) {
        const p = pos[v.id]; p.x += dx / T.k; p.y += dy / T.k;
        v.g.setAttribute("transform", `translate(${p.x},${p.y})`);
      }
      drawFrames();
      for (const l of view.links) if (ids.has(l.source) || ids.has(l.target)) {
        const d = linkPath(l); l.el.setAttribute("d", d); l.hit.setAttribute("d", d);
      }
      return;
    }
    const p = pos[drag.node.id]; p.x += dx / T.k; p.y += dy / T.k;
    drag.node.g.setAttribute("transform", `translate(${p.x},${p.y})`);
    for (const l of view.links) if (l.source === drag.node.id || l.target === drag.node.id) {
      const d = linkPath(l); l.el.setAttribute("d", d); l.hit.setAttribute("d", d);
    }
    drawFrames();
    for (const l of view.links) if (l.clears) { const d = linkPath(l); l.el.setAttribute("d", d); l.hit.setAttribute("d", d); }
  };
  const onUp = ev => {
    if (drag && drag.other && !drag.moved && ev && ev.button === 2) menu(drag.target, drag.x0, drag.y0);
    if (drag && drag.box && !drag.moved) { selected = boxId(drag.v, drag.pop); popDetails(drag.v, drag.pop); drawNodes(); emphasize(); }
    else if (drag && drag.node && !drag.moved) { selected = drag.node.id; details(drag.node); drawNodes(); emphasize(); }
    else if (drag && drag.pan && !drag.other && !drag.moved && selected) { selected = null; drawNodes(); emphasize(); }
    drag = null; svg.classList.remove("bp-panning");
  };
  window.addEventListener("mousemove", onMove);
  window.addEventListener("mouseup", onUp);
  svg.addEventListener("wheel", ev => {
    ev.preventDefault();
    const r = svg.getBoundingClientRect(), mx = ev.clientX - r.left, my = ev.clientY - r.top;
    const k = Math.min(3, Math.max(.05, T.k * Math.exp(-ev.deltaY * .0015)));
    T.x = mx - (mx - T.x) * k / T.k; T.y = my - (my - T.y) * k / T.k; T.k = k; apply();
  }, { passive: false });
  function fit(only) {  // the whole graph, or one node
    const xs = only ? [pos[only]] : Object.values(pos), r = svg.getBoundingClientRect();
    if (!xs.length || !xs[0] || !r.width) return;
    const x0 = Math.min(...xs.map(p => p.x)) - 40, y0 = Math.min(...xs.map(p => p.y)) - 60;
    const x1 = Math.max(...xs.map(p => p.x + p.w)) + 40, y1 = Math.max(...xs.map(p => p.y + p.h)) + 40;
    T.k = Math.min(1.2, r.width / (x1 - x0), r.height / (y1 - y0));
    T.x = (r.width - (x1 - x0) * T.k) / 2 - x0 * T.k; T.y = (r.height - (y1 - y0) * T.k) / 2 - y0 * T.k; apply();
  }

  // ---- charts: a population's rate over the run, the phases behind, the time chosen as a line; a click sets it ----
  const PALETTE = ["#4e79a7", "#f28e2b", "#e15759", "#59a14f", "#b07aa1", "#76b7b2", "#edc948", "#ff9da7", "#9c755f", "#bab0ac", "#2f8fd0", "#d0602f"];
  const charts = new Set();
  function chart(host, pops) {
    const canvas = document.createElement("canvas"), legend = document.createElement("div");
    canvas.className = "bp-chart"; legend.className = "bp-chart-legend";
    host.appendChild(canvas); host.appendChild(legend);
    legend.innerHTML = pops.length > 1 ? pops.map((p, k) => `<span><i style="background:${PALETTE[k % PALETTE.length]}"></i>${esc(p)}</span>`).join("") : "";
    const c = { host, canvas, pops, draw() {
      if (!canvas.isConnected) { charts.delete(c); return; }
      const w = canvas.clientWidth, h = canvas.clientHeight, dpr = window.devicePixelRatio || 1;
      if (!w || !h) return;
      const sharp = dpr * Math.min(4, c.scale || 1);  // drawn at the scale it is shown at (a pinned probe zoomed)
      canvas.width = Math.round(w * sharp); canvas.height = Math.round(h * sharp);
      const ctx = canvas.getContext("2d"); ctx.setTransform(sharp, 0, 0, sharp, 0, 0); ctx.clearRect(0, 0, w, h);
      const left = 30, bottom = 14, pw = w - left - 4, ph = h - bottom - 4, x = tt => left + tt / end * pw;
      phases.forEach((p, k) => { if (k % 2) { ctx.fillStyle = css("--grid"); ctx.fillRect(x(p.start), 2, x(p.end) - x(p.start), ph); } });
      const data = pops.map(series);
      if (c.top === undefined) c.top = Math.max(20, ...data.map(s => s ? s.reduce((m, v) => Math.max(m, v), 0) : 0));
      const top = c.top;
      ctx.fillStyle = css("--muted"); ctx.font = "10px system-ui, sans-serif";
      ctx.fillText(`${Math.round(top)}`, 2, 10); ctx.fillText("0", 2, ph + 2); ctx.fillText(`${Math.round(end)} ms`, w - 52, h - 2);
      data.forEach((s, k) => {
        if (!s) return;
        ctx.strokeStyle = PALETTE[k % PALETTE.length]; ctx.lineWidth = 1.3; ctx.beginPath();
        for (let i = 0; i < s.length; i++) { const xx = x((i + .5) * A.bin), yy = 2 + ph - s[i] / top * ph; i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); }
        ctx.stroke();
      });
      ctx.strokeStyle = css("--bad"); ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x(now), 2); ctx.lineTo(x(now), ph + 2); ctx.stroke();
      ctx.fillStyle = css("--ink");
      const at = pops.map((p, k) => [k, rateAt(p)]).sort((a, b) => b[1] - a[1]).slice(0, 3);
      ctx.fillText(at.map(([k, r]) => `${pops.length > 1 ? pops[k] + " " : ""}${Math.round(r)} Hz`).join(" · "), left + 4, 11);
    } };
    canvas.addEventListener("click", ev => {
      const r = canvas.getBoundingClientRect(), left = 30, pw = r.width - left - 4;
      setNow((ev.clientX - r.left - left) / pw * end);
    });
    charts.add(c); c.draw();
    return c;
  }
  function panelChart(pops) {
    const host = side.querySelector(".bp-panel-chart");
    if (A && host) chart(host, pops);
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
  function paint() {
    if (!A || !view || !layers.nodes) return;
    root.classList.toggle("bp-stopped", stopped);
    if (stopped) { const at = $(".bp-at"); if (at) at.textContent = "stopped: no activity shown"; return; }
    for (const l of view.links) if (l.el && !l.gone) set(l.el, "stroke-opacity", (.12 + .83 * lit(maxRate(l.sources))).toFixed(3));
    for (const v of view.nodes.values()) {
      if (!v.band) continue;
      const own = v.outputs.size ? [...v.outputs.values()].flat() : v.members.flatMap(m => m.pops);
      set(v.band, "fill", `rgba(${v.color}, ${(.1 + .8 * lit(maxRate(own))).toFixed(3)})`);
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
    const bar = $(".bp-time"), at = $(".bp-at");
    if (bar) {
      bar.max = Math.max(0, end - 1); bar.value = now;
      const ph = phases.find(p => now >= p.start && now < p.end);
      at.textContent = `${Math.round(now)} ms${ph ? " · " + ph.label : ""}`;
    }
  }
  const resume = () => { if (stopped) { stopped = false; render(); } };  // the static drawing again, then painted
  const setNow = t => { t = Math.max(0, Math.min(end - 1, t)); resume(); if (options.onTime) options.onTime(t); else { now = t; paint(); } };
  function stopPlay() { if (playing) { clearInterval(playing); playing = null; } const b = $(".bp-play"); if (b) b.textContent = "play"; }
  if (A) {
    $(".bp-time").addEventListener("input", ev => setNow(+ev.target.value));
    $(".bp-play").onclick = () => {
      if (playing) { stopPlay(); return; }
      resume();
      $(".bp-play").textContent = "pause";
      let last = performance.now();
      playing = setInterval(() => {  // the run's time advances by the speed chosen (ms of the run per second)
        const tick = performance.now(), step = (+$(".bp-speed").value) * (tick - last) / 1000;
        last = tick;
        if (now + step >= end) { stopPlay(); return; }
        setNow(now + step);
      }, 40);
    };
    $(".bp-stop").onclick = () => { stopPlay(); if (!stopped) { stopped = true; render(); } };  // render draws it unmodulated
    root.querySelectorAll(".bp-step").forEach(b => b.onclick = () => {
      const k = phases.findIndex(p => now >= p.start && now < p.end), p = phases[Math.max(0, Math.min(phases.length - 1, k + (+b.dataset.dir)))];
      if (p) setNow(p.end - Math.min(60, (p.end - p.start) / 2));
    });
  }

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
  $(".bp-holds").addEventListener("change", ev => { showHolds = ev.target.checked; if (opened.size) layout(); });
  find.addEventListener("input", emphasize);
  if (!elk) loading.textContent = "ELK could not be loaded (offline?): a plain layout instead, and nodes don't open";
  layout().then(() => fit());
  return {
    fit: () => fit(),
    setTime(t) { now = Math.max(0, Math.min(end - 1, t)); if (stopped) { stopped = false; render(); } else paint(); },
    destroy() {
      destroyed = true; stopPlay(); closeMenu(); if (applying) cancelAnimationFrame(applying);
      if (emphasizing) cancelAnimationFrame(emphasizing); clearTimeout(leaving);
      window.removeEventListener("mousemove", onMove); window.removeEventListener("mouseup", onUp);
      root.innerHTML = ""; root.classList.remove("bp");
    },
  };
}
