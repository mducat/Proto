# cython: boundscheck=False, wraparound=False, cdivision=True, language_level=3
"""The run of a circuit as its gates (`proto.lif.sim.gates`), whole in compiled code: a step reads the values of the
step before and evaluates only the gates whose inputs changed (event-driven); a stretch where nothing moves is jumped
over. The gates and their inputs are built in `gates.py`; the rules are those of `lite.py`, on booleans."""

from libc.math cimport exp, ceil
from libc.stdint cimport int8_t, int32_t, int64_t, uint8_t

# a node's rule (`GateNet.code`)
DEF POP = 0        # an OR, a gate (an AND), a bus: excitation over its threshold, its clauses met, no veto
DEF DECODED = 1    # a decode: its code's units against the others, weighed
DEF NEGATION = 2   # a NOT, a NOR: the tonic input on, no input
DEF HOLD = 3       # a gate's hold not folded into its gate: on while nothing inhibits it
DEF AUX = 4        # a latch's or a ring's own inhibition, a competition
DEF LATCH = 5      # set by its input held SETTLE steps, held by its loop, cleared by a veto
DEF ATLEAST = 6    # n of its inputs, or one strong enough alone
DEF INPUT = 7      # set by the protocol
DEF DRIVEN = 8     # an input the circuit drives too
DEF GROUP = 9      # a register's item or a selector's output: one of its group
DEF PHASE = 10     # a ring's phase: on for its time, then the next

# the target of an edge (`GateNet.okind`)
DEF TO_E = 0       # the node's excitation (weighed)
DEF TO_V = 1       # the node's vetoes (counted)
DEF TO_CLAUSE = 2  # one of the node's clauses (counted): an OR the node needs


