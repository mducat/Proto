// The eight pages: which one is shown, and the figure of each. The runs replayed are in data.js (data.py), the motifs in lif.js.
{
const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const fr = (x, d = 2) => x.toFixed(d).replace(".", ",");
const pages = [["idee", "L'idée"], ["motifs", "Les briques"], ["jetons", "Les jetons"], ["questions", "Les questions"], ["regle", "La règle"], ["mots", "Les mots"], ["apprendre", "Apprendre"], ["suite", "La suite"]];
const enter = {}, leave = {};
const pick = (box, f) => box.addEventListener("click", e => { const b = e.target.closest("button"); if (!b || !box.contains(b)) return; all(`#${box.id} button`).forEach(x => x.classList.toggle("on", x === b)); f(b.dataset.v); });
const text = (x, y, s, more = "") => `<text x="${x}" y="${y}" text-anchor="middle" ${more}>${s}</text>`;
const heads = id => `<defs><marker id="${id}e" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="context-stroke"/></marker><marker id="${id}i" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M5 0V10" stroke="context-stroke" stroke-width="3"/></marker></defs>`;
// a line between two points, cut short of each end by ra and rb
const cut = (a, b, ra, rb) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d]; return [a[0] + u[0] * ra, a[1] + u[1] * ra, b[0] - u[0] * rb, b[1] - u[1] * rb]; };
const line = (p, more) => `<line x1="${p[0]}" y1="${p[1]}" x2="${p[2]}" y2="${p[3]}" ${more}/>`;
const bars = (el, list, max) => { el.className = "bars"; el.innerHTML = list.map(([name, v, note, hot]) => `<div class="bar${hot ? " hot" : ""}"><span>${name}</span><i style="width:${Math.max(.6, v / max * 100)}%"></i><b>${note}</b></div>`).join(""); };

// ---- 1. the idea: one question going round the loop
{
  // what can fill the workspace, one at a time, and the control, half of it inside: the goal and the doubt are contents, the choice of the step is not
  const boxes = { see: [80, 66, 75, 34, "Sens", "ce qui est vu"], mem: [565, 66, 73, 34, "Mémoire", "les faits, en liens"], act: [80, 272, 75, 34, "Action", "un plan, des pas"], ctl: [371, 272, 71, 34, "Étapes, portes", "que faire ensuite"],
    seen: [245, 142, 38, 21, "chose"], goal: [331, 142, 32, 21, "but"], doubt: [407, 142, 37, 21, "doute"] };
  const steps = [
    ["see", "seen", "La porte est vue."],
    ["seen", "goal", "Elle est fermée : l'ouvrir devient le but."],
    ["goal", "ctl", "Quelle relation suivre ?"],
    ["ctl", "mem", "« Ouverte par » ?"],
    ["mem", "seen", "La clé A."],
    ["seen", "act", "Y aller."],
    ["act", "see", "Noter ce qui arrive."],
  ];
  const lines = [[157, 74, 194, 86], null, [342, 165, 356, 236], [444, 262, 555, 102], [490, 74, 464, 86], [218, 182, 142, 236], [80, 236, 80, 102]];
  let k = -1, timer = 0;
  const draw = () => {
    const s = steps[k];
    $("#loop").innerHTML = `<svg viewBox="0 0 640 336" role="img" aria-label="Un espace de travail qui tient un contenu à la fois : une chose, un but ou un doute. Le contrôle est à cheval : le but et le doute sont dedans, le choix des étapes est dehors">${heads("l")}` +
      `<rect x="196" y="50" width="266" height="130" rx="24" fill="var(--panel)" stroke="var(--line)" stroke-width="2"/>` + text(329, 76, "Espace de travail", 'font-size="20" font-weight="600"') +
      `<rect x="291" y="110" width="160" height="214" rx="16" fill="none" stroke="var(--ex)" stroke-width="2.5" stroke-dasharray="7 6"/><text x="462" y="320" font-size="18" font-weight="600" style="fill:var(--ex)">Contrôle</text>` + text(329, 97, "un contenu à la fois", 'font-size="15" class="soft"') +
      lines.map((p, i) => p ? line(p, `stroke="${i === k ? "var(--now)" : "var(--line)"}" stroke-width="${i === k ? 5 : 2.5}" marker-end="url(#le)"`) : "").join("") +
      Object.entries(boxes).map(([n, [x, y, hw, hh, name, sub]]) => { const on = s && s[1] === n, was = s && s[0] === n, ink = on ? ' style="fill:var(--on-now)"' : "";
        return `<rect x="${x - hw}" y="${y - hh}" width="${2 * hw}" height="${2 * hh}" rx="${sub ? 8 : 22}" fill="var(--${on ? "now" : sub ? "panel" : "bg"})" stroke="var(--${on || was ? "now" : "line"})" stroke-width="2"/>` +
          text(x, sub ? y - 2 : y + 6, name, `font-size="${sub ? 19 : 17}" font-weight="600"${ink}`) + (sub ? text(x, y + 20, sub, `font-size="15"${ink || ' class="soft"'}`) : ""); }).join("") + "</svg>";
    $("#loopSay").textContent = s ? s[2] : "";
    $("#loopPlay").textContent = timer ? "Pause" : k >= 0 && k < steps.length - 1 ? "Reprendre" : "Suivre une question";
  };
  const stop = () => { clearInterval(timer); timer = 0; };
  const next = () => { k = (k + 1) % steps.length; if (timer && k === steps.length - 1) stop(); draw(); };
  const play = () => { if (k >= steps.length - 1) k = -1; timer = setInterval(next, 3600); next(); draw(); };
  $("#loopPlay").onclick = () => { if (timer) { stop(); draw(); } else play(); };
  $("#loopAgain").onclick = () => { stop(); k = -1; play(); };
  $("#loopNext").onclick = () => { stop(); next(); };
  leave.idee = () => { stop(); draw(); };
  draw();
}

