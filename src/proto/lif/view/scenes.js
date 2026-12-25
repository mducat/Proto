// The cards of the motif viewer's scenes (`proto.lif.view.motifs`, L19 to L57), on the page's tab "Scene": the trace of
// every population of a run without a blueprint, the walk held against the walk expected, a link as it is learned, the
// map learned, the binding as a circuit, the facts as a graph. Part of the page's script (page.js): `D` its data,
// `current` the run shown, `now` the time shown, `setNow` to change it, `css` a colour of the page.
const isInput = name => /^(a|b|s|r|g|i\d|x\d|m\d|h\d|copy|clear|place|move|go|f\d)$/.test(name);
const canvas = document.getElementById("trace");
// The trace without its time line is drawn once per run, kind shown, size and theme, into a canvas of its own (a
// run of L45 is 195 rows of 8000 bins: over a million rectangles); moving the time only copies it and draws the line
let traceBase = null;
function drawBase(r, names, kinds, W, H, dpr, left, right, top, rowH) {
  const off = document.createElement("canvas");
  off.width = Math.round(W * dpr); off.height = Math.round(H * dpr);
  const ctx = off.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const plotW = W - left - right, x = t => left + t / r.end * plotW;
  ctx.font = `11px ${getComputedStyle(document.body).fontFamily}`;
  const grid = css("--grid"), bg = css("--bg"), ink = css("--ink"), muted = css("--muted"), input = css("--input"), heat = css("--heat");
  // phases
  r.phases.forEach((p, k) => {
    ctx.fillStyle = k % 2 ? grid : bg; ctx.fillRect(x(p.start), 0, Math.max(1, x(p.end) - x(p.start)), H - 20);
    ctx.fillStyle = ink; ctx.save(); ctx.beginPath(); ctx.rect(x(p.start), 0, x(p.end) - x(p.start), 18); ctx.clip();
    ctx.fillText(p.label, x(p.start) + 3, 13); ctx.restore();
  });
  const binW = Math.max(1, x(r.bin) - x(0));
  names.forEach((name, row) => {
    const y = top + row * rowH, rgb = (r.inputs ? r.inputs.includes(name) : isInput(name)) ? input : heat;
    ctx.fillStyle = ink; ctx.fillText(name, 4, y + rowH - 4);
    if (kinds[name]) { ctx.fillStyle = muted; ctx.fillText(kinds[name], 96, y + rowH - 4); }
    const vs = r.rates[name];
    let last = null;
    for (let i = 0; i < vs.length; i++) {
      const v = vs[i];
      if (v <= 0) continue;
      if (v !== last) { ctx.fillStyle = `rgba(${rgb}, ${Math.min(1, 0.08 + v / 100)})`; last = v; }
      ctx.fillRect(x(i * r.bin), y + 1, binW, rowH - 2);
    }
  });
  ctx.fillStyle = muted;
  const step = [200, 500, 1000, 2000, 5000].find(s => s / r.end * plotW >= 70) || 10000;
  for (let t = 0; t <= r.end; t += step) ctx.fillText(t === 0 ? "0 ms" : `${t}`, x(t) - 8, H - 4);
  return off;
}
function draw() {
  const r = D.runs[current], kinds = r.kinds || {};
  // a run with a blueprint shows its activity there: no trace of every population (it held the same, less readably)
  const traced = !r.blueprint;  // the whole card goes; its line of reads is shown above the blueprint instead
  document.getElementById("traceCard").style.display = traced ? "" : "none";
  if (!traced) { layout = null; return; }
  const names = Object.keys(r.rates).filter(n => !(r.hide || []).includes(n))
    .filter(n => !kindShown || kinds[n] === kindShown);
  const rowH = 16, top = 22, left = r.kinds ? 250 : 92, right = 8;
  const H = top + names.length * rowH + 22;
  if (canvas.style.height !== H + "px") canvas.style.height = H + "px";
  const rect = canvas.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
  const W = rect.width, plotW = W - left - right, x = t => left + t / r.end * plotW;
  const key = [current, kindShown, W, H, dpr, ...["--bg", "--grid", "--ink", "--muted", "--input", "--heat"].map(css)].join("|");
  if (!traceBase || traceBase.key !== key) traceBase = { key, canvas: drawBase(r, names, kinds, W, H, dpr, left, right, top, rowH) };
  const cw = Math.round(W * dpr), ch = Math.round(H * dpr);
  if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cw, ch); ctx.drawImage(traceBase.canvas, 0, 0);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  {  // the time shown
    ctx.strokeStyle = css("--bad"); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x(now), 0); ctx.lineTo(x(now), H - 20); ctx.stroke(); ctx.lineWidth = 1;
  }
  layout = { left, plotW, top, rowH, names, r };
}
canvas.addEventListener("click", ev => {  // a click on the trace sets the time
  const r = D.runs[current];
  if (!layout) return;
  const rect = canvas.getBoundingClientRect(), px = ev.clientX - rect.left;
  if (px < layout.left) return;
  setNow((px - layout.left) / layout.plotW * r.end);
});
canvas.addEventListener("mousemove", ev => {
  if (!layout) return;
  const rect = canvas.getBoundingClientRect(), px = ev.clientX - rect.left, py = ev.clientY - rect.top;
  if (px < layout.left) return;
  const t = (px - layout.left) / layout.plotW * layout.r.end, i = Math.floor(t / layout.r.bin);
  const phase = layout.r.phases.find(p => t >= p.start && t < p.end);
  const top = layout.names.map(n => [n, layout.r.rates[n][i] || 0]).filter(([, v]) => v >= 5).sort((a, b) => b[1] - a[1]);
  document.getElementById("readout").textContent = `${Math.round(t)} ms · phase: ${phase ? phase.label : ""} · firing: ` +
    (top.map(([n, v]) => `${n}${layout.r.kinds ? ` (${layout.r.kinds[n]})` : ""} ${Math.round(v)} Hz`).join(", ") || "nothing");
});
function walk(r) {
  const card = document.getElementById("walkCard");
  if (!r.walk) { card.style.display = "none"; return; }
  card.style.display = "";
  const w = r.walk;
  let h = `<table><tr><th>step</th><th>move</th><th>${w.expected_label || "on the path"}</th><th>from the place held</th><th>held</th><th title="held = the place on the path">path</th><th title="held = where the move leads from the place held before">step</th></tr><tr><td>start</td><td></td><td>${w.start}</td><td></td><td></td><td></td><td></td></tr>`;
  const mark = ok => `<td class="${ok ? "ok" : "ko"}">${ok ? "✓" : "✗"}</td>`;
  w.moves.forEach((m, k) => {
    const fh = w.from_held ? w.from_held[k] : null;
    h += `<tr><td>${k + 1}</td><td>${m}</td><td>${w.expected[k] === null ? "" : w.expected[k]}</td><td>${fh === null ? "" : fh}</td><td>${w.held[k] === null ? "nothing" : w.held[k]}</td>${mark(w.held[k] === w.expected[k])}${fh === null ? "<td></td>" : mark(w.held[k] === fh)}</tr>`;
  });
  document.getElementById("walkTable").innerHTML = h + "</table>";
  const cell = 52, pad = 10, Wd = w.cols * cell + 2 * pad, Hd = w.rows * cell + 2 * pad;
  const at = q => [pad + (q % w.cols) * cell + cell / 2, pad + Math.floor(q / w.cols) * cell + cell / 2];
  let s = `<svg width="${Wd}" height="${Hd}">`;
  for (let q = 0; q < w.rows * w.cols; q++) {
    const [cx, cy] = at(q);
    s += `<rect x="${cx - cell / 2 + 2}" y="${cy - cell / 2 + 2}" width="${cell - 4}" height="${cell - 4}" rx="6" fill="${css("--bg")}" stroke="${css("--line")}"/>`;
    if (q === w.goal) s += `<rect x="${cx - cell / 2 + 5}" y="${cy - cell / 2 + 5}" width="${cell - 10}" height="${cell - 10}" rx="4" fill="none" stroke="${css("--good")}" stroke-width="2"/>`;
    s += `<text x="${cx}" y="${cy + 4}" text-anchor="middle" font-size="12" fill="${css("--muted")}">${q === w.goal ? "goal " + q : q}</text>`;
  }
  const path = [w.start, ...w.expected], held = [w.start, ...w.held];
  const line = (pts, color, dash, off) => {
    const valid = pts.map(q => q === null ? null : at(q).map(v => v + off));
    let d = ""; valid.forEach((p, k) => { if (!p) return; d += (d && valid[k - 1] ? "L" : "M") + p[0] + "," + p[1]; });
    return `<path d="${d}" fill="none" stroke="${color}" stroke-width="2" stroke-dasharray="${dash}"/>`;
  };
  (w.walls || []).forEach(([a, b]) => {
    const [ax, ay] = at(a), [bx, by] = at(b), mx = (ax + bx) / 2, my = (ay + by) / 2;
    const [dx, dy] = ax === bx ? [cell / 2, 0] : [0, cell / 2];
    s += `<line x1="${mx - dx}" y1="${my - dy}" x2="${mx + dx}" y2="${my + dy}" stroke="${css("--ink")}" stroke-width="4" stroke-linecap="round"/>`;
  });
  // the pointers the wave set, if any: a short arrow from each place in the direction of each move it allows
  (w.pointers || []).forEach(([q, m, toward]) => {
    const [cx, cy] = at(q), [dr, dc] = [[-1, 0], [1, 0], [0, -1], [0, 1]][m], color = css(toward ? "--good" : "--bad");
    const x1 = cx + dc * 12, y1 = cy + dr * 12, x2 = cx + dc * 22, y2 = cy + dr * 22;
    s += `<g opacity="0.75"><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="2"/><polygon points="${x2 + dc * 3},${y2 + dr * 3} ${x2 - dc * 2 - dr * 3},${y2 - dr * 2 - dc * 3} ${x2 - dc * 2 + dr * 3},${y2 - dr * 2 + dc * 3}" fill="${color}"/></g>`;
  });
  s += line(path, css("--good"), "", -4) + line(held, css("--accent"), "4 3", 4);
  const pointerLegend = w.pointers ? `<span>short arrows: the pointers the wave set (<span style="color:${css("--good")}">toward the goal</span>, <span style="color:${css("--bad")}">not</span>)</span>` : "";
  document.getElementById("walkGrid").innerHTML = s + `</svg><div class="legend"><span><i class="sw" style="background:${css("--good")};height:3px"></i>expected</span><span><i class="sw" style="background:${css("--accent")};height:3px"></i>held</span>${pointerLegend}</div>`;
}
// the kinds of populations (runs written with proto.lif.net): a menu that shows one kind at a time
let kindShown = "";
function kindMenu(r) {
  const bar = document.getElementById("kindBar"), menu = document.getElementById("kindFilter");
  kindShown = "";
  if (!r.kinds || r.blueprint) { bar.style.display = "none"; return; }
  bar.style.display = "";
  const counts = {};
  Object.keys(r.rates).filter(n => !(r.hide || []).includes(n)).forEach(n => { counts[r.kinds[n]] = (counts[r.kinds[n]] || 0) + 1; });
  menu.innerHTML = `<option value="">every kind</option>` +
    Object.entries(counts).map(([k, n]) => `<option value="${k}">${k} (${n})</option>`).join("");
}
document.getElementById("kindFilter").addEventListener("change", ev => { kindShown = ev.target.value; draw(); });
// a pair learning: its node, the place seen and the place it drives, and the weights, on the run's time axis
let learnPair = 0, learnLayout = null, learnDefaults = null;
function sizeCanvas(cv, H) {
  cv.style.height = H + "px";
  const rect = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
  cv.width = Math.round(rect.width * dpr); cv.height = Math.round(H * dpr);
  const ctx = cv.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.font = `11px ${getComputedStyle(document.body).fontFamily}`;
  return [ctx, rect.width];
}
function lineChart(ctx, x0, y0, w, h, xmax, ymax, series, xlabel) {
  ctx.strokeStyle = css("--line"); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0, y0 + h); ctx.lineTo(x0 + w, y0 + h); ctx.stroke();
  ctx.fillStyle = css("--muted");
  [0, ymax / 2, ymax].forEach(v => ctx.fillText(`${+v.toFixed(1)} mV`, 4, y0 + h - v / ymax * h + 4));
  ctx.fillText(xlabel, x0 + w - ctx.measureText(xlabel).width, y0 + h + 14);
  series.forEach(([xs, ys, color]) => {
    ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.beginPath();
    ys.forEach((v, k) => { const px = x0 + xs[k] / xmax * w, py = y0 + h - Math.min(v, ymax) / ymax * h; k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); });
    ctx.stroke(); ctx.lineWidth = 1;
  });
}
function learn(r) {
  const card = document.getElementById("learnCard");
  if (!r.learn) { card.style.display = "none"; learnLayout = null; return; }
  card.style.display = "";
  const textBox = document.getElementById("learnText");
  if (learnDefaults === null) learnDefaults = [textBox.textContent, document.getElementById("learnTo").textContent, document.getElementById("learnElse").textContent];
  textBox.textContent = r.learn.text || learnDefaults[0];
  document.getElementById("learnTo").textContent = r.learn.legend ? r.learn.legend[0] : learnDefaults[1];
  document.getElementById("learnElse").textContent = r.learn.legend ? r.learn.legend[1] : learnDefaults[2];
  const box = document.getElementById("learnPairs"); box.innerHTML = "";
  r.learn.pairs.forEach((p, k) => {
    const b = document.createElement("button"); b.textContent = p.label + (p.post ? ` → ${p.reached}` : " (a wall)");
    b.className = k === learnPair ? "on" : ""; b.onclick = () => { learnPair = k; learn(r); }; box.appendChild(b);
  });
  const p = r.learn.pairs[learnPair], wts = r.weights;
  let rows = [[p.move, "the move (input)", css("--input")], [p.node, "the node (source)", css("--heat")]];
  if (p.seen) rows.push([p.seen, "the place seen (input)", css("--input")], [p.post, "the place it drives (target)", css("--heat")]);
  if (p.rows) rows = p.rows.map(([name, label, kind]) => [name, label, css(kind === "input" ? "--input" : "--heat")]);
  const left = 170, right = 8, rowH = 16, top = 22, chartH = 110;
  const H = top + rows.length * rowH + 14 + chartH + 22;
  const cv = document.getElementById("learnTrace"), [ctx, W] = sizeCanvas(cv, H);
  const [t0, t1] = p.window, plotW = W - left - right, x = t => left + (t - t0) / (t1 - t0) * plotW;
  ctx.clearRect(0, 0, W, H);
  ctx.save(); ctx.beginPath(); ctx.rect(left, 0, plotW, H); ctx.clip();
  r.phases.forEach((ph, k) => {
    if (ph.end <= t0 || ph.start >= t1) return;
    if (ph.inputs.includes("learning")) { ctx.fillStyle = css("--grid"); ctx.fillRect(x(ph.start), 0, x(ph.end) - x(ph.start), H - 20); }
    ctx.strokeStyle = css("--line"); ctx.beginPath(); ctx.moveTo(x(ph.start), 0); ctx.lineTo(x(ph.start), H - 20); ctx.stroke();
    ctx.fillStyle = css("--muted"); ctx.fillText(ph.label, x(ph.start) + 3, 13);
  });
  ctx.restore();
  rows.forEach(([name, label, rgb], k) => {
    const y = top + k * rowH; ctx.fillStyle = css("--ink"); ctx.fillText(`${label}`, 4, y + rowH - 4);
    (r.rates[name] || []).forEach((v, i) => {
      if (v <= 0 || i * r.bin < t0 || i * r.bin >= t1) return;
      ctx.fillStyle = `rgba(${rgb}, ${Math.min(1, 0.08 + v / 100)})`;
      ctx.fillRect(x(i * r.bin), y + 1, Math.max(1, x(t0 + r.bin) - x(t0)), rowH - 2);
    });
  });
  const cy = top + rows.length * rowH + 14, ts = wts.times;
  const series = [[ts, wts.series[p.elsewhere], css("--bad")]];
  if (p.to) series.unshift([ts, wts.series[p.to], css("--good")]);
  const ymax = Math.max(2, ...series.flatMap(s => s[1].filter((_, k) => ts[k] >= t0 && ts[k] <= t1))) * 1.1;
  // the time axis of the chart is the run's: draw it under the rows
  const chartX0 = left, chartW = plotW;
  ctx.strokeStyle = css("--line"); ctx.beginPath(); ctx.moveTo(chartX0, cy); ctx.lineTo(chartX0, cy + chartH); ctx.lineTo(chartX0 + chartW, cy + chartH); ctx.stroke();
  ctx.fillStyle = css("--muted");
  [0, ymax / 2, ymax].forEach(v => ctx.fillText(`${v.toFixed(1)} mV`, left - 46, cy + chartH - v / ymax * chartH + 4));
  ctx.fillText("weight", 4, cy + chartH / 2);
  series.forEach(([xs, ys, color]) => {
    ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.beginPath();
    let first = true;
    ys.forEach((v, k) => { if (xs[k] < t0 || xs[k] > t1) return; const px = x(xs[k]), py = cy + chartH - v / ymax * chartH; first ? ctx.moveTo(px, py) : ctx.lineTo(px, py); first = false; });
    ctx.stroke(); ctx.lineWidth = 1;
  });
  ctx.fillStyle = css("--muted");
  for (let t = 0; t <= t1 - t0; t += 100) ctx.fillText(t === 0 ? "0 ms" : `${t}`, x(t0 + t) - 8, H - 4);
  const last = k => wts.series[k][wts.series[k].length - 1];
  learnLayout = { left, plotW, r, p };
  const dir = r.learn.legend ? "from" : "to";
  document.getElementById("learnReadout").textContent = p.to
    ? `The step of this pair (it starts ${Math.round(t0)} ms into the run above). After the ${r.learn.pairs.length} moves shown: ${dir} ${p.reached} ${last(p.to).toFixed(2)} mV, ${dir} the other places ${last(p.elsewhere).toFixed(2)} mV on average.`
    : `A wall: nothing is seen, so nothing fires with the ${r.learn.legend ? "comparator" : "node"} to bind, and its weights stay at ${last(p.elsewhere).toFixed(2)} mV on average.`;
  // across the exploration
  const ac = r.learn.across, cv2 = document.getElementById("learnAcross"), [c2, W2] = sizeCanvas(cv2, 170);
  c2.clearRect(0, 0, W2, 170);
  if (!ac) return;
  const n = ac.from + ac.series[p.elsewhere].length, xs = ac.series[p.elsewhere].map((_, k) => ac.from + k + 1);
  const ser = [[xs, ac.series[p.elsewhere], css("--bad")]];
  if (p.to) ser.unshift([xs, ac.series[p.to], css("--good")]);
  const ym = Math.max(2, ...ser.flatMap(s => s[1])) * 1.1, x0 = 60, w0 = W2 - x0 - 10, h0 = 130;
  c2.strokeStyle = css("--muted");
  (ac.visits[p.label] || []).forEach(v => { const px = x0 + v / n * w0; c2.beginPath(); c2.moveTo(px, 10 + h0); c2.lineTo(px, 10 + h0 + 6); c2.stroke(); });
  lineChart(c2, x0, 10, w0, h0, n, ym, ser, `moves explored (${n})`);
}
// the map learned: an arrow per pair, from its place in the direction of its move
const STEPS_RC = [[-1, 0], [1, 0], [0, -1], [0, 1]], MOVE_LABEL = ["up", "down", "left", "right"];
function learnedMap(r) {
  const card = document.getElementById("mapCard");
  if (!r.map) { card.style.display = "none"; return; }
  card.style.display = "";
  const m = r.map, cell = 64, pad = 10, Wd = m.cols * cell + 2 * pad, Hd = m.rows * cell + 2 * pad;
  const at = q => [pad + (q % m.cols) * cell + cell / 2, pad + Math.floor(q / m.cols) * cell + cell / 2];
  const count = { right: 0, wrong: 0, unknown: 0, wallRight: 0, wallWrong: 0 };
  let s = `<svg width="${Wd}" height="${Hd}">`;
  for (let q = 0; q < m.rows * m.cols; q++) {
    const [cx, cy] = at(q);
    s += `<rect x="${cx - cell / 2 + 2}" y="${cy - cell / 2 + 2}" width="${cell - 4}" height="${cell - 4}" rx="6" fill="${css("--bg")}" stroke="${css("--line")}"/>`;
    s += `<text x="${cx}" y="${cy + 4}" text-anchor="middle" font-size="11" fill="${css("--muted")}">${q}</text>`;
  }
  (m.walls || []).forEach(([a, b]) => {
    const [ax, ay] = at(a), [bx, by] = at(b), mx = (ax + bx) / 2, my = (ay + by) / 2;
    const [dx, dy] = ax === bx ? [cell / 2, 0] : [0, cell / 2];
    s += `<line x1="${mx - dx}" y1="${my - dy}" x2="${mx + dx}" y2="${my + dy}" stroke="${css("--ink")}" stroke-width="4" stroke-linecap="round"/>`;
  });
  m.pairs.forEach(p => {
    const [cx, cy] = at(p.place), [dr, dc] = STEPS_RC[p.move], wall = p.leads === p.place, known = p.max >= 1;
    let color, kind;
    if (wall) { kind = known ? "wallWrong" : "wallRight"; if (!known) { count.wallRight++; return; } color = css("--bad"); }
    else if (!known) { kind = "unknown"; color = css("--muted"); }
    else if (p.strongest === p.leads) { kind = "right"; color = css("--good"); }
    else { kind = "wrong"; color = css("--bad"); }
    count[kind]++;
    const len = wall ? cell * 0.22 : cell * 0.42, x1 = cx + dc * 10 + (dr ? (p.move === 0 ? -6 : 6) : 0), y1 = cy + dr * 10 + (dc ? (p.move === 2 ? -6 : 6) : 0);
    const x2 = x1 + dc * len, y2 = y1 + dr * len, op = known ? Math.min(1, 0.35 + (p.to || p.max) / 12) : 0.6;
    const head = `${x2},${y2} ${x2 - dc * 6 - dr * 4},${y2 - dr * 6 - dc * 4} ${x2 - dc * 6 + dr * 4},${y2 - dr * 6 + dc * 4}`;
    const tip = `${p.place} ${MOVE_LABEL[p.move]}: ${wall ? "into a wall or an edge" : "leads to " + p.leads}; taken ${p.visits} times; ` +
      (wall ? `strongest weight ${p.max} mV (${m.from ? "from" : "to"} ${p.strongest})` : `weight ${m.from ? "from" : "to"} ${p.leads} ${p.to} mV, strongest ${m.from ? "from" : "to"} ${p.strongest} (${p.max} mV)`);
    s += `<g opacity="${op}"><title>${tip}</title><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="2.5" ${known ? "" : 'stroke-dasharray="3 3"'}/><polygon points="${head}" fill="${color}"/></g>`;
  });
  document.getElementById("mapGrid").innerHTML = s + `</svg><div class="legend"><span><i class="sw" style="background:${css("--good")};height:3px"></i>learned right (${count.right})</span><span><i class="sw" style="background:${css("--bad")};height:3px"></i>learned wrong (${count.wrong + count.wallWrong})</span><span><i class="sw" style="background:${css("--muted")};height:3px"></i>not learned: below 1 mV (${count.unknown})</span><span>into a wall or an edge, right: no arrow (${count.wallRight})</span></div>`;
  document.getElementById("mapMeta").textContent = (m.from ? "The wave's links, onto the comparators. " : "") + `After ${m.explored} random moves. An arrow per pair (place, move) that leads somewhere, from the place toward where the move leads: green if its strongest learned link ${m.from ? "comes from" : "goes to"} that place (above 1 mV), red if it goes elsewhere, dashed grey if nothing reached 1 mV (most of these pairs were never taken). Darker is stronger. Hover an arrow for its weights and how often it was taken.`;
  const cv = document.getElementById("mapCurve"), [ctx, W] = sizeCanvas(cv, 200);
  ctx.clearRect(0, 0, W, 200);
  const x0 = 40, w0 = W - x0 - 10, h0 = 160, xs = m.curve.map(c => c[0]), ys = m.curve.map(c => c[1]);
  ctx.strokeStyle = css("--line"); ctx.beginPath(); ctx.moveTo(x0, 10); ctx.lineTo(x0, 10 + h0); ctx.lineTo(x0 + w0, 10 + h0); ctx.stroke();
  ctx.fillStyle = css("--muted"); [0, 0.5, 1].forEach(v => ctx.fillText(v.toFixed(1), 8, 10 + h0 - v * h0 + 4));
  ctx.fillText(`moves explored (${m.explored})`, x0 + w0 - 110, 10 + h0 + 14);
  ctx.strokeStyle = css("--accent"); ctx.lineWidth = 2; ctx.beginPath();
  xs.forEach((v, k) => { const px = x0 + v / m.explored * w0, py = 10 + h0 - ys[k] * h0; k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); });
  ctx.stroke(); ctx.lineWidth = 1;
}
// the binding card (L30): the relation register, the role items, the conjunctions (a unit per relation and
// object), the associations and the answer, drawn as a circuit and lit by their rates at the time chosen; the
// links learned are drawn from their source to their item, lit as their source fires
function rateAt(r, name, t) {
  const v = r.rates[name]; if (!v) return 0;
  const i = Math.floor(t / r.bin); let s = 0, n = 0;
  for (let k = i - 1; k <= i + 1; k++) if (k >= 0 && k < v.length) { s += v[k]; n++; }
  return n ? s / n : 0;
}
const isAsk = ph => /\?( take)?$/.test(ph.label) || /^goal o\d+: the wave starts/.test(ph.label);  // L42 on: the goal shown
function binding(r) {
  const card = document.getElementById("bindCard");
  if (!r.binding) { card.style.display = "none"; return; }
  card.style.display = "";
  const b = r.binding, R = b.relations, N = b.objects, t = now;
  const ph = r.phases.find(p => t >= p.start && t < p.end) || r.phases[r.phases.length - 1];
  const on = ph.inputs.filter(n => n !== "learning");
  document.getElementById("bindAt").innerHTML = `<b>${Math.round(t)} ms</b> · phase: <b>${ph.label}</b>` +
    ` · inputs on: ${on.length ? on.join(", ") : "none"}${ph.inputs.includes("learning") ? " · <b>learning on</b>" : ""}`;
  const heat = css("--heat"), ink = css("--ink"), muted = css("--muted"), line = css("--line"), acc = css("--accent");
  const lit = v => Math.min(1, v / 80);
  const fill = v => `rgba(${heat}, ${(0.05 + 0.95 * lit(v)).toFixed(3)})`;
  const txt = v => lit(v) > 0.55 ? "#fff" : ink;
  // geometry: the agent side on the left (items, conjunctions, pa), the patient side on the right, the
  // relation register at the far left, on the rows of the conjunctions it opens; the answer below
  const cw = 46, gap = 70, relX = 34, x0 = [110, 110 + N * cw + gap];
  const yItem = 64, yConj = [], yAssoc = b.conjunctions ? 140 + 38 * R + 46 : 230, yAns = yAssoc + 92;
  for (let q = 0; q < R; q++) yConj.push(140 + 38 * q);
  const hasRes = "res_0" in r.rates, yRes = yAns + 70;
  const W = x0[1] + N * cw + 20, H = (hasRes ? yRes : yAns) + 40;
  const colX = (side, k) => x0[side] + k * cw + cw / 2;
  const pos = {};
  for (let side = 0; side < 2; side++) for (let k = 0; k < N; k++) {
    pos[`f_${side}_${k}`] = [colX(side, k), yItem];
    pos[`${["pa", "ag"][side]}_${k}`] = [colX(side, k), yAssoc];
    if (b.conjunctions) for (let q = 0; q < R; q++) pos[`${["pcj", "acj"][side]}_${q}_${k}`] = [colX(side, k), yConj[q]];
  }
  for (let q = 0; q < R; q++) pos[`rel_${q}`] = [relX, yConj[q]];
  const ansX0 = (W - N * cw) / 2;
  for (let k = 0; k < N; k++) pos[`f_ans_${k}`] = [ansX0 + k * cw + cw / 2, yAns];
  if (hasRes) for (let k = 0; k < N; k++) pos[`res_${k}`] = [ansX0 + k * cw + cw / 2, yRes];
  let s = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="system-ui, sans-serif">`;
  const head = (x, y, text, anchor = "start") => `<text x="${x}" y="${y}" font-size="11" fill="${muted}" text-anchor="${anchor}">${text}</text>`;
  s += head(x0[0], 30, "agent items (f_0): the object held as agent") + head(x0[1], 30, "patient items (f_1): the object held as patient");
  s += head(relX, yConj[0] - 26, "relation", "middle");
  if (b.conjunctions) s += head(x0[0], yConj[0] - 26, "conjunctions pcj (relation · agent)") + head(x0[1], yConj[0] - 26, "conjunctions acj (relation · patient)");
  s += head(x0[0], yAssoc - 26, "pa: the patient of (taught by f_1)") + head(x0[1], yAssoc - 26, "ag: the agent of (taught by f_0)");
  s += head(W / 2, yAns - 26, "the answer (f_ans): read from pa by ask_pa, from ag by ask_ag", "middle");
  if (hasRes) s += head(W / 2, yRes - 22, "the result (res): the answer kept while take is on, copied into a role by copy_agent or copy_patient", "middle");
  // wiring, faint: the items down their column, the relation along its row (the gates it opens), the reads
  const wire = (a, c, extra = "") => `<line x1="${a[0]}" y1="${a[1]}" x2="${c[0]}" y2="${c[1]}" stroke="${line}" stroke-width="1" ${extra}/>`;
  if (b.conjunctions) {
    for (let side = 0; side < 2; side++) for (let k = 0; k < N; k++) s += wire(pos[`f_${side}_${k}`], [colX(side, k), yConj[R - 1]]);
    for (let q = 0; q < R; q++) s += wire(pos[`rel_${q}`], [x0[1] + N * cw, yConj[q]], 'stroke-dasharray="2 3"');
  }
  for (let side = 0; side < 2; side++) for (let k = 0; k < N; k++) s += wire(pos[`${["pa", "ag"][side]}_${k}`], pos[`f_ans_${k}`], 'stroke-dasharray="2 4"');
  // the links learned: faint by their weight, lit by their source's rate
  b.links.forEach(([src, tgt, w]) => {
    const a = pos[src], c = pos[tgt]; if (!a || !c) return;
    const wt = Math.min(1, w / 16), act = lit(rateAt(r, src, t)), op = 0.07 * wt + 0.9 * wt * act;
    const midY = (a[1] + c[1]) / 2;
    s += `<path d="M${a[0]},${a[1] + 13} C${a[0]},${midY} ${c[0]},${midY} ${c[0]},${c[1] - 15}" fill="none" stroke="${acc}" stroke-opacity="${op.toFixed(3)}" stroke-width="${(1 + 2 * act * wt).toFixed(2)}"><title>${src} → ${tgt}: ${w.toFixed(1)} mV learned</title></path>`;
  });
  // the populations
  const node = (name, label, square) => {
    const [x, y] = pos[name], v = rateAt(r, name, t);
    const body = square
      ? `<rect x="${x - 16}" y="${y - 13}" width="32" height="26" rx="5" fill="${fill(v)}" stroke="${line}"/>`
      : `<circle cx="${x}" cy="${y}" r="15" fill="${fill(v)}" stroke="${line}"/>`;
    return `<g><title>${name}: ${Math.round(v)} Hz</title>${body}<text x="${x}" y="${y + 4}" font-size="10.5" text-anchor="middle" fill="${txt(v)}">${label}</text></g>`;
  };
  for (let q = 0; q < R; q++) s += node(`rel_${q}`, `r${q}`);
  for (let side = 0; side < 2; side++) for (let k = 0; k < N; k++) {
    s += node(`f_${side}_${k}`, `o${k}`) + node(`${["pa", "ag"][side]}_${k}`, `o${k}`);
    if (b.conjunctions) for (let q = 0; q < R; q++) s += node(`${["pcj", "acj"][side]}_${q}_${k}`, `r${q}·o${k}`, true);
  }
  for (let k = 0; k < N; k++) s += node(`f_ans_${k}`, `o${k}`);
  if (hasRes) for (let k = 0; k < N; k++) s += wire(pos[`f_ans_${k}`], pos[`res_${k}`], 'stroke-dasharray="2 4"') + node(`res_${k}`, `o${k}`);
  document.getElementById("bindSvg").innerHTML = s + "</svg>";
  document.getElementById("bindText").textContent = (b.conjunctions
    ? "Storing a fact, the relation held (rel) opens its row of conjunctions: a unit r·o fires only while object o is held in its role under relation r. The unit in the agent's column binds to the patient's item in pa, which the patient teaches; the unit in the patient's column to the agent's item in ag. A question holds a relation and an object: one unit fires, and its learned link fires the answer's item. "
    : "The lesion: no conjunctions. The role items and the relation items bind to pa and ag apart, and their drives add up: each relation binds to every object of its relation, and the agents follow. ")
    + "Curves from a source to an item of pa or ag: the links learned (1 mV and above), lit as their source fires; hover a curve for its weight, a population for its rate. The time is the page's.";
  document.getElementById("bindLegend").innerHTML = `<span><i class="sw" style="background:rgba(${heat},0.05);border:1px solid ${line}"></i>silent</span><span><i class="sw" style="background:rgba(${heat},0.55)"></i>40 Hz</span><span><i class="sw" style="background:rgb(${heat})"></i>80 Hz and above</span><span><i class="sw" style="background:${acc};height:3px"></i>a link learned, its source firing</span><span>circles: populations · squares: conjunctions (relation·object)</span>`;
}
// the fact graph card (L42 to L45): the objects shown in facts as nodes, each fact stored as an arrow from its agent
// to its patient, drawn once shown, as wide as its links learned (read at the end of each phase), lit by the rate
// of a population of its own (its units, its comparator, its pointer); the nodes lit by the rate of their object's
// populations, the origin and goal registers as rings
const actCache = new WeakMap();
function activityAt(r, name, t) {  // a population's rate (Hz) from the run's packed activity, over three bins
  const a = r.activity; if (!a) return rateAt(r, name, t);
  let m = actCache.get(r); if (!m) { m = {}; actCache.set(r, m); }
  if (!(name in m)) { const s = a.rates[name]; m[name] = a.bytes ? a.bytes[name] || null : s ? Uint8Array.from(atob(s), ch => ch.charCodeAt(0)) : null; }
  const v = m[name]; if (!v) return 0;
  const i = Math.floor(t / a.bin), w = a.bin < 50 ? 1 : 0; let s = 0, n = 0;  // one bin from 50 ms a bin
  for (let k = i - w; k <= i + w; k++) if (k >= 0 && k < v.length) { s += v[k]; n++; }
  return n ? s / n : 0;
}
const FACT_NODES = [
  ["the roles held (f_0, f_1)", q => [`f_0_${q}`, `f_1_${q}`]],
  ["the patient recalled (pa)", q => [`pa_${q}`]], ["the agent recalled (ag)", q => [`ag_${q}`]],
  ["the answer (f_ans)", q => [`f_ans_${q}`]], ["the result (res)", q => [`res_${q}`]],
  ["the wave's places (w)", q => [`w${q}`]], ["the wave's climbs (wu)", q => [`wu${q}`]],
];
const FACT_EDGES = [
  ["its unit, patients' pool (pu)", f => `pu_${f.unit}`], ["its unit, agents' pool (au)", f => `au_${f.agent_unit}`],
  ["its comparator (wx)", f => `wx${f.unit}`], ["its pointer (wk)", f => `wk${f.unit}_0`],
  ["its loop's gate (amp, L45)", f => `amp_${f.unit}`],
];
const FACT_LINKS = [
  ["the recall, a → b (pu → pa)", ["recall"]], ["the recall back, b → a (au → ag)", ["back"]],
  ["the wave (the weakest of its three links)", ["wave_in", "wave_out", "wave_self"]],
];
for (const [id, list] of [["factNode", FACT_NODES], ["factEdge", FACT_EDGES], ["factLink", FACT_LINKS]]) {
  const sel = document.getElementById(id);
  list.forEach(([label], k) => { const o = document.createElement("option"); o.value = k; o.textContent = label; sel.appendChild(o); });
  sel.addEventListener("change", () => factGraph(D.runs[current]));
}
function factGraph(r) {
  const card = document.getElementById("factCard");
  if (!r.fact_graph) { card.style.display = "none"; return; }
  card.style.display = "";
  const g = r.fact_graph, t = now;
  const ph = r.phases.find(p => t >= p.start && t < p.end) || r.phases[r.phases.length - 1];
  const on = ph.inputs.filter(n => n !== "learning");
  document.getElementById("factAt").innerHTML = `<b>${Math.round(t)} ms</b> · phase: <b>${ph.label}</b>` +
    ` · inputs on: ${on.length ? on.join(", ") : "none"}${ph.inputs.includes("learning") ? " · <b>learning on</b>" : ""}`;
  const heat = css("--heat"), ink = css("--ink"), muted = css("--muted"), line = css("--line");
  const colours = [css("--accent"), `rgb(${css("--input")})`, css("--good"), css("--bad")];
  const lit = v => Math.min(1, v / 80);
  // the links' weights at t: the last reading at or before it, each kind scaled by its largest over the run
  let at = 0; while (at + 1 < g.times.length && g.times[at + 1] <= t) at++;
  const kinds = FACT_LINKS[+document.getElementById("factLink").value][1];
  const top = {};
  for (const kind of ["recall", "back", "wave_in", "wave_out", "wave_self"])
    top[kind] = Math.max(1e-9, ...g.facts.map(f => Math.max(...f.links[kind])));
  const strength = f => Math.min(...kinds.map(kind => f.links[kind][at] / top[kind]));
  const nodeOf = FACT_NODES[+document.getElementById("factNode").value][1];
  const edgeOf = FACT_EDGES[+document.getElementById("factEdge").value][1];
  // the nodes on a circle, in the order of their objects; an object appears with the first fact that shows it
  const W = 560, H = 470, cx = W / 2, cy = H / 2 + 6, R = 175, rad = 23;
  const pos = {};
  g.objects.forEach((q, k) => { const a = -Math.PI / 2 + 2 * Math.PI * k / g.objects.length; pos[q] = [cx + R * Math.cos(a), cy + R * Math.sin(a)]; });
  const shown = g.facts.filter(f => f.shown !== null && f.shown <= t);
  const present = new Set(shown.flatMap(f => [f.a, f.b]));
  let s = `<svg width="100%" style="max-width:${W}px" viewBox="0 0 ${W} ${H}" font-family="system-ui, sans-serif">`;
  s += "<defs>" + colours.map((c, k) => `<marker id="fhead${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`).join("") + "</defs>";
  g.objects.forEach(q => {  // the places of the objects not yet shown, faint
    if (present.has(q)) return;
    const [x, y] = pos[q];
    s += `<circle cx="${x}" cy="${y}" r="${rad}" fill="none" stroke="${line}" stroke-dasharray="3 4"/>`;
  });
  let learned = 0;
  shown.forEach(f => {  // a fact: a curved arrow from agent to patient, bent to its right, so a → b and b → a part
    const [x1, y1] = pos[f.a], [x2, y2] = pos[f.b], dx = x2 - x1, dy = y2 - y1, d = Math.hypot(dx, dy);
    const ux = dx / d, uy = dy / d, bend = 0.2 * d, mx = (x1 + x2) / 2 - uy * bend, my = (y1 + y2) / 2 + ux * bend;
    const from = [x1 + (mx - x1) / Math.hypot(mx - x1, my - y1) * (rad + 2), y1 + (my - y1) / Math.hypot(mx - x1, my - y1) * (rad + 2)];
    const to = [x2 + (mx - x2) / Math.hypot(mx - x2, my - y2) * (rad + 4), y2 + (my - y2) / Math.hypot(mx - x2, my - y2) * (rad + 4)];
    const w = strength(f), act = lit(activityAt(r, edgeOf(f), t)), colour = colours[f.r % colours.length];
    learned += f.links.recall[at] >= 1;
    const path = `M${from[0].toFixed(1)},${from[1].toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${to[0].toFixed(1)},${to[1].toFixed(1)}`;
    const info = `r${f.r}: o${f.a} → o${f.b} · units pu_${f.unit}, au_${f.agent_unit} · ` +
      ["recall", "back", "wave_in", "wave_out", "wave_self"].map(k => `${k} ${f.links[k][at].toFixed(1)} mV`).join(", ") +
      ` · ${edgeOf(f)} ${Math.round(activityAt(r, edgeOf(f), t))} Hz`;
    if (act > 0.05) s += `<path d="${path}" fill="none" stroke="${colour}" stroke-opacity="${(0.35 * act).toFixed(3)}" stroke-width="${(6 + 10 * act).toFixed(1)}" stroke-linecap="round"/>`;
    s += `<path d="${path}" fill="none" stroke="${colour}" stroke-opacity="${(0.35 + 0.65 * Math.max(w, act)).toFixed(3)}" stroke-width="${(0.8 + 4.5 * w).toFixed(2)}"${w < 0.05 ? ' stroke-dasharray="3 3"' : ""} marker-end="url(#fhead${f.r % colours.length})"><title>${info}</title></path>`;
  });
  g.objects.forEach(q => {  // the objects shown, lit by their populations; the origin and goal registers as rings
    if (!present.has(q)) return;
    const [x, y] = pos[q], v = Math.max(...nodeOf(q).map(n => activityAt(r, n, t)));
    const orig = lit(activityAt(r, `orig_${q}`, t)), goal = lit(activityAt(r, `goal_${q}`, t));
    if (orig > 0.1) s += `<circle cx="${x}" cy="${y}" r="${rad + 5}" fill="none" stroke="rgb(${css("--input")})" stroke-width="${(1 + 3 * orig).toFixed(1)}"/>`;
    if (goal > 0.1) s += `<circle cx="${x}" cy="${y}" r="${rad + 9}" fill="none" stroke="${css("--good")}" stroke-width="${(1 + 3 * goal).toFixed(1)}"/>`;
    s += `<g><title>o${q}: ${nodeOf(q).map(n => `${n} ${Math.round(activityAt(r, n, t))} Hz`).join(", ")}</title>` +
      `<circle cx="${x}" cy="${y}" r="${rad}" fill="rgba(${heat}, ${(0.06 + 0.94 * lit(v)).toFixed(3)})" stroke="${line}"/>` +
      `<text x="${x}" y="${y + 4}" font-size="12" text-anchor="middle" fill="${lit(v) > 0.55 ? "#fff" : ink}">o${q}</text></g>`;
  });
  s += `<text x="10" y="18" font-size="11" fill="${muted}">${shown.length} of ${g.facts.length} facts shown · ${learned} recalled (pu → pa at 1 mV and above)</text>`;
  document.getElementById("factSvg").innerHTML = s + "</svg>";
  document.getElementById("factText").textContent = "Only what the network was shown: an object appears with the first fact that names it, a fact when its relation is held. Each arrow's width is read from the synapses of the units recruited for that fact (the unit of the patients' pool learned most strongly from its agent and relation, and the agents' pool's from its patient and relation), at the end of each phase: dashed while nothing is learned, wider as the links grow. Its colour is its relation. An arrow glows while its own population fires, an object fills as its populations fire; rings: the origin register (orange) and the goal's (green). Hover an arrow for its weights, an object for its rates. The time is the page's.";
  document.getElementById("factLegend").innerHTML = Array.from({ length: g.relations }, (_, k) => `<span><i class="sw" style="background:${colours[k % colours.length]};height:3px"></i>relation r${k}</span>`).join("") +
    `<span><i class="sw" style="background:rgba(${heat},0.06);border:1px solid ${line}"></i>silent</span><span><i class="sw" style="background:rgb(${heat})"></i>80 Hz and above</span>`;
}
// whether a run has something for the tab, and the cards drawn: all of them for a run chosen, those that follow the
// time when it moves
const hasScene = r => !!(r.walk || r.learn || r.map || r.binding || r.fact_graph || !r.blueprint);
function sceneRun(r) {
  document.getElementById("title").textContent = r.name;
  document.getElementById("expect").textContent = r.expect ? "Expected: " + r.expect + "." : "";
  kindMenu(r); learnPair = 0;  // drawn when the tab is shown (`sceneAll`)
}
function sceneAll(r) { draw(); walk(r); learn(r); learnedMap(r); binding(r); factGraph(r); }
function sceneTime(r) { if (!r.blueprint) draw(); binding(r); factGraph(r); }
