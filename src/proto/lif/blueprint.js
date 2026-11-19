// A circuit written with proto.lif.net, drawn as a blueprint: a node per motif, its inputs on the left, its outputs
// on the right, links between ports for the projections (Net.graph()). Used by the standalone page
// (proto.lif.blueprint) and by the motif viewer's card. Needs elkjs (window.ELK) for the layout; without it, the
// parts are laid out in plain columns.
//
//   const bp = Blueprint(element, graph, { title, lesion });  // bp.fit(), bp.destroy()
function Blueprint(root, G, options = {}) {
  const NS = "http://www.w3.org/2000/svg", uid = "bp" + Math.random().toString(36).slice(2, 8);
  const css = name => getComputedStyle(root).getPropertyValue(name).trim();
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const MOTIF_COLOR = { "input": "--m-input", "population": "--m-population", "gate": "--m-gate", "latch": "--m-latch",
    "held register": "--m-register", "role register": "--m-register", "position register": "--m-register",
    "conjunction": "--m-binding", "association": "--m-binding", "written by hand": "--m-hand" };
  const HELP = "A node per motif: its inputs on the left, its outputs on the right; links for the projections between " +
    "them (several projections of the same ports are one link). Click a node for its ports, its populations and its " +
    "links; drag it to move it. Nodes made in a loop are folded (×N): click the badge to unfold them. Drag the " +
    "background to pan, scroll to zoom.";

  root.classList.add("bp");
  root.innerHTML = `
    <div class="bp-bar">
      ${options.title ? `<b class="bp-title">${esc(options.title)}</b>` : ""}
      <label class="bp-meta">lesion <select class="bp-lesion"></select></label>
      <button class="bp-fold">fold all</button><button class="bp-unfold">unfold all</button><button class="bp-fit">fit</button>
      <input class="bp-find" placeholder="find a node" aria-label="find a node" size="14">
      <span class="bp-legend">
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="var(--accent)" stroke-width="2"/></svg>excites</span>
        <span><svg width="30" height="10"><path d="M2 5 H24" stroke="var(--bad)" stroke-width="2"/><path d="M26 1 V9" stroke="var(--bad)" stroke-width="2"/></svg>inhibits</span>
        <span><svg width="30" height="10"><path d="M2 5 H26" stroke="rgb(var(--learn))" stroke-width="2" stroke-dasharray="5 3"/></svg>learned</span>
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

  // ---- the view: raw nodes, with folded families merged ----
  const unfolded = new Set();
  let lesion = options.lesion && G.lesions[options.lesion] ? options.lesion : "", view = null, pos = {};
  let selected = null, hovered = null, layers = {}, generation = 0;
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
        plastic: l.plastic, projections: [], w: [Infinity, -Infinity] });
      const v = links.get(key);
      v.projections.push(...l.projections);
      v.w = [Math.min(v.w[0], l.w[0]), Math.max(v.w[1], l.w[1])];
    }
    return { nodes, links: [...links.values()] };
  }

  // ---- geometry ----
  const HEAD = 30, ROW = 17, PAD = 8, PORT_R = 4;
  function size(v) {
    const rows = Math.max(v.inputs.size, v.outputs.size, 1);
    const longest = Math.max(10, ...[...v.inputs.keys()].map(p => p.length)) + Math.max(6, ...[...v.outputs.keys()].map(p => p.length));
    const title = (v.folded ? v.name + " ×" + v.members.length : v.name).length * 7.2 + 40;
    return { w: Math.max(170, longest * 6.1 + 50, title), h: HEAD + rows * ROW + PAD };
  }
  const portY = i => HEAD + i * ROW + ROW / 2;
  function portAt(v, sideName, port) {
    const p = pos[v.id], keys = [...(sideName === "in" ? v.inputs : v.outputs).keys()], i = keys.indexOf(port);
    return [p.x + (sideName === "in" ? 0 : p.w), p.y + portY(Math.max(0, i))];
  }

  // ---- layout (ELK, layered, left to right, the parts as frames) ----
  const elk = typeof ELK !== "undefined" ? new ELK() : null;
  async function layout() {
    const mine = ++generation;
    loading.style.display = "flex";
    view = buildView();
    const parts = [...new Set([...view.nodes.values()].map(v => v.part))];
    const graph = { id: "root", layoutOptions: { "elk.algorithm": "layered", "elk.direction": "RIGHT",
        "elk.hierarchyHandling": "INCLUDE_CHILDREN", "elk.layered.spacing.nodeNodeBetweenLayers": "70",
        "elk.spacing.nodeNode": "22", "elk.layered.nodePlacement.strategy": "BRANDES_KOEPF" },
      children: parts.map((part, k) => ({ id: "part" + k, layoutOptions: { "elk.padding": "[top=36,left=16,bottom=16,right=16]" },
        children: [...view.nodes.values()].filter(v => v.part === part).map(v => {
          const s = size(v);
          return { id: v.id, width: s.w, height: s.h, layoutOptions: { "elk.portConstraints": "FIXED_POS" },
            ports: [...[...v.inputs.keys()].map((p, i) => ({ id: `${v.id}::in::${p}`, x: -1, y: portY(i) - 1, width: 2, height: 2 })),
                    ...[...v.outputs.keys()].map((p, i) => ({ id: `${v.id}::out::${p}`, x: s.w - 1, y: portY(i) - 1, width: 2, height: 2 }))] };
        }) })),
      edges: view.links.map((l, k) => ({ id: "e" + k, sources: [`${l.source}::out::${l.out}`], targets: [`${l.target}::in::${l.into}`] })) };
    const placed = {};
    if (elk) {
      const out = await elk.layout(graph);
      for (const part of out.children) for (const c of part.children) placed[c.id] = { x: part.x + c.x, y: part.y + c.y, w: c.width, h: c.height };
    } else {  // no ELK (offline): the parts in columns
      let x = 0;
      for (const part of graph.children) {
        let y = 40, w = 0;
        for (const c of part.children) { placed[c.id] = { x, y, w: c.width, h: c.height }; y += c.height + 20; w = Math.max(w, c.width); }
        x += w + 120;
      }
    }
    if (mine !== generation || destroyed) return;  // a newer layout, or the blueprint is gone
    pos = placed;
    loading.style.display = "none";
    render();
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
    const marker = (id, d, color, w, h, refX, refY, extra = {}) => {
      const m = el("marker", { id: `${uid}-${id}`, viewBox: `0 0 ${w} ${h}`, refX, refY, markerWidth: w, markerHeight: h,
        orient: "auto", markerUnits: "userSpaceOnUse" }, defs);
      el("path", { d, ...extra, ...(extra.stroke ? {} : { fill: color }) }, m);
    };
    marker("arrow", "M0 0 L8 4 L0 8 z", "var(--accent)", 8, 8, 7, 4);
    marker("learned", "M0 0 L8 4 L0 8 z", "rgb(var(--learn))", 8, 8, 7, 4);
    marker("bar", "M1.5 0 V10", "", 3, 10, 2, 5, { stroke: "var(--bad)", "stroke-width": 2.5 });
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
  function linkPath(l) {
    const [x1, y1] = portAt(view.nodes.get(l.source), "out", l.out), [x2, y2] = portAt(view.nodes.get(l.target), "in", l.into);
    const c = Math.max(50, Math.abs(x2 - x1) / 2);
    return `M${x1} ${y1} C${x1 + c} ${y1}, ${x2 - c - 6} ${y2}, ${x2 - 6} ${y2}`;
  }
  function drawLinks() {
    layers.links.innerHTML = "";
    const cut = cutSet();
    for (const l of view.links) {
      const n = l.projections.length, gone = l.projections.filter(p => cut.has(p)).length;
      const color = l.plastic ? "rgb(var(--learn))" : l.sign === "-" ? "var(--bad)" : "var(--accent)";
      const path = el("path", { d: linkPath(l), fill: "none", stroke: gone === n ? "var(--muted)" : color,
        "stroke-width": Math.min(4.5, 1.2 + Math.log2(n) * .45), "stroke-opacity": gone === n ? .45 : .8,
        "stroke-dasharray": gone === n ? "2 4" : l.plastic ? "6 4" : "none",
        "marker-end": gone === n ? "" : `url(#${uid}-${l.plastic ? "learned" : l.sign === "-" ? "bar" : "arrow"})` }, layers.links);
      const hit = el("path", { d: linkPath(l), fill: "none", stroke: "transparent", "stroke-width": 10, style: "cursor:help" }, layers.links);
      hit.addEventListener("mousemove", ev => showTip(ev, linkTip(l, gone)));
      hit.addEventListener("mouseleave", () => { tip.style.display = "none"; });
      l.el = path; l.hit = hit;
    }
  }
  function linkTip(l, gone) {
    const s = view.nodes.get(l.source), t = view.nodes.get(l.target), n = l.projections.length;
    const w = l.plastic ? "learned (from 0)" : l.w[0] === l.w[1] ? `${l.w[0]} mV` : `${l.w[0]} to ${l.w[1]} mV`;
    return `<b>${esc(s.name)}</b>.${esc(l.out)} → <b>${esc(t.name)}</b>.${esc(l.into)}<br>` +
      `${l.plastic ? "learned excitation" : l.sign === "-" ? "inhibition" : "excitation"} · ${n} projection${n > 1 ? "s" : ""} · ${w}` +
      (gone ? `<br><span style="color:var(--bad)">${gone} cut by the lesion “${esc(lesion)}”</span>` : "") +
      `<br><span class="bp-tag">${l.projections.slice(0, 5).map(esc).join(", ")}${n > 5 ? ", …" : ""}</span>`;
  }
  function drawNodes() {
    layers.nodes.innerHTML = "";
    const cut = cutSet();
    for (const v of view.nodes.values()) {
      const p = pos[v.id], color = css(MOTIF_COLOR[v.motif] || "--m-hand");
      const g = el("g", { transform: `translate(${p.x},${p.y})`, style: "cursor:pointer" }, layers.nodes);
      v.g = g;
      el("rect", { width: p.w, height: p.h, rx: 7, fill: "var(--panel)", stroke: `rgb(${color})`, "stroke-width": selected === v.id ? 2.5 : 1.2 }, g);
      el("path", { d: `M0 7 a7 7 0 0 1 7 -7 H${p.w - 7} a7 7 0 0 1 7 7 V${HEAD - 6} H0 z`, fill: `rgba(${color}, .2)` }, g);
      el("text", { x: 9, y: 14, class: "bp-node-title" }, g).textContent = v.name;
      const motif = el("text", { x: 9, y: 25, class: "bp-node-motif" }, g);
      const cutInside = v.internal.filter(x => cut.has(x)).length;
      motif.textContent = v.motif + (cutInside ? `  ·  ✂ ${cutInside} inside` : "");
      if (cutInside) motif.setAttribute("style", "fill:var(--bad)");
      if (v.family) {  // the fold badge
        const label = v.folded ? `×${v.members.length} ▸` : "◂ fold", bw = label.length * 6.5 + 10;
        const badge = el("g", { class: "bp-badge", transform: `translate(${p.w - bw - 6},6)` }, g);
        el("rect", { width: bw, height: 16, rx: 8, fill: `rgba(${color}, .35)` }, badge);
        el("text", { x: bw / 2, y: 11.5, "text-anchor": "middle", class: "bp-node-motif", style: "fill:var(--ink)" }, badge).textContent = label;
        badge.addEventListener("mousedown", ev => ev.stopPropagation());
        badge.addEventListener("click", ev => {
          ev.stopPropagation();
          unfolded.has(v.family) ? unfolded.delete(v.family) : unfolded.add(v.family);
          selected = null; layout();
        });
      }
      [...v.inputs.keys()].forEach((port, i) => {
        el("circle", { cx: 0, cy: portY(i), r: PORT_R, fill: "var(--panel)", stroke: `rgb(${color})`, "stroke-width": 1.5 }, g);
        titled(el("text", { x: 9, y: portY(i) + 3.5, class: "bp-port" }, g), v.inputs.get(port).join(", ")).insertBefore(document.createTextNode(port), null);
      });
      [...v.outputs.keys()].forEach((port, i) => {
        el("circle", { cx: p.w, cy: portY(i), r: PORT_R, fill: `rgb(${color})` }, g);
        titled(el("text", { x: p.w - 9, y: portY(i) + 3.5, "text-anchor": "end", class: "bp-port" }, g), v.outputs.get(port).join(", ")).insertBefore(document.createTextNode(port), null);
      });
      g.addEventListener("mousedown", ev => startDrag(ev, v));
      g.addEventListener("mouseenter", () => { hovered = v.id; emphasize(); });
      g.addEventListener("mouseleave", () => { hovered = null; emphasize(); });
    }
  }
  function emphasize() {  // the links of the node hovered or chosen, and the nodes found
    if (!view || !layers.nodes) return;
    const focus = hovered || selected, q = find.value.trim().toLowerCase();
    for (const l of view.links) if (l.el) l.el.style.opacity = !focus || l.source === focus || l.target === focus ? "" : .12;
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

  // ---- the side panel: a node's ports, populations and links ----
  function details(v) {
    const kinds = G.kinds, cut = cutSet();
    const pops = v.members.flatMap(m => m.pops), byKind = {};
    pops.forEach(p => { (byKind[kinds[p] || "?"] ||= []).push(p); });
    const list = (arr, max = 14) => arr.slice(0, max).map(esc).join(", ") + (arr.length > max ? `, … (${arr.length})` : "");
    const ports = m => [...m.entries()].map(([p, xs]) => `<li><b>${esc(p)}</b>: ${list(xs, 8)}</li>`).join("");
    const links = dir => view.links.filter(l => (dir === "in" ? l.target : l.source) === v.id).map(l => {
      const other = view.nodes.get(dir === "in" ? l.source : l.target);
      return `<li>${dir === "in" ? `${esc(other.name)}.${esc(l.out)} → ${esc(l.into)}` : `${esc(l.out)} → ${esc(other.name)}.${esc(l.into)}`}` +
        ` <span class="bp-tag">(${l.plastic ? "learned" : l.sign === "-" ? "inhibits" : "excites"}, ${l.projections.length})</span></li>`;
    }).join("");
    const cutInside = v.internal.filter(x => cut.has(x)), none = "<li class='bp-tag'>none</li>";
    side.innerHTML =
      `<h3 class="bp-name">${esc(v.name)}${v.folded ? ` ×${v.members.length}` : ""}</h3><div class="bp-meta">${esc(v.motif)} · ${esc(v.part)}</div>` +
      (v.folded ? `<h4>members</h4><div>${list(v.members.map(m => m.name), 30)}</div>` : "") +
      `<h4>inputs</h4><ul>${ports(v.inputs) || none}</ul><h4>outputs</h4><ul>${ports(v.outputs) || none}</ul>` +
      `<h4>populations (${pops.length})</h4><ul>${Object.entries(byKind).map(([k, xs]) => `<li><b>${esc(k)}</b> (${xs.length}): ${list(xs, 10)}</li>`).join("")}</ul>` +
      `<h4>inside</h4><div>${v.internal.length} projections between its own populations` +
      (cutInside.length ? `; <span style="color:var(--bad)">${cutInside.length} cut by “${esc(lesion)}”: ${list(cutInside, 6)}</span>` : "") + `</div>` +
      `<h4>links in</h4><ul>${links("in") || none}</ul><h4>links out</h4><ul>${links("out") || none}</ul>`;
  }

  // ---- interaction: drag nodes, pan, zoom ----
  let T = { x: 40, y: 40, k: 1 }, drag = null, destroyed = false;
  const apply = () => world.setAttribute("transform", `translate(${T.x},${T.y}) scale(${T.k})`);
  function startDrag(ev, v) { ev.stopPropagation(); drag = { node: v, x: ev.clientX, y: ev.clientY, moved: false }; }
  svg.addEventListener("mousedown", ev => { drag = { pan: true, x: ev.clientX, y: ev.clientY }; svg.classList.add("bp-panning"); });
  const onMove = ev => {
    if (!drag) return;
    const dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
    if (Math.abs(dx) + Math.abs(dy) > 2) drag.moved = true;
    drag.x = ev.clientX; drag.y = ev.clientY;
    if (drag.pan) { T.x += dx; T.y += dy; apply(); return; }
    const p = pos[drag.node.id]; p.x += dx / T.k; p.y += dy / T.k;
    drag.node.g.setAttribute("transform", `translate(${p.x},${p.y})`);
    for (const l of view.links) if (l.source === drag.node.id || l.target === drag.node.id) {
      const d = linkPath(l); l.el.setAttribute("d", d); l.hit.setAttribute("d", d);
    }
    drawFrames();
  };
  const onUp = () => {
    if (drag && drag.node && !drag.moved) { selected = drag.node.id; details(drag.node); drawNodes(); emphasize(); }
    else if (drag && drag.pan && !drag.moved && selected) { selected = null; drawNodes(); emphasize(); }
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
  function fit() {
    const xs = Object.values(pos), r = svg.getBoundingClientRect();
    if (!xs.length || !r.width) return;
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
  $(".bp-fold").onclick = () => { unfolded.clear(); selected = null; layout().then(fit); };
  $(".bp-unfold").onclick = () => { G.nodes.forEach(n => { if (familyKey(n)) unfolded.add(familyKey(n)); }); selected = null; layout().then(fit); };
  $(".bp-fit").onclick = fit;
  find.addEventListener("input", emphasize);
  if (!elk) loading.textContent = "ELK could not be loaded (offline?): a plain layout instead";
  layout().then(fit);
  return {
    fit,
    destroy() {
      destroyed = true;
      window.removeEventListener("mousemove", onMove); window.removeEventListener("mouseup", onUp);
      root.innerHTML = ""; root.classList.remove("bp");
    },
  };
}