// ---- 2. the motifs, simulated here
{
  const L = LIF.MOTIFS;
  const kit = {
    neuron: { tab: "Un neurone", name: "Le neurone : accumuler, tirer, recommencer", speed: 150, span: 600,
      say: "Sa tension monte avec ce qu'il reçoit, fuit en permanence et tremble un peu. Au seuil, il émet une impulsion et repart de plus bas. Montez l'entrée : en dessous d'une certaine force, presque rien ne sort.",
      inputs: [["Entrée faible", "x", 12], ["Entrée moyenne", "x", 18], ["Entrée forte", "x", 25]], one: true, start: ["Entrée moyenne"] },
    gate: { tab: "La porte", name: "La porte : laisser passer au bon moment", speed: 250, span: 1000,
      say: "Un gardien, toujours actif, fait taire la sortie. La commande fait taire le gardien : la source passe. La commande seule n'excite rien, donc ne peut rien déclencher.",
      inputs: [["Source", "a", 25], ["Commande", "g", 25]], cut: ["Retirer le gardien", "hold"], start: ["Source"],
      rows: [["a", "source", "ex"], ["g", "commande", "ex"], ["hold", "gardien", "inh"], ["y", "sortie", "now"]],
      at: { a: [70, 60], g: [70, 190], hold: [250, 190], y: [430, 60] },
      table: [["Sortie, en impulsions par seconde", "source seule", "source et commande"], ["complète", "0,0 ± 0,0", "40,6 ± 0,6"], ["sans le gardien", "58,3 ± 0,8", "58,3 ± 0,7"]] },
    latch: { tab: "Le verrou", name: "Le verrou : retenir sans entrée", speed: 400, span: 1600,
      say: "Une impulsion d'entrée suffit : les cellules s'excitent entre elles et continuent seules. Une petite population inhibitrice, le frein, modère leur rythme. « Effacer » les arrête.",
      inputs: [["Écrire", "s", 25, 200], ["Effacer", "r", 25, 200]], cut: ["Retirer la boucle", "loop"], start: [],
      rows: [["s", "écrire", "ex"], ["r", "effacer", "inh"], ["m", "mémoire", "now"], ["inh", "frein", "inh"]],
      at: { s: [70, 60], r: [70, 190], m: [270, 125], inh: [440, 125] },
      table: [["Mémoire, en impulsions par seconde", "pendant l'entrée", "dans la seconde qui suit"], ["complet", "86,2 ± 1,7", "80,1 ± 3,6"], ["sans la boucle", "32,8 ± 0,6", "0,0 ± 0,0"]] },
    choice: { tab: "Le choix", name: "Le choix : le plus fort fait taire les autres", speed: 250, span: 1000,
      say: "Trois candidats reçoivent des entrées presque égales. Tous excitent le même frein, une population inhibitrice qui les retient tous : seul le plus fort survit. Changez le favori.",
      inputs: [["Favori : 1", 0], ["Favori : 2", 1], ["Favori : 3", 2]], one: true, cut: ["Retirer la compétition", "against0", "against1", "against2"], start: ["Favori : 1"],
      rows: [["s0", "candidat 1", "now"], ["s1", "candidat 2", "ex"], ["s2", "candidat 3", "good"], ["inh", "frein", "inh"]],
      tall: 335, foot: [[60, "entrées"], [240, "candidats"]], at: { i0: [60, 62], i1: [60, 167], i2: [60, 272], s0: [240, 62], s1: [240, 167], s2: [240, 272], inh: [440, 167] },
      table: [["Entrées à 25, 22 et 20 mV", "le plus fort", "le deuxième", "le troisième"], ["complet", "32,5 ± 0,5", "1,4 ± 0,2", "0,3 ± 0,0"], ["sans compétition", "331,6 ± 1,0", "238,6 ± 30,8", "2,1 ± 0,2"]] },
  };
  const names = { a: "source", g: "commande", hold: "gardien", y: "sortie", s: "écrire", r: "effacer", m: "mémoire", inh: "frein", i0: "1", i1: "2", i2: "3", s0: "1", s1: "2", s2: "3" };
  let key = "gate", net, spikes, trace, rate, on, lesion, pulses, frame = 0, last = 0, paused = calm;
  const canvas = $("#raster"), g = canvas.getContext("2d");
  const colour = {}; const colours = () => { const probe = document.createElement("i"); document.body.append(probe); for (const c of ["ink", "muted", "line", "now", "ex", "inh", "good", "key"]) { probe.style.color = `var(--${c})`; colour[c] = getComputedStyle(probe).color; } probe.remove(); };
  const apply = () => {
    const m = kit[key];
    if (key === "neuron") net.set("x", (m.inputs.find(i => on.has(i[0])) || [0, 0, 0])[2]);
    else if (key === "choice") { const f = (m.inputs.find(i => on.has(i[0])) || [0, -1])[1]; [0, 1, 2].forEach(i => net.set("i" + i, f < 0 ? 0 : [25, 22, 20][(i - f + 3) % 3])); }
    else m.inputs.forEach(i => net.set(i[1], on.has(i[0]) ? i[2] : 0));
    if (m.cut) m.cut.slice(1).forEach(w => net.wire(w, !lesion));
    all("#motifInputs button").forEach(b => { const v = b.classList.contains("cut") ? lesion : on.has(b.textContent); b.classList.toggle("on", v); b.setAttribute("aria-pressed", v); });
  };
  const open = k => {
    key = k; const m = kit[k];
    net = LIF.network(L[k], 7); spikes = []; trace = []; rate = {}; on = new Set(m.start); lesion = false; pulses = [];
    for (const p in net.pops) rate[p] = 0;
    all("#motifTabs button").forEach(b => b.classList.toggle("on", b.dataset.v === k));
    $("#motifName").textContent = m.name; $("#motifSay").textContent = m.say;
    $("#motifInputs").innerHTML = m.inputs.map(i => `<button>${i[0]}</button>`).join("") + (m.cut ? `<button class="cut">${m.cut[0]}</button>` : "");
    $("#rasterSay").textContent = k === "neuron" ? `Ralenti ${fr(1000 / m.speed, 0)} fois.` : `Une ligne, un neurone. Ralenti ${fr(1000 / m.speed, 1).replace(",0", "")} fois.`;
    $("#motifTable").innerHTML = m.table ? `<div class="scroll"><table style="min-width:0"><tr>${m.table[0].map((c, i) => `<th${i ? ' class="num" style="white-space:normal"' : ""}>${c}</th>`).join("")}</tr>${m.table.slice(1).map(r => `<tr>${r.map((c, i) => `<td${i ? ' class="num"' : ""}>${c}</td>`).join("")}</tr>`).join("")}</table></div>` : "";
    apply(); circuit(); paint();
  };
  const circuit = () => {
    const m = kit[key], box = $("#motifCircuit");
    if (!m.at) { box.innerHTML = ""; return; }
    const R = 32, off = new Set(lesion ? m.cut.slice(1) : []);
    box.innerHTML = `<svg viewBox="0 0 510 ${m.tall || 250}" role="img" aria-label="Le circuit : flèches pour l'excitation, barres pour l'inhibition">${heads("m")}` + L[key].wires.map(w => {
      const a = m.at[w.from], b = m.at[w.to], inh = w.kind === "inh";
      const s = `stroke="var(--${inh ? "inh" : "ex"})" stroke-width="3" fill="none" marker-end="url(#m${inh ? "i" : "e"})"${off.has(w.name) ? ' opacity=".18" stroke-dasharray="4 6"' : ""}`;
      if (w.from === w.to) return `<path d="M${a[0] - 14} ${a[1] - R + 2} C${a[0] - 34} ${a[1] - R - 34} ${a[0] + 34} ${a[1] - R - 34} ${a[0] + 15} ${a[1] - R - 1}" ${s}/>`;
      const back = L[key].wires.some(x => x.from === w.to && x.to === w.from), p = cut(a, b, R + 3, R + 6);
      if (back) { const d = Math.hypot(p[2] - p[0], p[3] - p[1]), n = [-(p[3] - p[1]) / d * 8, (p[2] - p[0]) / d * 8]; p[0] += n[0]; p[2] += n[0]; p[1] += n[1]; p[3] += n[1]; }
      return line(p, s); }).join("") +
      Object.entries(m.at).map(([n, [x, y]]) => `<circle cx="${x}" cy="${y}" r="${R}" fill="var(--panel)" stroke="var(--line)" stroke-width="2"/><circle data-p="${n}" cx="${x}" cy="${y}" r="${R}" fill="var(--now)" opacity="0"/>` + text(x, m.foot && n !== "inh" ? y + 6 : y + R + 18, names[n], 'font-size="16"')).join("") + (m.foot || []).map(([x, s]) => text(x, 326, s, 'font-size="16"')).join("") + "</svg>";
  };
  const paint = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight, dpr = devicePixelRatio || 1;
    if (!w) return;
    if (canvas.width !== Math.round(w * dpr)) canvas.width = Math.round(w * dpr); if (canvas.height !== Math.round(h * dpr)) canvas.height = Math.round(h * dpr);
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h); g.font = '15px "IBM Plex Sans", system-ui, sans-serif'; g.textBaseline = "middle";
    const m = kit[key], left = m.rows ? 104 : 74, right = w - 12, x = t => right - (net.t - t) / m.span * (right - left);
    if (!m.rows) {
      const y = v => 60 + (LIF.THRESHOLD - v) / 30 * (h - 110);
      g.strokeStyle = colour.inh; g.setLineDash([5, 5]); g.beginPath(); g.moveTo(left, y(LIF.THRESHOLD)); g.lineTo(right, y(LIF.THRESHOLD)); g.stroke(); g.setLineDash([]);
      g.fillStyle = colour.inh; g.fillText("seuil", 12, y(LIF.THRESHOLD)); g.fillStyle = colour.muted; g.fillText("repos", 12, y(LIF.REST));
      g.strokeStyle = colour.now; g.lineWidth = 2; g.beginPath(); let pen = false;
      for (const [t, v] of trace) { const X = x(t); if (X < left) { pen = false; continue; } pen ? g.lineTo(X, y(v)) : g.moveTo(X, y(v)); pen = true; }
      g.stroke(); g.beginPath(); for (const [t] of spikes) { const X = x(t); if (X >= left) { g.moveTo(X, y(LIF.THRESHOLD)); g.lineTo(X, 16); } } g.stroke(); return;
    }
    const total = m.rows.reduce((s, r) => s + net.pops[r[0]].n, 0), gap = 12, unit = (h - 20 - gap * (m.rows.length - 1)) / total, top = {};
    let y = 10;
    for (const [p, label, c] of m.rows) { const n = net.pops[p].n; top[p] = [y, colour[c]]; g.fillStyle = colour.ink; g.fillText(label, 12, y + n * unit / 2); g.fillStyle = colour.line; g.fillRect(left, y + n * unit + gap / 2 - 1, right - left, 1); y += n * unit + gap; }
    for (const [p] of m.rows) { const P = net.pops[p]; g.fillStyle = top[p][1]; for (const [t, i] of spikes) if (i >= P.start && i < P.start + P.n) { const X = x(t); if (X >= left) g.fillRect(X, top[p][0] + (i - P.start) * unit, 1.8, Math.max(1.6, unit * .85)); } }
  };
  const tick = now => {
    frame = requestAnimationFrame(tick);
    const ms = Math.min(50, now - last) / 1000 * kit[key].speed; last = now;
    if (paused) return;
    const until = net.t + ms, count = {};
    while (net.t < until) {
      const fired = []; net.step(fired); for (const i of fired) spikes.push([net.t, i]);
      if (key === "neuron") trace.push([net.t, net.v[0]]);
      if (pulses.length && net.t >= pulses[0][0]) { on.delete(pulses.shift()[1]); apply(); }
    }
    const old = net.t - kit[key].span; while (spikes.length && spikes[0][0] < old) spikes.shift(); if (trace.length > 9000) trace.splice(0, trace.length - 7000);
    for (const p in net.pops) { const P = net.pops[p]; let c = 0; for (let k = spikes.length - 1; k >= 0 && spikes[k][0] > net.t - 60; k--) if (spikes[k][1] >= P.start && spikes[k][1] < P.start + P.n) c++; rate[p] = c / P.n / .06; }
    all("#motifCircuit [data-p]").forEach(c => c.setAttribute("opacity", Math.min(1, rate[c.dataset.p] / 45).toFixed(2)));
    paint();
  };
  $("#motifTabs").innerHTML = Object.entries(kit).map(([k, m]) => `<button data-v="${k}">${m.tab}</button>`).join("");
  $("#motifTabs").onclick = e => e.target.dataset.v && open(e.target.dataset.v);
  $("#motifInputs").onclick = e => {
    const b = e.target.closest("button"), m = kit[key]; if (!b) return;
    if (b.classList.contains("cut")) { lesion = !lesion; circuit(); }
    else { const i = m.inputs.find(x => x[0] === b.textContent), was = on.has(i[0]); if (m.one) on.clear();
      if (i[3]) { if (!was) { on.add(i[0]); pulses.push([net.t + i[3], i[0]]); } } else if (!was) on.add(i[0]); else if (!m.one) on.delete(i[0]); }
    apply();
  };
  $("#motifPause").onclick = () => { paused = !paused; $("#motifPause").textContent = paused ? "Reprendre" : "Pause"; };
  $("#motifPause").textContent = paused ? "Reprendre" : "Pause";
  enter.motifs = () => { colours(); last = performance.now(); if (!frame) frame = requestAnimationFrame(tick); paint(); };
  leave.motifs = () => { cancelAnimationFrame(frame); frame = 0; };
  new MutationObserver(colours).observe(document.documentElement, { attributes: true }); matchMedia("(prefers-color-scheme: dark)").addEventListener("change", colours);
  colours(); open("gate");
}

