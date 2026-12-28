// The browser's motifs against the tables of L19, L20 and L22 (20 seeds, rates in Hz, mean ± standard error): `node check_lif.js`.
const LIF = require("./lif.js"), SEEDS = 20;
function rates(net, ms, skip, names) {
  const f = [], t0 = net.t; let from = 0;
  while (net.t < t0 + ms) { if (net.t < t0 + skip - 1e-6) { f.length = 0; } net.step(f); }
  return names.map(k => { const p = net.pops[k]; return f.filter(i => i >= p.start && i < p.start + p.n).length / p.n / (ms - skip) * 1000; });
}
const ONLY = process.argv[2] || "";                // `node check_lif.js latch`: one motif (they do not depend on each other)
const show = (name, runs, want) => {
  const cells = want.map((w, k) => { const x = runs.map(r => r[k]), m = x.reduce((a, b) => a + b) / x.length;
    const se = Math.sqrt(x.reduce((a, b) => a + (b - m) ** 2, 0) / (x.length - 1) / x.length); return `${m.toFixed(1)} ± ${se.toFixed(1)} (${w})`; });
  console.log(name.padEnd(24), cells.join("   "));
};
const each = f => Array.from({ length: SEEDS }, (_, s) => f(s + 1));
console.log("measured here (reported)");
for (const [name, cut, want] of [["gate", null, [0.0, 1.5, 40.6]], ["gate, no hold", "hold", [58.3, 127.5, 58.3]], ["gate, no release", "release", [0.0, 1.5, 0.0]]].filter(x => x[0].startsWith(ONLY)))
  show(name + ": a47 a83 both47", each(s => {
    const one = (a, g) => { const net = LIF.network(LIF.MOTIFS.gate, s); if (cut) net.wire(cut, false); net.set("a", a); rates(net, 1000, 0, ["y"]); net.set("g", g); return rates(net, 200, 0, ["y"])[0]; };
    return [one(25, 0), one(35, 0), one(25, 25)]; }), want);
for (const [name, cut, want] of [["latch", null, [86.2, 80.1, 0.1, 0.0]], ["latch, no loop", "loop", [32.8, 0, 0, 0]], ["latch, no inhibition", "feedback", [266.4, 380.9, 348.2, 384.5]]].filter(x => x[0].startsWith(ONLY)))
  show(name, each(s => { const net = LIF.network(LIF.MOTIFS.latch, s); if (cut) net.wire(cut, false); rates(net, 300, 0, ["m"]);
    return [[25, 0, 200], [0, 0, 1000], [0, 25, 200], [0, 0, 1000]].map(([a, b, ms]) => { net.set("s", a); net.set("r", b); return rates(net, ms, 100, ["m"])[0]; }); }), want);
for (const [name, cut, want] of [["choice 25 22 20", false, [32.5, 1.4, 0.3]], ["choice, no competition", true, [331.6, 238.6, 2.1]]].filter(x => x[0].startsWith(ONLY)))
  show(name, each(s => { const net = LIF.network(LIF.MOTIFS.choice, s); if (cut) for (const k of [0, 1, 2]) net.wire("against" + k, false);
    let last;                                      // the trials of the table, in its order, 500 ms without input between them
    for (const drives of [[25, 0, 0], [25, 22, 0], [25, 22, 20]]) {
      drives.forEach((d, k) => net.set("i" + k, d)); last = rates(net, 500, 100, ["s0", "s1", "s2"]);
      drives.forEach((_, k) => net.set("i" + k, 0)); rates(net, 500, 0, []);
    }
    return last; }), want);