cdef class Kernel:
    cdef public object arrays  # the NumPy arrays behind the views, kept alive
    cdef int64_t n, nsteps, settle, settle_choice, tcount, cap, stamp
    cdef public double time
    cdef double dt, charge_full, tau
    cdef const int8_t[:] code
    cdef const int64_t[:] th, ostart, oidx, ow, cowner, gid, gstart, gmem, pidx, pnext, pnode, tonic_of
    cdef const int8_t[:] okind
    cdef const uint8_t[:] loop, selector, uses_ex, is_input
    cdef int64_t[:] E, V, cnt, armed, gstamp
    cdef int32_t[:] nclause, nsat
    cdef uint8_t[:] s, inputs, weak, incand, innext, newv, hasnew
    cdef int64_t[:] cand, nxt, changed
    cdef int64_t ncand, nnext
    # a folded clause answers a step late, as the hold or the NOT it replaces: its changes wait a step
    cdef int64_t[:] pc0, pd0, pc1, pd1
    cdef int64_t np0, np1
    cdef double[:] pms, pstarted
    # a source's weight on its targets (`--lite`'s level): an input by its rate, a gate relaying it as its source
    cdef double[:] lvl_in, used
    cdef const int64_t[:] gate_src
    # slow synapses: timers
    cdef const int64_t[:] ssrc, stgt, sostart, solist, sadd
    cdef const double[:] sval
    cdef double[:] q, tq
    cdef uint8_t[:] charged, charging
    # bound synapses: one bit each
    cdef const int64_t[:] bsrc, btgt, bval, bgstart, bglist, bcstart, bclist, nbstart, nblist
    cdef uint8_t[:] written, bon, bdirty
    cdef int64_t[:] blist
    cdef int64_t nb
    # the toggles: (time, node)
    cdef public object ttime, tnode
    cdef double[:] tt
    cdef int64_t[:] tn

    def __init__(self, dict a, double dt, int64_t settle, int64_t settle_choice, double charge_full, double tau,
                 int64_t cap):
        self.arrays = a
        self.n = a["code"].shape[0]
        self.dt, self.settle, self.settle_choice, self.charge_full, self.tau = dt, settle, settle_choice, charge_full, tau
        self.code, self.th, self.ostart, self.okind, self.oidx, self.ow = a["code"], a["th"], a["ostart"], a["okind"], a["oidx"], a["ow"]
        self.cowner, self.gid, self.gstart, self.gmem = a["cowner"], a["gid"], a["gstart"], a["gmem"]
        self.pnode = a["pnode"]
        self.lvl_in, self.used, self.gate_src = a["lvl_in"], a["used"], a["gate_src"]
        self.pidx, self.pnext, self.pms, self.pstarted, self.tonic_of = a["pidx"], a["pnext"], a["pms"], a["pstarted"], a["tonic_of"]
        self.loop, self.selector, self.uses_ex, self.is_input = a["loop"], a["selector"], a["uses_ex"], a["is_input"]
        self.E, self.V, self.cnt, self.armed, self.gstamp = a["E"], a["V"], a["cnt"], a["armed"], a["gstamp"]
        self.nclause, self.nsat = a["nclause"], a["nsat"]
        self.s, self.inputs, self.weak = a["s"], a["inputs"], a["weak"]
        self.incand, self.innext, self.newv, self.hasnew = a["incand"], a["innext"], a["newv"], a["hasnew"]
        self.cand, self.nxt, self.changed = a["cand"], a["nxt"], a["changed"]
        self.ssrc, self.stgt, self.sostart, self.solist, self.sadd, self.sval = a["ssrc"], a["stgt"], a["sostart"], a["solist"], a["sadd"], a["sval"]
        self.q, self.tq, self.charged, self.charging = a["q"], a["tq"], a["charged"], a["charging"]
        self.bsrc, self.btgt, self.bval = a["bsrc"], a["btgt"], a["bval"]
        self.bgstart, self.bglist, self.bcstart, self.bclist = a["bgstart"], a["bglist"], a["bcstart"], a["bclist"]
        self.nbstart, self.nblist = a["nbstart"], a["nblist"]
        self.written, self.bon, self.bdirty, self.blist = a["written"], a["bon"], a["bdirty"], a["blist"]
        self.pc0, self.pd0, self.pc1, self.pd1 = a["pc0"], a["pd0"], a["pc1"], a["pd1"]
        self.np0, self.np1 = 0, 0
        self.nb = 0
        self.time, self.nsteps, self.tcount, self.stamp = 0.0, 0, 0, 0
        self.cap = cap
        import numpy as np
        self.ttime, self.tnode = np.zeros(cap), np.zeros(cap, np.int64)
        self.tt, self.tn = self.ttime, self.tnode
        cdef int64_t i
        self.ncand = 0
        for i in range(self.n):  # the first step looks at every node
            self.cand[i] = i
            self.incand[i] = 1
        self.ncand = self.n
        self.nnext = 0

    property steps:
        def __get__(self):
            return self.nsteps

    def drain(self):
        """The toggles kept since the last drain: (times, nodes)."""
        out = (self.ttime[:self.tcount].copy(), self.tnode[:self.tcount].copy())
        self.tcount = 0
        return out

    def set_input(self, int64_t i, bint on, bint weak, double level):
        cdef int64_t kk, idx
        cdef double before = self.used[i]
        self.inputs[i] = on
        self.weak[i] = weak
        if on:
            self.lvl_in[i] = level
        if on and self.s[i] and level != before:  # on already, at another rate: its targets told now
            for kk in range(self.ostart[i], self.ostart[i + 1]):
                if self.okind[kk] == TO_E:
                    idx = self.oidx[kk]
                    self.E[idx] += <int64_t> (self.ow[kk] * level + 0.5) - <int64_t> (self.ow[kk] * before + 0.5)
                    self._mark(idx)
            self.used[i] = level
        self._mark(i)
        self._mark_bound(i)

    cdef inline void _mark(self, int64_t i):
        if not self.incand[i]:
            self.incand[i] = 1
            self.cand[self.ncand] = i
            self.ncand += 1

    cdef inline void _mark_next(self, int64_t i):
        if not self.innext[i]:
            self.innext[i] = 1
            self.nxt[self.nnext] = i
            self.nnext += 1

    cdef inline void _mark_bound(self, int64_t i):
        cdef int64_t k, b
        for k in range(self.nbstart[i], self.nbstart[i + 1]):
            b = self.nblist[k]
            if not self.bdirty[b]:
                self.bdirty[b] = 1
                self.blist[self.nb] = b
                self.nb += 1

    cdef inline bint _fast(self, int64_t i):
        return self.s[i] and not (self.is_input[i] and self.inputs[i] and self.weak[i])

    cdef inline double _charge_at(self, int64_t e, double t):
        cdef double v
        if self.s[self.ssrc[e]]:
            v = self.q[e] + self.sval[e] * (t - self.tq[e])
            return v if v < self.charge_full else self.charge_full
        return self.q[e] * exp(-(t - self.tq[e]) / self.tau)

    cdef inline void _set(self, int64_t i, uint8_t v):
        if not self.hasnew[i]:
            self.hasnew[i] = 1
            self.changed[self.stamp] = i
            self.stamp += 1
        self.newv[i] = v

    cdef bint _group(self, int64_t g, int64_t theta):
        """A competition's group: a selector's winner holds while its input does; else the strongest item whose input
        held, the first of a tie; else what holds through its loop. Whether an input is still settling."""
        cdef int64_t j, i, first = -1, best = 0, a = self.gstart[g], b = self.gstart[g + 1], drive
        cdef bint holding = False, anyl = False, live, held, settling = False, v
        for j in range(a, b):
            i = self.gmem[j]
            drive = self.E[i]
            live = self.V[i] <= 0 and drive > theta and self.armed[i] >= self.settle_choice
            held = self.s[i] and self.V[i] <= 0 and self.loop[i] and drive > -theta
            if held and self.selector[i] and live:
                holding = True
            if live and (not anyl or drive > best):
                best, first, anyl = drive, j, True
        for j in range(a, b):
            i = self.gmem[j]
            drive = self.E[i]
            live = self.V[i] <= 0 and drive > theta and self.armed[i] >= self.settle_choice
            held = self.s[i] and self.V[i] <= 0 and self.loop[i] and drive > -theta
            if holding:
                v = held and self.selector[i] and live
            elif anyl:
                v = j == first
            else:
                v = held
            if v != self.s[i]:
                self._set(i, v)
        return settling

    cdef void _armed(self, int64_t i, bint setting):
        cdef int64_t a
        if setting:
            a = self.armed[i] + 1
            if a > self.settle_choice:
                a = self.settle_choice
        else:
            a = 0
        self.armed[i] = a
        if setting and a < self.settle_choice:
            self._mark_next(i)  # still settling: looked at again next step

    def run(self, double end, int64_t theta):
        """Steps of `dt` until `end`, jumping over what does not move. 0 when done, 1 when the toggles' buffer is full
        (drain it and call again)."""
        cdef int64_t k, i, c, e, j, g, b, idx, w, kk, before, p
        cdef uint8_t v, old, on, wr
        cdef bint moved, setting, gated, cleared, ok
        cdef double wake, t, x, lv
        while self.time < end - 1e-6:
            if self.tcount + self.n > self.cap:
                return 1
            # the rules, on the values of the step before
            self.stamp = 0
            moved = False
            for k in range(self.ncand):
                i = self.cand[k]
                c = self.code[i]
                if c == POP:
                    v = self.V[i] <= 0 and self.nsat[i] >= self.nclause[i] and self.E[i] > self.th[i]
                elif c == DECODED or c == AUX or c == ATLEAST:
                    v = self.E[i] > self.th[i]
                elif c == NEGATION:
                    v = self.V[i] <= 0 and self.E[i] > self.th[i] and self.s[self.tonic_of[i]]
                elif c == HOLD:
                    v = self.V[i] <= 0
                elif c == LATCH:
                    setting = self.E[i] > self.th[i]
                    before = self.armed[i]
                    self._armed(i, setting)
                    if self.armed[i] != before:
                        moved = True
                    v = (self.armed[i] >= self.settle or (self.s[i] and self.loop[i])) and self.V[i] <= 0
                elif c == INPUT:
                    v = self.inputs[i]
                elif c == DRIVEN:
                    v = self.inputs[i] or self.E[i] > self.th[i]
                elif c == GROUP:
                    setting = self.E[i] > self.th[i]
                    before = self.armed[i]
                    self._armed(i, setting)
                    if self.armed[i] != before:
                        moved = True
                    continue  # its group, once all its members' counters are up to date (below)
                else:  # PHASE: below
                    continue
                if v != self.s[i]:
                    self._set(i, v)
            for k in range(self.ncand):
                i = self.cand[k]
                c = self.code[i]
                if c == GROUP:
                    g = self.gid[i]
                    if self.gstamp[g] != self.nsteps + 1:
                        self.gstamp[g] = self.nsteps + 1
                        self._group(g, theta)
                elif c == PHASE:
                    p = self.pidx[i]
                    if self.V[i] > 0:
                        if self.s[i]:
                            self._set(i, 0)
                    elif self.s[i] and self.time - self.pstarted[p] >= self.pms[p] - 1e-6:
                        self._set(i, 0)
                        j = self.pnext[p]
                        if j >= 0 and self.V[j] <= 0:
                            self._set(j, 1)
                            self.pstarted[self.pidx[j]] = self.time
                    elif not self.s[i] and self.E[i] > self.th[i]:
                        self._set(i, 1)
                        self.pstarted[p] = self.time
            for k in range(self.ncand):
                self.incand[self.cand[k]] = 0
            self.ncand = 0
            # the clauses' changes of the step before
            for k in range(self.np0):
                idx = self.pc0[k]
                before = self.cnt[idx]
                self.cnt[idx] += self.pd0[k]
                j = self.cowner[idx]
                if before < 1 <= self.cnt[idx]:
                    self.nsat[j] += 1
                elif self.cnt[idx] < 1 <= before:
                    self.nsat[j] -= 1
                self._mark_next(j)
            if self.np0:
                moved = True
            self.np0 = 0
            # the changes: kept, and carried to what each node drives
            for k in range(self.stamp):
                i = self.changed[k]
                self.hasnew[i] = 0
                v = self.newv[i]
                if v == self.s[i]:
                    continue
                moved = True
                # its slow synapses: charged up to now with the value they had
                for kk in range(self.sostart[i], self.sostart[i + 1]):
                    e = self.solist[kk]
                    self.q[e] = self._charge_at(e, self.time)
                    self.tq[e] = self.time
                self.s[i] = v
                self.tt[self.tcount] = self.time
                self.tn[self.tcount] = i
                self.tcount += 1
                w = 1 if v else -1
                if v:
                    if self.is_input[i] and self.inputs[i]:
                        lv = self.lvl_in[i]
                    elif self.gate_src[i] >= 0 and self.s[self.gate_src[i]]:
                        lv = self.used[self.gate_src[i]]
                        if lv < 1.0:
                            lv = 1.0
                    else:
                        lv = 1.0
                    self.used[i] = lv
                else:
                    lv = self.used[i]
                for kk in range(self.ostart[i], self.ostart[i + 1]):
                    idx = self.oidx[kk]
                    if self.okind[kk] == TO_E:
                        self.E[idx] += w * <int64_t> (self.ow[kk] * lv + 0.5)
                        self._mark_next(idx)
                    elif self.okind[kk] == TO_V:
                        self.V[idx] += w
                        self._mark_next(idx)
                    else:
                        self.pc1[self.np1] = idx
                        self.pd1[self.np1] = w * self.ow[kk]
                        self.np1 += 1
                for kk in range(self.sostart[i], self.sostart[i + 1]):
                    e = self.solist[kk]
                    if v:
                        self.charging[e] = 1
                    else:
                        self.charging[e] = 0
                        if self.charged[e]:
                            self.charged[e] = 0
                            if self.uses_ex[self.stgt[e]]:
                                self.E[self.stgt[e]] -= self.sadd[e]
                            self._mark_next(self.stgt[e])
                self._mark_bound(i)
                if self.code[i] == PHASE and v:
                    self._mark_next(i)
            # the bound synapses whose ends moved: written while the three fire fast, put back while a clear fires
            for k in range(self.nb):
                b = self.blist[k]
                self.bdirty[b] = 0
                cleared = False
                for kk in range(self.bcstart[b], self.bcstart[b + 1]):
                    if self.s[self.bclist[kk]]:
                        cleared = True
                gated = False
                for kk in range(self.bgstart[b], self.bgstart[b + 1]):
                    if self._fast(self.bglist[kk]):
                        gated = True
                wr = (self.written[b] and not cleared) or (gated and self._fast(self.bsrc[b]) and self._fast(self.btgt[b]))
                self.written[b] = wr
                on = wr and self.s[self.bsrc[b]]
                if on != self.bon[b]:
                    self.bon[b] = on
                    moved = True
                    if self.uses_ex[self.btgt[b]]:
                        self.E[self.btgt[b]] += self.bval[b] if on else -self.bval[b]
                    self._mark_next(self.btgt[b])
            self.nb = 0
            self.pc0, self.pc1 = self.pc1, self.pc0
            self.pd0, self.pd1 = self.pd1, self.pd0
            self.np0, self.np1 = self.np1, 0
            if self.np0:
                moved = True
            # the slow synapses charged by the end of this step
            t = self.time + self.dt
            for e in range(self.ssrc.shape[0]):
                if self.charging[e] and not self.charged[e] and self._charge_at(e, t) >= self.charge_full - 1e-9:
                    self.charged[e] = 1
                    self.charging[e] = 0
                    moved = True
                    if self.uses_ex[self.stgt[e]]:
                        self.E[self.stgt[e]] += self.sadd[e]
                    self._mark_next(self.stgt[e])
            # the phases on stay looked at
            for k in range(self.nnext):
                self.innext[self.nxt[k]] = 0
            for k in range(self.nnext):
                self._mark(self.nxt[k])
            self.nnext = 0
            for p in range(self.pnode.shape[0]):
                if self.s[self.pnode[p]]:
                    self._mark(self.pnode[p])
            self.nsteps += 1
            self.time += self.dt
            if not moved:  # a fixed point: on to the next event, a phase's end or a timer's
                wake = end
                for e in range(self.ssrc.shape[0]):
                    if self.charging[e] and not self.charged[e]:
                        x = self.tq[e] + (self.charge_full - self.q[e]) / self.sval[e] - self.dt
                        if x < wake:
                            wake = x
                for k in range(self.ncand):
                    i = self.cand[k]
                    if self.code[i] == PHASE and self.s[i]:
                        x = self.pstarted[self.pidx[i]] + self.pms[self.pidx[i]]
                        if x < wake:
                            wake = x
                x = ceil((wake - 1e-6) / self.dt) * self.dt
                if x > self.time:
                    self.time = x if x < end else end
        return 0