// ---- 3. the tokens: an example of the tour, drawn (not a recording)
{
  const names = ["puits", "banc", "arbre", "statue", "pont", "four", "roue", "arbre", "cloche", "tonneau", "lampe", "départ"];
  const spot = p => { const r = Math.floor(p / 4), c = r === 1 ? 3 - p % 4 : p % 4; return [80 + c * 160, 62 + r * 122]; };
  const goals = [9, 8, 6, 5]; let mode = "tokens", timer = 0, at = 11, path = [], end = "";
  $("#tokenGoal").innerHTML = goals.map(p => `<option value="${p}"${p === 5 ? " selected" : ""}>${names[p]}</option>`).join("");
  const draw = () => {
    const goal = +$("#tokenGoal").value, shared = mode === "types", dot = spot(at);
    $("#tour").innerHTML = `<svg viewBox="0 0 640 372" role="img" aria-label="Douze lieux visités en serpentin ; le troisième et le huitième montrent un arbre">${heads("t")}` +
      names.slice(1).map((_, p) => line(cut(spot(p), spot(p + 1), 50, 50), `stroke="var(--line)" stroke-width="3"`)).join("") +
      (shared ? line(cut(spot(2), spot(7), 44, 44), 'stroke="var(--inh)" stroke-width="3" stroke-dasharray="7 6"') : "") +
      path.map(([a, b, bad]) => line(cut(spot(a), spot(b), 50, 53), `stroke="var(--${bad ? "inh" : "now"})" stroke-width="5" marker-end="url(#te)"`)).join("") +
      names.map((n, p) => { const [x, y] = spot(p), tree = n === "arbre", g = p === goal;
        return `<rect x="${x - 48}" y="${y - 32}" width="96" height="64" rx="8" fill="${g ? "var(--key)" : "var(--panel)"}" stroke="var(--${tree ? (shared ? "inh" : "good") : "line"})" stroke-width="${tree ? 3 : 1.5}"/>` +
          text(x, y - 4, n, `font-size="18" font-weight="${g || tree ? 600 : 400}"${g ? ' style="fill:var(--on-key)"' : ""}`) + text(x, y + 18, tree && shared ? "case arbre" : `jeton ${p + 1 - (shared && p > 7 ? 1 : 0)}`, `font-size="14"${g ? ' style="fill:var(--on-key)"' : ' class="soft"'}`); }).join("") +
      `<circle cx="${dot[0] + 40}" cy="${dot[1] - 30}" r="12" fill="var(--now)" stroke="var(--bg)" stroke-width="3"/></svg>`;
    $("#tourSay").textContent = end || (shared ? "Une seule case pour les deux arbres." : "");
  };
  const reset = () => { clearInterval(timer); timer = 0; at = 11; path = []; end = ""; draw(); };
  const step = () => {
    const goal = +$("#tokenGoal").value;
    if (at === goal) { end = `Arrivé : ${names[goal]}.`; clearInterval(timer); timer = 0; }
    else if (at === 7 && mode === "types") { path.push([7, 6, 1], [2, 3, 1]); end = "Deux réponses mêlées : il se perd."; clearInterval(timer); timer = 0; }
    else { path.push([at, at - 1]); at--; end = ""; }
    draw();
  };
  $("#tokenGo").onclick = () => { reset(); timer = setInterval(step, 750); step(); };
  $("#tokenGoal").onchange = reset; pick($("#tokenMode"), v => { mode = v; reset(); }); leave.jetons = reset;
  bars($("#tokenBars"), [["avant l'arbre, jetons", .96, "0,96 ± 0,03", 1], ["avant l'arbre, sortes", .96, "0,96 ± 0,03"], ["au-delà, jetons", .92, "0,92 ± 0,04", 1], ["au-delà, sortes", .37, "0,37 ± 0,07"]], 1);
  draw();
}

