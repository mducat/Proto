// A circuit written with proto.lif.net, drawn as a blueprint: a node per motif, its inputs on the left, its outputs
// on the right, links between ports for the projections (Net.graph()). A node can be opened (⤢) to show its own
// populations and projections, its ports still on its border; the hold of a gate by disinhibition is drawn as a
// lock on its gate, unless "show holds" is ticked. Used by the standalone page (proto.lif.blueprint) and by the
// motif viewer's card. Needs elkjs (window.ELK) for the layout; without it, the parts are laid out in plain columns
// and nodes don't open.
//
//   const bp = Blueprint(element, graph, { title, lesion });  // bp.fit(), bp.destroy()
function Blueprint(root, G, options = {}) {
  const NS = "http://www.w3.org/2000/svg", uid = "bp" + Math.random().toString(36).slice(2, 8);
  const css = name => getComputedStyle(root).getPropertyValue(name).trim();
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const MOTIF_COLOR = { "input": "--m-input", "population": "--m-population", "gate": "--m-gate", "latch": "--m-latch",
    "held register": "--m-register", "role register": "--m-register", "position register": "--m-register",
    "conjunction": "--m-binding", "association": "--m-binding", "written by hand": "--m-hand" };
  const KIND_COLOR = kind => /input/.test(kind) ? "--m-input" : /gate/.test(kind) ? "--m-gate" : /latch/.test(kind) ? "--m-latch"
    : /competition|inhibition/.test(kind) ? "--m-population" : /conjunction|association/.test(kind) ? "--m-binding"
    : /register|position/.test(kind) ? "--m-register" : "--m-hand";
  const HELP = "A node per motif: its inputs on the left, its outputs on the right; links for the projections between " +
    "them (several projections of the same ports are one link). Click a node for its ports, its populations and its " +
    "links; drag it to move it; open it (⤢) to see its own populations and projections. Nodes made in a loop are " +
    "folded (×N): click the badge to unfold them. Drag the background to pan (or anywhere with the middle or right " +
    "button), scroll to zoom.";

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
    <div class="bp-main">
      <div class="bp-view">
        <svg class="bp-canvas" aria-label="the circuit as a blueprint"><g class="bp-world"></g></svg>
        <div class="bp-tip"></div><div class="bp-loading">laying out…</div>
      </div>
      <aside class="bp-side"><p class="bp-meta">${HELP}</p></aside>
    </div>`;
  const $ = sel => root.querySelector(sel);
  const svg = $(".bp-canvas"), world = $(".bp-world"), tip = $(".bp-tip"), side = $(".bp-side"), find = $(".bp-find");
  const loading = $(".bp-loading"), lesionMenu = $(".bp-lesion");
  const elk = typeof ELK !== "undefined" ? new ELK() : null;

  // ---- the view: raw nodes, with folded families merged, and the nodes opened ----
  const unfolded = new Set(), opened = new Set();
  let lesion = options.lesion && G.lesions[options.lesion] ? options.lesion : "", showHolds = false;
  let view = null, pos = {}, portRel = {}, selected = null, hovered = null, hoveredBox = null, layers = {}, generation = 0, destroyed = false;
  const familyKey = n => n.group ? `${n.part}|${n.group}` : null;
  function buildView() {
    const nodes = new Map(), idOf = {};
    for (const n of G.nodes) {
      const key = familyKey(n), folded = key && !unfolded.has(key);
      const id = folded ? "g:" + key : "n" + n.id;
      idOf[n.id] = id;
      if (!nodes.has(id)) nodes.set(id, { id, name: folded ? n.group : n.name, motif: n.motif, part: n.part, family: key,
        folded, members: [], inputs: new Map(), outputs: new Map(), internal: [] });
      const v = nodes.get(id);
      v.members.push(n);
      for (const [p, pops] of Object.entries(n.inputs)) v.inputs.set(p, (v.inputs.get(p) || []).concat(pops));
      for (const [p, pops] of Object.entries(n.outputs)) v.outputs.set(p, (v.outputs.get(p) || []).concat(pops));
      v.internal.push(...n.internal);
    }
    const links = new Map();
    for (const l of G.links) {
      const s = idOf[l.source], t = idOf[l.target];
      if (s === t) { nodes.get(s).internal.push(...l.projections); continue; }  // within a folded family
      const key = [s, l.out, t, l.into, l.sign, l.plastic].join("|");
      if (!links.has(key)) links.set(key, { key, source: s, out: l.out, target: t, into: l.into, sign: l.sign,
        plastic: l.plastic, projections: [], ends: [], w: [Infinity, -Infinity] });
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
  const HEAD = 32, ROW = 17, PAD = 8, PORT_R = 4, BOX_H = 30;
  function size(v) {
    const rows = Math.max(v.inputs.size, v.outputs.size, 1);
    const longest = Math.max(10, ...[...v.inputs.keys()].map(p => p.length)) + Math.max(6, ...[...v.outputs.keys()].map(p => p.length));
    const title = (v.folded ? v.name + " ×" + v.members.length : v.name).length * 7.2 + 60;
    return { w: Math.max(170, longest * 6.1 + 50, title), h: HEAD + rows * ROW + PAD };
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
    const edges = next.links.map((l, k) => ({ id: "e" + k, sources: [portId({ id: l.source }, "out", l.out)],
      targets: [portId({ id: l.target }, "in", l.into)] }));
    const graph = { id: "root", layoutOptions: { "elk.algorithm": "layered", "elk.direction": "RIGHT",
        "elk.hierarchyHandling": "INCLUDE_CHILDREN", "elk.layered.spacing.nodeNodeBetweenLayers": "70",
        "elk.spacing.nodeNode": "22", "elk.layered.nodePlacement.strategy": "BRANDES_KOEPF",
      },
      children: parts.map((part, k) => ({ id: "part" + k, layoutOptions: { "elk.padding": "[top=36,left=16,bottom=16,right=16]" },
        children: [...next.nodes.values()].filter(v => v.part === part).map(v => elkNode(v, edges)) })),
      edges };
    const placed = {}, rel = {};
    if (elk) {
      const out = await elk.layout(graph);
      for (const part of out.children) for (const c of part.children) {
        placed[c.id] = { x: part.x + c.x, y: part.y + c.y, w: c.width, h: c.height, boxes: {} };
        for (const p of c.ports || []) rel[p.id] = [p.x + p.width / 2, p.y + p.height / 2];
        if (c.children && c.children.length) inOrder(c);
        for (const b of c.children || []) placed[c.id].boxes[b.id] = { x: b.x, y: b.y, w: b.width, h: b.height };
      }
    } else {  // no ELK (offline): the parts in columns
      let x = 0;
      for (const part of graph.children) {
        let y = 40, w = 0;
        for (const c of part.children) {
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
  function frames() {
    const boxes = new Map();
    for (const v of view.nodes.values()) {
      const p = pos[v.id], b = boxes.get(v.part) || [Infinity, Infinity, -Infinity, -Infinity];
      boxes.set(v.part, [Math.min(b[0], p.x), Math.min(b[1], p.y), Math.max(b[2], p.x + p.w), Math.max(b[3], p.y + p.h)]);
    }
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
    drawFrames(); drawLinks(); drawNodes(); emphasize();
  }
  function drawFrames() {
    layers.frames.innerHTML = "";
    for (const [part, b] of frames()) {
      el("rect", { x: b[0] - 16, y: b[1] - 36, width: b[2] - b[0] + 32, height: b[3] - b[1] + 52, rx: 10,
        fill: "var(--panel)", "fill-opacity": .55, stroke: "var(--line)" }, layers.frames);
      const t = el("text", { x: b[0] - 6, y: b[1] - 14, class: "bp-frame-label" }, layers.frames);
      const room = Math.max(8, Math.floor((b[2] - b[0] + 20) / 6.6));  // the label cut to the frame's width
      t.textContent = part.length > room ? part.slice(0, room - 1) + "…" : part;
      titled(t, part);
    }
  }
  const curve = (x1, y1, x2, y2) => {
    const c = Math.max(30, Math.abs(x2 - x1) / 2);
    return `M${x1} ${y1} C${x1 + c} ${y1}, ${x2 - c - 6} ${y2}, ${x2 - 6} ${y2}`;
  };
  function linkPath(l) {
    const [x1, y1] = portAt(view.nodes.get(l.source), "out", l.out), [x2, y2] = portAt(view.nodes.get(l.target), "in", l.into);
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
      l.el = stroke(layers.links, linkPath(l), l.plastic ? "learned" : l.sign, n, gone);
      const hit = el("path", { d: linkPath(l), fill: "none", stroke: "transparent", "stroke-width": 10, style: "cursor:help" }, layers.links);
      hit.addEventListener("mousemove", ev => showTip(ev, linkTip(l, gone)));
      hit.addEventListener("mouseleave", () => { tip.style.display = "none"; });
      l.hit = hit;
    }
  }
  const kindWord = l => l.plastic || l.kind === "learned" ? "learned excitation" : (l.sign || l.kind) === "-" ? "inhibition"
    : l.kind === "opens" ? "opens a gate (inhibits its hold)" : "excitation";
  const weights = (w, plastic) => plastic ? "learned (from 0)" : w[0] === w[1] ? `${w[0]} mV` : `${w[0]} to ${w[1]} mV`;
  function linkTip(l, gone) {
    const s = view.nodes.get(l.source), t = view.nodes.get(l.target), n = l.projections.length;
    return `<b>${esc(s.name)}</b>.${esc(l.out)} → <b>${esc(t.name)}</b>.${esc(l.into)}<br>` +
      `${kindWord(l)} · ${n} projection${n > 1 ? "s" : ""} · ${weights(l.w, l.plastic)}` +
      (gone ? `<br><span style="color:var(--bad)">${gone} cut by the lesion “${esc(lesion)}”</span>` : "") +
      `<br><span class="bp-tag">${l.projections.slice(0, 5).map(esc).join(", ")}${n > 5 ? ", …" : ""}</span>`;
  }
  function header(g, v, w, color) {
    el("path", { d: `M0 7 a7 7 0 0 1 7 -7 H${w - 7} a7 7 0 0 1 7 7 V${HEAD} H0 z`, fill: `rgba(${color}, .2)` }, g);
    el("text", { x: 9, y: 14, class: "bp-node-title" }, g).textContent = v.name;
    const motif = el("text", { x: 9, y: 25, class: "bp-node-motif" }, g);
    const cutInside = v.internal.filter(x => cutSet().has(x)).length;
    motif.textContent = v.motif + (cutInside ? `  ·  ✂ ${cutInside} inside` : "");
    if (cutInside) motif.setAttribute("style", "fill:var(--bad)");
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
      const p = pos[v.id], color = css(MOTIF_COLOR[v.motif] || "--m-hand");
      const g = el("g", { transform: `translate(${p.x},${p.y})`, style: "cursor:pointer" }, layers.nodes);
      v.g = g;
      el("rect", { width: p.w, height: p.h, rx: 7, fill: v.open ? `rgba(${color}, .05)` : "var(--panel)", stroke: `rgb(${color})`,
        "stroke-width": selected === v.id ? 2.5 : 1.2 }, g);
      header(g, v, p.w, color);
      for (const [sideName, ports] of [["in", v.inputs], ["out", v.outputs]]) for (const port of ports.keys()) {
        const r = portRel[portId(v, sideName, port)];
        if (!r) continue;
        el("circle", { cx: r[0], cy: r[1], r: PORT_R, fill: sideName === "in" ? "var(--panel)" : `rgb(${color})`, stroke: `rgb(${color})`, "stroke-width": 1.5 }, g);
        const t = el("text", { x: r[0] + (sideName === "in" ? 9 : -9), y: r[1] + 3.5, "text-anchor": sideName === "in" ? "start" : "end", class: "bp-port" }, g);
        titled(t, ports.get(port).join(", ")).insertBefore(document.createTextNode(port), t.firstChild);
      }
      if (v.open) drawInside(g, v);
      g.addEventListener("mousedown", ev => startDrag(ev, v));
      g.addEventListener("mouseenter", () => { if (!v.open) { hovered = v.id; emphasize(); } });  // a node opened: on a click only
      g.addEventListener("mouseleave", () => { hovered = null; emphasize(); });
    }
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
      v.innerEls.push({ el: path, pops: [e.from, e.to] });
    }
    for (const c of ins.cross) {
      const b = at(c.box), r = portRel[portId(v, c.side, c.port)];
      if (!b || !r) continue;
      const d = c.side === "in"
        ? curve(r[0], r[1], ...(c.kind === "opens" ? [lockAt(b)[0] + 6, lockAt(b)[1]] : [b.x, b.y + b.h / 2]))
        : curve(b.x + b.w, b.y + b.h / 2, r[0] + 6, r[1]);
      const path = stroke(edgesG, d, c.kind, c.projections.length, c.projections.filter(x => cut.has(x)).length, c.side === "out" ? { "marker-end": "" } : {});
      titled(path, `${c.side === "in" ? `${c.port} → ${c.box}` : `${c.box} → ${c.port}`}: ${kindWord(c)}, ${c.projections.length} projection${c.projections.length > 1 ? "s" : ""}`);
      v.innerEls.push({ el: path, pops: [c.box], far: c.far });
    }
    for (const x of ins.self) {  // self-excitation: a loop over the box
      const b = at(x.source);
      if (!b) continue;
      const path = el("path", { d: `M${b.x + b.w - 26} ${b.y} c0 -14, 18 -14, 18 0`, fill: "none", stroke: STROKE[x.sign], "stroke-width": 1.4,
        "marker-end": `url(#${uid}-${MARK[x.sign]})` }, edgesG);
      titled(path, `${x.source} onto itself: ${x.sign === "-" ? "inhibition" : "excitation"} (${x.w} mV)`);
      v.innerEls.push({ el: path, pops: [x.source] });
    }
    for (const pop of ins.boxes) {
      const b = at(pop);
      if (!b) continue;
      const kind = kinds[pop] || "?", color = css(KIND_COLOR(kind));
      const bg = el("g", { transform: `translate(${b.x},${b.y})`, style: "cursor:pointer" }, boxesG);
      el("rect", { width: b.w, height: b.h, rx: 5, fill: "var(--panel)", stroke: `rgb(${color})`,
        "stroke-width": selected === boxId(v, pop) ? 2.2 : 1 }, bg);
      el("text", { x: 7, y: 13, class: "bp-box-title" }, bg).textContent = pop;
      el("text", { x: 7, y: 24, class: "bp-node-motif" }, bg).textContent = kind;
      const lk = ins.locks.get(pop);
      if (lk) {
        const icon = el("text", { x: b.w - 15, y: 13, class: "bp-lock" }, bg);
        icon.textContent = "🔒";
        titled(icon, `a gate by disinhibition: ${lk.hold || "its hold"} keeps it shut` +
          (lk.held ? ` (${lk.held.w} mV)` : "") + `; opened by ${lk.releasers.map(r => r.port ? `${r.from} (port ${r.port})` : r.from).join(", ") || "nothing"}`);
      }
      v.boxEls[pop] = bg;
      bg.addEventListener("mousedown", ev => {
        ev.stopPropagation();
        drag = { box: true, x: ev.clientX, y: ev.clientY, moved: false, v, pop };
      });
      bg.addEventListener("mouseenter", () => { hoveredBox = boxId(v, pop); emphasize(); });
      bg.addEventListener("mouseleave", () => { hoveredBox = null; emphasize(); });
    }
  }
  // the links of the node hovered or chosen, and the nodes found; or, for a population of a node opened (hovered
  // or chosen), its links inside, across the border and outside, and the populations they join
  function emphasize() {
    if (!view || !layers.nodes) return;
    const box = hoveredBox || (selected && selected.includes("::pop::") ? selected : null);
    const [boxNode, boxPop] = box ? box.split("::pop::") : [null, null];
    const focus = hovered || (selected && selected.split("::pop::")[0]), q = find.value.trim().toLowerCase();
    for (const l of view.links) if (l.el) l.el.style.opacity = box
      ? ((l.source === boxNode || l.target === boxNode) && l.ends.some(([s, t]) => s === boxPop || t === boxPop) ? "" : .1)
      : !focus || l.source === focus || l.target === focus ? "" : .12;
    // inside the nodes opened: in the population's own node, what touches it; in the others, the links across their
    // border whose far end is the population, and the populations they reach. A node focused (hovered or chosen, not
    // a population of it) does the same with all its populations, in the nodes opened other than itself
    const node = !box && focus && view.nodes.get(focus);
    const from = box ? new Set([boxPop]) : node ? new Set(node.members.flatMap(m => m.pops)) : null;
    for (const v of view.nodes.values()) {
      if (!v.innerEls) continue;
      const mine = box ? v.id === boxNode : node && v.id === node.id, lit = from && !(node && mine);
      const near = new Set(box && mine ? [boxPop] : []);
      for (const e of v.innerEls) {
        const on = !lit || (box && mine ? e.pops.includes(boxPop) : !!(e.far && [...e.far].some(p => from.has(p))));
        e.el.style.opacity = on ? "" : .08;
        if (lit && on) e.pops.forEach(p => near.add(p));
      }
      for (const [pop, bg] of Object.entries(v.boxEls)) bg.style.opacity = !lit || near.has(pop) ? "" : .35;
    }
    for (const v of view.nodes.values()) {
      if (!v.g) continue;
      const match = !q || v.name.toLowerCase().includes(q) || v.members.some(m => m.pops.some(p => p.toLowerCase().includes(q)));
      v.g.style.opacity = match ? "" : .25;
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
      `<h3 class="bp-name">${esc(v.name)}${v.folded ? ` ×${v.members.length}` : ""}</h3><div class="bp-meta">${esc(v.motif)} · ${esc(v.part)}</div>` +
      (v.folded ? `<h4>members</h4><div>${list(v.members.map(m => m.name), 30)}</div>` : "") +
      `<h4>inputs</h4><ul>${ports(v.inputs) || none}</ul><h4>outputs</h4><ul>${ports(v.outputs) || none}</ul>` +
      `<h4>populations (${pops.length})</h4><ul>${Object.entries(byKind).map(([k, xs]) => `<li><b>${esc(k)}</b> (${xs.length}): ${list(xs, 10)}</li>`).join("")}</ul>` +
      `<h4>inside</h4><div>${v.internal.length} projections between its own populations` +
      (cutInside.length ? `; <span style="color:var(--bad)">${cutInside.length} cut by “${esc(lesion)}”: ${list(cutInside, 6)}</span>` : "") +
      (v.openable && !v.open ? ` · open it (⤢) to see them` : "") + `</div>` +
      `<h4>links in</h4><ul>${links("in") || none}</ul><h4>links out</h4><ul>${links("out") || none}</ul>`;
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
      (hold ? `<h4>its hold</h4><div>${esc(hold)} keeps it shut; what inhibits ${esc(hold)} opens it:</div><ul>${
        raw.inner.filter(x => x.target === hold).map(x => `<li>${esc(x.source)} <span class="bp-tag">(${x.w} mV)</span></li>`).join("") +
        G.links.filter(l => l.target === raw.id).flatMap(l => l.ends.filter(([, t]) => t === hold).map(([s]) => `<li>${esc(s)} <span class="bp-tag">(from outside)</span></li>`)).join("") || none}</ul>` : "") +
      `<h4>from inside the node</h4><ul>${inner("in") || none}</ul><h4>to inside the node</h4><ul>${inner("out") || none}</ul>` +
      `<h4>from outside</h4><ul>${outer("in") || none}</ul><h4>to outside</h4><ul>${outer("out") || none}</ul>`;
  }

  // ---- interaction: drag nodes, pan, zoom ----
  let T = { x: 40, y: 40, k: 1 }, drag = null;
  const apply = () => world.setAttribute("transform", `translate(${T.x},${T.y}) scale(${T.k})`);
  function startDrag(ev, v) { ev.stopPropagation(); drag = { node: v, x: ev.clientX, y: ev.clientY, moved: false }; }
  // pan: the left button on the background, or the middle or right button anywhere (over a node too, without moving it)
  svg.addEventListener("mousedown", ev => {
    if (ev.button === 0) return;
    ev.preventDefault(); ev.stopPropagation();
    drag = { pan: true, other: true, x: ev.clientX, y: ev.clientY }; svg.classList.add("bp-panning");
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
    const p = pos[drag.node.id]; p.x += dx / T.k; p.y += dy / T.k;
    drag.node.g.setAttribute("transform", `translate(${p.x},${p.y})`);
    for (const l of view.links) if (l.source === drag.node.id || l.target === drag.node.id) {
      const d = linkPath(l); l.el.setAttribute("d", d); l.hit.setAttribute("d", d);
    }
    drawFrames();
  };
  const onUp = () => {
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
    destroy() {
      destroyed = true;
      window.removeEventListener("mousemove", onMove); window.removeEventListener("mouseup", onUp);
      root.innerHTML = ""; root.classList.remove("bp");
    },
  };
}
