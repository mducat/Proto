// The motifs of L19, L20 and L22 simulated in the browser: the neuron of `circuit.MOTIF` with the values of
// `LIFConfig` (ms, mV), Euler steps of 0.1 ms as in Brian2. `node check_lif.js` compares it with the reported tables.
const LIF = (() => {
  const DT = 0.1, TAU_M = 20, REST = -70, THRESHOLD = -50, RESET = -60, REFRACTORY = 2, NOISE = 4, FROZEN = Math.round(REFRACTORY / DT) - 1;
  const TAU_AMPA = 5, TAU_NMDA = 100, TAU_INH = 10, INPUT_DRIVE = 25;
  const block = v => (1 + Math.exp(-0.062 * THRESHOLD) / 3.57) / (1 + Math.exp(-0.062 * v) / 3.57);

  function generator(seed) {                     // mulberry32, then Box and Muller
    let a = seed >>> 0, spare = null;
    const uniform = () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const normal = () => {
      if (spare !== null) { const s = spare; spare = null; return s; }
      const r = Math.sqrt(-2 * Math.log(1 - uniform())), q = 2 * Math.PI * uniform();
      spare = r * Math.sin(q); return r * Math.cos(q);
    };
    return { uniform, normal };
  }

  // spec: { pops: {name: {n, drive?}}, wires: [{name, from, to, w, kind: "fast" | "slow" | "inh"}] }; pairs joined with p = 0.5
  function network(spec, seed = 1) {
    const rng = generator(seed), pops = {};
    let n = 0;
    for (const [name, p] of Object.entries(spec.pops)) { pops[name] = { start: n, n: p.n }; n += p.n; }
    const v = new Float64Array(n).fill(REST), ga = new Float64Array(n), gn = new Float64Array(n), gi = new Float64Array(n);
    const drive = new Float64Array(n), wait = new Int32Array(n), out = Array.from({ length: n }, () => []);
    for (const [name, p] of Object.entries(spec.pops)) drive.fill(p.drive || 0, pops[name].start, pops[name].start + p.n);
    const onto = { fast: ga, slow: gn, inh: gi }, wires = {};
    for (const w of spec.wires) {
      const a = pops[w.from], b = pops[w.to];
      wires[w.name] = { on: true };
      for (let i = 0; i < a.n; i++) for (let j = 0; j < b.n; j++)
        if (rng.uniform() < 0.5) out[a.start + i].push([onto[w.kind], b.start + j, w.w, wires[w.name]]);
    }
    const kick = NOISE * Math.sqrt(2 / TAU_M) * Math.sqrt(DT);
    const net = {
      t: 0, n, pops, v,
      set(name, mv) { const p = pops[name]; drive.fill(mv, p.start, p.start + p.n); },
      wire(name, on) { wires[name].on = on; },
      step(fired) {                              // one step; the neurons that fired are pushed onto `fired`
        const first = fired.length;
        for (let i = 0; i < n; i++) {
          if (wait[i] > 0) wait[i]--;
          else v[i] += DT * (REST - v[i] + ga[i] + (gn[i] ? gn[i] * block(v[i]) : 0) - gi[i] + drive[i]) / TAU_M + kick * rng.normal();
          ga[i] -= ga[i] * DT / TAU_AMPA; gn[i] -= gn[i] * DT / TAU_NMDA; gi[i] -= gi[i] * DT / TAU_INH;
          if (v[i] > THRESHOLD && wait[i] === 0) fired.push(i);
        }
        for (let k = first; k < fired.length; k++) {
          const i = fired[k];
          v[i] = RESET; wait[i] = FROZEN;
          for (const [g, j, w, wire] of out[i]) if (wire.on) g[j] += w;
        }
        net.t += DT;
      },
    };
    return net;
  }

  const MOTIFS = {
    neuron: { pops: { x: { n: 1 } }, wires: [] },
    gate: {                                      // L22: "gate"
      pops: { a: { n: 40 }, g: { n: 20 }, hold: { n: 20, drive: 30 }, y: { n: 20 } },
      wires: [{ name: "source", from: "a", to: "y", w: 6, kind: "fast" }, { name: "hold", from: "hold", to: "y", w: 10, kind: "inh" },
              { name: "release", from: "g", to: "hold", w: 10, kind: "inh" }],
    },
    latch: {                                     // L19: "slow", recurrence 0.6, feedback 4 and 8
      pops: { s: { n: 20 }, r: { n: 20 }, m: { n: 40 }, inh: { n: 10 } },
      wires: [{ name: "set", from: "s", to: "m", w: 10, kind: "fast" }, { name: "loop", from: "m", to: "m", w: 0.6, kind: "slow" },
              { name: "reset", from: "r", to: "m", w: 15, kind: "inh" }, { name: "toInh", from: "m", to: "inh", w: 4, kind: "fast" },
              { name: "feedback", from: "inh", to: "m", w: 8, kind: "inh" }],
    },
    choice: {                                    // L20: "selector"
      pops: { i0: { n: 20 }, i1: { n: 20 }, i2: { n: 20 }, s0: { n: 40 }, s1: { n: 40 }, s2: { n: 40 }, inh: { n: 20 } },
      wires: [0, 1, 2].flatMap(k => [
        { name: "in" + k, from: "i" + k, to: "s" + k, w: 6, kind: "fast" }, { name: "self" + k, from: "s" + k, to: "s" + k, w: 0.4, kind: "slow" },
        { name: "toInh" + k, from: "s" + k, to: "inh", w: 4, kind: "fast" }, { name: "against" + k, from: "inh", to: "s" + k, w: 8, kind: "inh" }]),
    },
  };
  return { network, MOTIFS, DT, INPUT_DRIVE, THRESHOLD, REST, RESET };
})();
if (typeof module !== "undefined") module.exports = LIF;