// ---- 4. the questions of L75 on its facts
{
  const at = { keyA: [80, 205], door1: [80, 335], KEY: [270, 135], DOOR: [270, 270], THING: [430, 200], room: [560, 270], keeper: [560, 360], person: [80, 75], house: [270, 40] };
  const label = { keyA: "clé A", door1: "porte 1", KEY: "CLÉ", DOOR: "PORTE", THING: "CHOSE", room: "la pièce", keeper: "le gardien", person: "Paul", house: "la maison" };
  const links = [["keyA", "person", "est à", 10, 0, "start"], ["person", "house", "habite", -4, -20], ["door1", "keyA", "ouverte par", 10, 0, "start"], ["keyA", "KEY", "est une", -8, -18], ["door1", "DOOR", "est une", 6, 26], ["KEY", "THING", "est une", 18, -16], ["DOOR", "THING", "est une", 14, 20], ["KEY", "DOOR", "ouvre", 30, 0], ["THING", "room", "est dans", 40, -4], ["room", "keeper", "est au", 34, 0]];
  const asks = [
    ["one", "À qui est la clé A ?", [["keyA"], ["person"]], 900, .97, 900],
    ["two", "Où habite celui à qui est la clé A ?", [["keyA"], ["person"], ["house"]], 1660, .97, 1660],
    ["three", "Où habite celui à qui est la clé qui ouvre la porte 1 ?", [["door1"], ["keyA"], ["person"], ["house"]], 2451, .93, 2451],
    ["up", "Où se trouve la porte 1 ?", [["door1"], ["DOOR"], ["THING"], ["room"]], 3079, .95, 3079],
    ["first", "Qui est le « maître » de la porte 1 ?", [["door1"], ["keyA"], ["person"]], 2239, .95, 2239],
    ["again", "La même, une deuxième fois", [["door1"], ["person"]], 944, .97, 2245],
  ];
  const right = { "no rule": { first: 0, again: 0 }, "no store": { again: .95 } }, dead = { first: 504, again: 499 };
  const say = { one: "Une relation, un pas.", two: "Deux relations, suivies dans l'ordre de la question.", three: "Trois relations. Rien ne vient plus de l'extérieur une fois la question posée.",
    up: "La porte 1 n'a pas ce fait. Le réseau remonte de lui-même : porte 1 est une PORTE, une PORTE est une CHOSE, et les choses sont dans la pièce.",
    first: "« Maître » a été défini une seule fois, sans parler d'aucune porte : celui à qui est ce qui l'ouvre. Le réseau applique la définition, puis note la réponse.", again: "La réponse avait été notée : elle est lue directement, en une étape." };
  const notes = { whole: "« Maître » est un mot nouveau, défini une fois : celui à qui est ce qui l'ouvre.", "no rule": "La définition n'est pas retenue : le mot « maître » ne répond plus jamais, tout le reste est intact.", "no store": "La réponse n'est pas notée : la deuxième fois est aussi longue que la première." };
  let lesion = "whole", now = null, timer = 0;
  const time = a => lesion === "no rule" && dead[a[0]] ? dead[a[0]] : lesion === "no store" ? a[5] : a[3];
  const rate = a => right[lesion]?.[a[0]] ?? a[4];
  const draw = (seen = [], live) => {
    const direct = now === "again" && lesion === "whole";
    const lit = (a, b) => seen.some((x, i) => i && ((seen[i - 1] === a && x === b)));
    const box = n => [label[n].length * 5.6 + 18, 20];
    const link = ([a, b, t, dx, dy, anchor], extra) => { const [wa] = box(a), [wb] = box(b), A = at[a], B = at[b], steep = Math.abs(A[0] - B[0]) < 60, on = lit(a, b);
      return line(cut(A, B, steep ? 24 : wa + 4, steep ? 26 : wb + 7), `stroke="var(--${on ? "now" : "line"})" stroke-width="${on ? 5 : 2}" marker-end="url(#fe)"${extra || ""}`) + `<text x="${(A[0] + B[0]) / 2 + dx}" y="${(A[1] + B[1]) / 2 + dy + 5}" font-size="15" text-anchor="${anchor || "middle"}" class="soft">${t}</text>`; };
    $("#facts").innerHTML = `<svg viewBox="0 0 640 385" role="img" aria-label="Les faits montrés au réseau, en jetons et liens">${heads("f")}` + links.map(l => link(l)).join("") +
      (direct ? `<path d="M46 316C-8 250 -8 150 44 92" fill="none" stroke="var(--now)" stroke-width="5" marker-end="url(#fe)"/>` : "") +
      Object.entries(at).map(([n, [x, y]]) => { const [w, h] = box(n), on = seen.includes(n), head = live === n, kind = label[n] === label[n].toUpperCase();
        return `<rect x="${x - w}" y="${y - h}" width="${2 * w}" height="${2 * h}" rx="${kind ? 4 : 20}" fill="var(--${head ? "now" : "panel"})" stroke="var(--${on ? "now" : "line"})" stroke-width="2"/>` + text(x, y + 6, label[n], `font-size="18" font-weight="600"${head ? ' style="fill:var(--on-now)"' : ""}`); }).join("") + "</svg>";
  };
  const list = () => {
    $("#asks").innerHTML = asks.map(a => `<button data-k="${a[0]}" class="${now === a[0] ? "on " : ""}${rate(a) ? "" : "none"}"><span>${a[1]}</span><span>${rate(a) ? fr(time(a) / 1000) + " s" : "rien"}</span><span>${fr(rate(a))}</span><i style="width:${time(a) / 31}%"></i></button>`).join("");
    $("#lesionSay").innerHTML = `${notes[lesion]}`;
  };
  const play = k => {
    clearTimeout(timer); now = k; list();
    const a = asks.find(x => x[0] === k), T = time(a), off = !rate(a);
    let way = a[2].map(x => x[0]); if (k === "again" && lesion !== "whole") way = asks[4][2].map(x => x[0]);
    if (off) way = way.slice(0, 1);
    let i = 0; const go = () => {
      draw(way.slice(0, i + 1), way[i]); const done = i === way.length - 1;
      $("#factsSay").textContent = off ? (done && i === 0 ? "Pas de réponse." : "") : done ? `${label[way[i]][0].toUpperCase() + label[way[i]].slice(1)}, en ${fr(T / 1000)} s.` : "…";
      if (done) $("#factsMore").textContent = off ? "" : say[k];
      if (!done) { i++; timer = setTimeout(go, T / (way.length - 1)); } };
    go();
  };
  $("#asks").onclick = e => { const b = e.target.closest("button"); if (b) play(b.dataset.k); };
  pick($("#lesion"), v => { lesion = v; now = null; clearTimeout(timer); list(); draw(); $("#factsSay").textContent = ""; });
  leave.questions = () => clearTimeout(timer);
  list(); draw();
}

// ---- 5. the session of L84, replayed
{
  const S = DATA.session, start = { 1: 24000, 2: 88850, 3: 218600 };
  const kinds = { "the kind KEY": ["une CLÉ", "Voici une CLÉ."], "the kind DOOR": ["une PORTE", "Voici une PORTE."], "door 1": ["PORTE", "Porte 1 : une PORTE."], "door 2": ["PORTE", "Porte 2 : une PORTE."], "a key": ["CLÉ", "Une clé."], "the coin": ["", "Une pièce : sorte inconnue."], "door 3": ["PORTE", "Une porte jamais vue."], "a key (new)": ["CLÉ", "Une clé jamais vue."] };
  const known = { "door 1": "porte 1 est une PORTE", "door 2": "porte 2 est une PORTE", "door 3": "porte 3 est une PORTE", "a key (new)": "la nouvelle clé est une CLÉ" };
  const told = t => { let m;
    if (m = t.match(/^episode (\d)/)) return `But ${m[1]} : franchir la porte ${m[1]}.`;
    if (m = t.match(/way is shut by door (\d)/)) return `La porte ${m[1]} est fermée.`;
    if (/^not known/.test(t)) return "?";
    if (m = t.match(/^thing (\d) taken/)) return { 1: "Il prend une clé.", 2: "Il essaie la pièce : raté.", 3: "Il prend l'autre clé.", 4: "Il prend la nouvelle clé, directement." }[m[1]];
    if (m = t.match(/^door (\d) opened/)) return { 1: "La porte 1 s'ouvre.", 2: "La porte 2 s'ouvre : il écrit la règle.", 3: "La porte 3 s'ouvre, du premier coup." }[m[1]]; };
  // the moments: the world as it stands after each event worth a stop
  const places = {}, walls = [], things = {}, facts = [], moments = [];
  let agent = null, eye = null, tries = { 1: 0, 2: 0, 3: 0 }, episode = 0, say = "";
  const image = {}; const imageAt = t => S.images.find(i => i[0] === t)?.[1];
  const keep = (t, s) => { say = s || say; moments.push({ t, say, agent, eye, episode, tries: { ...tries }, things: JSON.parse(JSON.stringify(things)), facts: [...facts] }); };
  let keys = 0;
  for (const w of S.world) {
    if (w.kind === "place") places[w.id] = [w.fields.x, w.fields.y];
    else if (w.kind === "edge") walls.push(w.id);
    else if (w.kind === "thing") things[w.id] = { ...things[w.id], ...w.fields };
    else if (w.kind === "agent") { const moved = agent !== null && agent !== w.fields.at; agent = w.fields.at; if (moved) keep(w.t, "Il marche."); }
    else if (/^an image is shown: /.test(w.id)) {
      const n = w.id.slice(19), k = kinds[n], last = Object.keys(things).at(-1); eye = [imageAt(w.t), k[0]]; if (last && !/kind/.test(n)) image[last] = eye[0];
      if (n === "a key") facts.push(`clé ${++keys} est une CLÉ`); else if (known[n]) facts.push(known[n]);
      keep(w.t, k[1]);
    } else { const s = told(w.id); if (!s) continue;
      if (/^episode/.test(w.id)) { episode = +w.id[8]; tries[episode] = 1; eye = null; }
      if (/^not known/.test(w.id)) { tries[episode]++; keep(w.t, episode === 3 ? "La règle : il faut une CLÉ." : "Qu'est-ce qui l'ouvre ? Il essaie."); continue; }
      if (/taken$/.test(w.id)) tries[episode]++;
      if (/^door 2 opened/.test(w.id)) facts.push("!une PORTE s'ouvre avec une CLÉ");
      keep(w.t, s); }
  }
  let k = 0, timer = 0;
  const pixels = (bits, x, y, s, fill) => bits ? [...bits].map((b, i) => b === "1" ? `<rect x="${x + i % 16 * s}" y="${y + Math.floor(i / 16) * s}" width="${s + .2}" height="${s + .2}" fill="${fill}"/>` : "").join("") : "";
  const xy = p => [110 + places[p][0] * 200, 70 + places[p][1] * 128];
  const draw = () => {
    const m = moments[k], held = Object.entries(m.things).find(([, t]) => t.held);
    let out = `<svg viewBox="0 0 620 396" role="img" aria-label="Neuf lieux, des portes, des clés, une pièce de monnaie et l'agent">`;
    for (const [a, b] of walls) out += line([...xy(a), ...xy(b)], 'stroke="var(--line)" stroke-width="16"');
    for (const p in places) { const [x, y] = xy(p); out += `<rect x="${x - 72}" y="${y - 50}" width="144" height="100" rx="10" fill="var(--panel)"/>`; }
    for (const [id, t] of Object.entries(m.things)) { if (t.held) continue; const door = /^door/.test(id), open = /open/.test(t.label), lock = /lock/.test(t.label), [x, y] = xy(t.at); if (lock) continue;
      const name = door ? `porte ${id[5]}${open ? ", ouverte" : ""}` : id === "thing 2" ? "pièce" : id === "thing 4" ? "nouvelle clé" : "clé";
      out += pixels(image[id], x - 26, y - 42, 3.3, `var(--${door ? (open ? "good" : "inh") : "ex"})`) + text(x, y + 38, name, `font-size="17"${open ? ' style="fill:var(--good)"' : ""}`); }
    if (m.agent !== null) { const [x, y] = xy(m.agent); out += `<circle cx="${x + 52}" cy="${y - 30}" r="15" fill="var(--now)" stroke="var(--bg)" stroke-width="3"/>`; if (held) out += `<rect x="${x + 28}" y="${y - 12}" width="42" height="42" rx="5" fill="var(--bg)" stroke="var(--now)" stroke-width="2"/>` + pixels(image[held[0]], x + 33, y - 7, 2, "var(--ex)"); }
    $("#world").innerHTML = out + "</svg>";
    $("#worldSay").innerHTML = `${m.say} <span class="soft">${m.episode ? `Trajet ${m.tries[m.episode]}` : ""}</span>`;
    $("#eye").innerHTML = `<svg viewBox="0 0 16 16" role="img" aria-label="L'image montrée à l'œil">${m.eye ? pixels(m.eye[0], 0, 0, 1, "var(--ink)") : ""}</svg>`;
    $("#eyeSay").innerHTML = m.eye ? `<b>${m.eye[1] || "inconnu"}</b>` : "de mémoire";
    $("#written").innerHTML = m.facts.map(f => f[0] === "!" ? `<li class="rule">${f.slice(1)}</li>` : `<li>${f}</li>`).join("") || "<li>rien encore</li>";
    $("#ruleAt").value = k; $("#rulePlay").textContent = timer ? "Pause" : k > 0 && k < moments.length - 1 ? "Reprendre" : "Lancer"; $("#ruleBack").disabled = false;
    const ep = m.episode && m.t < 212000 || m.episode === 3 && m.t >= start[3] ? String(m.episode) : m.t < 24000 ? "0" : "n";
    all("#ruleJump button").forEach(b => b.classList.toggle("on", b.dataset.v === ep));
  };
  const stop = () => { clearTimeout(timer); timer = 0; };
  const run = () => { if (k >= moments.length - 1) { stop(); draw(); return; } k++; const walk = moments[k].say === "Il marche."; timer = setTimeout(run, walk ? 420 : 2100); draw(); };
  const go = i => { stop(); k = Math.max(0, Math.min(moments.length - 1, i)); draw(); };
  $("#ruleJump").innerHTML = [["0", "Découverte"], ["1", "Porte 1"], ["2", "Porte 2"], ["3", "Porte 3"]].map(([v, n]) => `<button data-v="${v}">${n}</button>`).join("");
  $("#ruleJump").onclick = e => { const v = e.target.dataset.v; if (v) go(v === "0" ? 0 : moments.findIndex(m => m.t >= start[v])); };
  $("#ruleAt").max = moments.length - 1; $("#ruleAt").oninput = e => go(+e.target.value);
  $("#ruleBack").onclick = () => go(k - 1); $("#ruleNext").onclick = () => go(k + 1);
  $("#rulePlay").onclick = () => { if (timer) { stop(); draw(); } else { if (k >= moments.length - 1) k = -1; run(); } };
  $("#ruleAgain").onclick = () => { stop(); k = -1; run(); };
  leave.regle = () => { stop(); draw(); };
  bars($("#ruleBars"), [["avec l'œil", 3.21, "3,21 ± 0,10", 1], ["œil coupé", 5, "5,00 ± 0,00"]], 5);
  k = moments.findIndex(m => m.t >= start[1]); draw();
}

// ---- charts: lines with their standard errors, drawn at the width they have
const chart = (el, o) => {
  const draw = () => {
    const w = el.clientWidth, h = el.clientHeight; if (!w) return;
    const L = 40, R = o.right || 12, T = 14, B = 44, x = v => L + (v - o.x[0]) / (o.x[1] - o.x[0]) * (w - L - R), y = v => T + (1 - v / o.max) * (h - T - B);
    el.innerHTML = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${o.label}">` +
      o.ticksY.map(v => line([L, y(v), w - R, y(v)], 'stroke="var(--line)" opacity=".5"') + `<text x="${L - 8}" y="${y(v) + 5}" text-anchor="end" font-size="14" class="soft">${String(v).replace(".", ",")}</text>`).join("") +
      o.ticksX.map(v => text(x(v), h - B + 20, v, 'font-size="14" class="soft"')).join("") + `<text x="${L}" y="${h - 5}" font-size="14" class="soft">${o.axis}</text>` +
      (o.ref ? line([L, y(o.ref[0]), w - R, y(o.ref[0])], 'stroke="var(--muted)" stroke-dasharray="3 5" stroke-width="2"') : "") +
      (o.mark ? o.mark(x, y, h - B, T) : "") + o.lines.map(l => `<path d="M${l.v.map(([m, e], i) => `${x(l.x[i])} ${y(Math.min(o.max, m + e))}`).join("L")}L${l.v.map(([m, e], i) => `${x(l.x[i])} ${y(Math.max(0, m - e))}`).reverse().join("L")}Z" fill="var(--${l.c})" opacity=".18"/><path d="M${l.v.map(([m], i) => `${x(l.x[i])} ${y(m)}`).join("L")}" fill="none" stroke="var(--${l.c})" stroke-width="3"${l.dash ? ' stroke-dasharray="7 5"' : ""}/>` +
        `<text x="${x(l.at[0])}" y="${y(l.at[1])}" font-size="15" font-weight="600" text-anchor="${l.anchor || "start"}" style="fill:var(--${l.c})">${l.name}</text>`).join("") + "</svg>";
    // a name that would leave a narrow chart is moved back in
    el.querySelectorAll("text[font-weight]").forEach(t => { const b = t.getBBox(), d = Math.max(2 - b.x, 0) || Math.min(w - 2 - b.x - b.width, 0); if (d) t.setAttribute("x", +t.getAttribute("x") + d); });
  };
  const ro = new ResizeObserver(draw); ro.observe(el); return draw;
};

// ---- 6. the signalling game of L104
{
  const G = DATA.game, tens = [5.5, 15.5, 25.5, 35.5, 45.5, 55.5, 65.5, 75.5, 85.5, 95.5];
  const things = [`<circle r="12"/>`, `<rect x="-11" y="-11" width="22" height="22"/>`, `<path d="M0-13 13 11H-13z"/>`, `<path d="M-4-13H4V-4H13V4H4V13H-4V4H-13V-4H-4z"/>`, `<path d="M0-14 14 0 0 14-14 0z"/>`];
  const signs = ["ba", "do", "ki", "lu", "me", "po", "su", "ti"];
  let seed = 103, n = 0, timer = 0;
  const thing = (o, x, y, s, fill) => `<g transform="translate(${x} ${y}) scale(${s})" fill="${fill}">${things[o]}</g>`;
  const draw = () => {
    const rounds = G.rounds[seed], now = n ? rounds[n - 1] : null, wrote = new Map();
    rounds.slice(0, n).forEach(([o, s, p], i) => { if (o === p && !wrote.has(o + " " + s)) wrote.set(o + " " + s, i + 1); });
    const good = now && now[0] === now[2], X = s => 128 + s * 60, Y = o => 214 + o * 40;
    $("#game").innerHTML = `<svg viewBox="0 0 600 412" role="img" aria-label="Le réseau qui parle, le réseau qui écoute, et les liens écrits entre objets et signes">${heads("g")}` +
      `<rect x="6" y="6" width="210" height="112" rx="12" fill="var(--panel)"/><rect x="384" y="6" width="210" height="112" rx="12" fill="var(--panel)"/>` + text(111, 32, "A voit et parle", 'font-size="17"') + text(489, 32, "B écoute et désigne", 'font-size="17"') +
      line([222, 74, 376, 74], `stroke="var(--${now ? "now" : "line"})" stroke-width="4" marker-end="url(#ge)"`) +
      (now ? thing(now[0], 111, 76, 1.9, "var(--ex)") + text(299, 62, `« ${signs[now[1]] ?? "…"} »`, 'font-size="26" font-weight="600"') + (now[2] === null ? text(489, 82, "rien", 'font-size="18"') : thing(now[2], 489, 76, 1.9, `var(--${good ? "good" : "inh"})`)) + text(299, 106, good ? "réussi" : "raté", `font-size="18" font-weight="600" style="fill:var(--${good ? "good" : "inh"})"`) : "") +
      text(299, 154, "Ce que les succès ont écrit", 'font-size="17" font-weight="600"') + signs.map((s, i) => text(X(i), 182, s, 'font-size="16"')).join("") +
      things.map((_, o) => thing(o, 72, Y(o), .95, "var(--ex)") + signs.map((_, s) => { const on = wrote.has(o + " " + s), cur = now && now[0] === o && now[1] === s;
        return `<rect x="${X(s) - 26}" y="${Y(o) - 16}" width="52" height="32" rx="4" fill="var(--${on ? "key" : "panel"})" stroke="${cur ? "var(--now)" : "none"}" stroke-width="4"/>`; }).join("")).join("") + "</svg>";
    const last = rounds.slice(Math.max(0, n - 10), n).filter(r => r[0] === r[2]).length;
    $("#gameSay").textContent = !n ? "" : `Manche ${n} sur 100.`;
    $("#gamePlay").textContent = timer ? "Pause" : n && n < 100 ? "Reprendre" : "Jouer";
  };
  const stop = () => { clearTimeout(timer); timer = 0; };
  const run = () => { if (n >= 100) { stop(); draw(); return; } n++; timer = setTimeout(run, n < 8 ? 1100 : n < 30 ? 420 : 170); draw(); };
  $("#gamePlay").onclick = () => { if (timer) { stop(); draw(); } else { if (n >= 100) n = 0; run(); } };
  $("#gameAgain").onclick = () => { stop(); n = 0; run(); };
  $("#gameEnd").onclick = () => { stop(); n = 100; draw(); };
  pick($("#gameSeed"), v => { stop(); seed = +v; draw(); });
  leave.mots = () => { stop(); draw(); };
  chart($("#gameChart"), { label: "Part de manches réussies par dizaine, douze paires", x: [1, 100], max: 1, ticksY: [0, .5, 1], ticksX: [10, 50, 100], axis: "manche (pointillés : le hasard)", ref: [.2], right: 18,
    lines: [{ v: G.tens.agreed, x: tens, c: "key", name: "les deux apprennent", at: [27, .8], anchor: "end" }, { v: G.tens["listener alone"], x: tens, c: "ex", name: "un seul apprend", at: [30, .31] }, { v: G.tens["not heard"], x: tens, c: "inh", dash: 1, name: "canal coupé", at: [66, .05] }] });
  draw();
}

// ---- 7. the errand of S08.3: the first need and the last of one recorded life, side by side at the same pace
{
  const E = DATA.errand, x = E.life.map((_, i) => i + 1), words = ["vers la clé", "prendre", "vers le coffre", "ouvrir"], spot = [90, 300, 500], BEAT = 750;
  const lanes = [["1re fois", E.life[0]], [`${E.life.length}e fois`, E.life.at(-1)]].map(([name, acts], i) => ({ name, acts, y: 18 + i * 184 }));
  const key = `<g fill="none" stroke="var(--key)" stroke-width="5" stroke-linecap="round"><circle cx="-11" r="8"/><path d="M-3 0H18M11 0V8M18 0V8"/></g>`;
  // what an act changed: the senses before the next one, or the chest open after the last
  const worked = (a, i) => i === a.length - 1 || a[i + 1][1] !== a[i][1];
  $("#errand").innerHTML = `<svg viewBox="0 0 640 358" role="img" aria-label="Deux essais du même agent, au même rythme : ${lanes[0].acts.length} actes la première fois, ${lanes[1].acts.length} la dernière">` + lanes.map((l, i) =>
    `<g transform="translate(0 ${l.y})"><rect x="1" y="-18" width="638" height="174" rx="14" fill="var(--panel)"/><text x="20" y="14" font-size="20" font-weight="600">${l.name}</text><text id="er${i}n" x="620" y="18" text-anchor="end" font-size="26" font-weight="600" style="fill:var(--key)"></text>` +
    line([30, 122, 610, 122], 'stroke="var(--line)" stroke-width="3"') + `<g id="er${i}k" class="glide">${key}</g>` +
    `<g transform="translate(566 122)"><rect x="-32" y="-34" width="64" height="34" rx="4" fill="var(--ex)"/><g id="er${i}l" class="lid"><path d="M-34-34V-42Q-34-58-18-58H18Q34-58 34-42V-34Z" fill="var(--ex)" stroke="var(--panel)" stroke-width="3"/></g><circle cy="-22" r="5" fill="var(--panel)"/></g>` +
    `<g id="er${i}r" class="glide"><g class="body"><rect x="-22" y="-46" width="44" height="38" rx="10" fill="var(--ink)"/><circle cx="-8" cy="-29" r="5" fill="var(--panel)"/><circle cx="8" cy="-29" r="5" fill="var(--panel)"/><circle cx="-12" cy="-5" r="6" fill="var(--muted)"/><circle cx="12" cy="-5" r="6" fill="var(--muted)"/></g><text id="er${i}w" y="-80" text-anchor="middle" font-size="19" font-weight="600"></text></g>` +
    `<g id="er${i}b"></g></g>`).join("") + "</svg>";
  let n = 0, timer = 0;
  const draw = () => {
    lanes.forEach(({ acts }, i) => {
      const el = s => $(`#er${i}${s}`), done = Math.min(n, acts.length), open = done === acts.length, sense = open ? 5 : acts[done][1], last = done ? acts[done - 1] : null, ok = done && worked(acts, done - 1);
      const X = spot[sense % 3], holds = sense >= 3;
      el("r").style.transform = `translate(${X}px, 122px)`; el("k").style.transform = holds ? `translate(${X}px, 62px)` : "translate(346px, 108px)";
      el("l").style.transform = open ? "translate(0, -14px) rotate(24deg)" : "";
      el("w").textContent = last && !(open && n > acts.length) ? words[last[0]] : ""; el("w").style.fill = ok ? "var(--good)" : "var(--inh)";
      el("n").textContent = done ? `${done} acte${done > 1 ? "s" : ""}` : "";
      if (last && !ok && n <= acts.length && !calm) el("r").firstChild.animate([0, -7, 7, -5, 0].map(d => ({ transform: `translateX(${d}px)` })), 320);
      el("b").innerHTML = acts.slice(0, done).map((_, j) => `<circle cx="${30 + j * 32}" cy="143" r="7" fill="${worked(acts, j) ? "var(--good)" : "none"}" stroke="var(--${worked(acts, j) ? "good" : "inh"})" stroke-width="2.5"/>`).join("");
    });
    const end = n >= lanes[0].acts.length;
    $("#errandSay").textContent = end ? "Personne ne lui a dit l'ordre." : "";
    $("#errandPlay").textContent = timer ? "Pause" : n && !end ? "Reprendre" : "Lancer";
  };
  const stop = () => { clearInterval(timer); timer = 0; };
  const next = () => { if (++n >= lanes[0].acts.length) stop(); draw(); };
  const play = () => { if (n >= lanes[0].acts.length) n = 0; timer = setInterval(next, BEAT); draw(); };
  $("#errandPlay").onclick = () => { if (timer) { stop(); draw(); } else play(); };
  $("#errandAgain").onclick = () => { stop(); n = 0; play(); };
  leave.apprendre = () => { stop(); n = 0; draw(); };
  chart($("#errandChart"), { label: "Actes par besoin au fil de la vie, quatre conditions", x: [1, 24], max: 74, ticksY: [0, 20, 40, 60], ticksX: [1, 6, 12, 18, 24], axis: "besoin, dans l'ordre de la vie", ref: [4], right: 18,
    lines: [{ v: E.acts.drawn, x, c: "muted", dash: 1, name: "unités tirées au sort", at: [24, 69], anchor: "end" }, { v: E.acts.unpaid, x, c: "inh", dash: 1, name: "sans récompense", at: [13.2, 33] }, { v: E.acts.named, x, c: "ex", name: "situations écrites à la main", at: [13.6, 12.6] }, { v: E.acts.recruited, x, c: "key", name: "situations trouvées", at: [13.6, 7] }] });
  draw();
}

// ---- the pages themselves
{
  let now = null;
  $("#nav").innerHTML = pages.map(([id, n]) => `<a href="#${id}">${n}</a>`).join("");
  const show = () => {
    const id = pages.some(p => p[0] === location.hash.slice(1)) ? location.hash.slice(1) : "idee"; if (id === now) return;
    if (now) leave[now]?.(); now = id;
    all("main > section").forEach(s => { s.hidden = s.id !== "p-" + id; });
    all("#nav a").forEach(a => { if (a.hash === "#" + id) { a.setAttribute("aria-current", "page"); $("#nav").scrollLeft = a.offsetLeft - 60; } else a.removeAttribute("aria-current"); });
    const i = pages.findIndex(p => p[0] === id);
    for (const [b, j] of [["#prev", i - 1], ["#next", i + 1]]) { $(b).disabled = !pages[j]; $(b + " span").textContent = pages[j]?.[1] || ""; $(b).onclick = () => { location.hash = pages[j][0]; }; }
    scrollTo(0, 0); enter[id]?.();
  };
  addEventListener("hashchange", show);
  addEventListener("keydown", e => { if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) || e.ctrlKey || e.metaKey || e.altKey) return; if (e.key === "ArrowRight" || e.key === "PageDown") $("#next").disabled || $("#next").click(); else if (e.key === "ArrowLeft" || e.key === "PageUp") $("#prev").disabled || $("#prev").click(); else return; e.preventDefault(); });
  show();
}
}
