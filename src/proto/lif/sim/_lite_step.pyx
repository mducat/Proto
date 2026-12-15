# cython: boundscheck=False, wraparound=False, cdivision=True, language_level=3
"""The rules of `lite.LiteCopy._step` that look at one population only, in one pass (`lite.py` keeps the same
rules in NumPy, the reference: `tests/test_lite.py` checks that both give the same toggles)."""

from libc.stdint cimport int8_t, int64_t, uint8_t

# a population's rule (`LiteNet.code`)
DEF POP = 0
DEF DECODED = 1
DEF NEGATION = 2
DEF HOLD = 3
DEF AUX = 4
DEF LATCH = 5
DEF ATLEAST = 6
DEF INPUT = 7
DEF OTHER = 8   # a group's member or a ring's phase: left as it is, NumPy's


def rules(const int8_t[:] code, const int64_t[:] ex, const int64_t[:] selfs, const int64_t[:] ia,
          const int64_t[:] io, const int64_t[:] ir, const int64_t[:] lane, const int64_t[:] alone,
          const int64_t[:] atleast, const uint8_t[:] held, const uint8_t[:] loop, const int64_t[:] tonic_of,
          const uint8_t[:] s, const uint8_t[:] inputs, int64_t[:] armed, uint8_t[:] new,
          int64_t theta, double kappa, int64_t settle, int64_t settle_choice, int64_t scale):
    """`new` for every population but a group's or a ring's, and `armed` for all. Whether `armed` changed."""
    cdef Py_ssize_t i, n = code.shape[0]
    cdef int64_t e, drive, a, before
    cdef bint changed = False, setting
    cdef int8_t c
    for i in range(n):
        e = ex[i]
        setting = e - io[i] > theta
        before = armed[i]
        if setting:
            a = before + 1
            if a > settle_choice:
                a = settle_choice
        else:
            a = 0
        if a != before:
            armed[i] = a
            changed = True
        c = code[i]
        if c == POP:
            drive = e + selfs[i] * s[i] + (<int64_t> held[i]) * 1000000000
            new[i] = ir[i] <= 0 and drive - io[i] >= 0 and drive > theta
        elif c == DECODED:
            new[i] = e - kappa * ia[i] > theta
        elif c == NEGATION:
            new[i] = ir[i] <= 0 and setting and s[tonic_of[i]]
        elif c == HOLD:
            new[i] = ia[i] <= 0
        elif c == AUX:
            new[i] = e + selfs[i] > 0
        elif c == LATCH:
            new[i] = (a >= settle or (s[i] and loop[i])) and not ir[i] > 0
        elif c == ATLEAST:
            new[i] = lane[i] >= atleast[i] * scale or alone[i] > 0
        elif c == INPUT:
            new[i] = inputs[i]
    return changed


def levels(const uint8_t[:] new, const uint8_t[:] inputs, const uint8_t[:] is_input, const double[:] input_rate,
           const uint8_t[:] driven, const int64_t[:] relay, const int64_t[:] gate_src, double ref_rate,
           double write_hz, double[:] level, uint8_t[:] fast, double[:] scratch):
    """Each population's weight on its targets (`level`) and whether it fires fast enough to write (`fast`)."""
    cdef Py_ssize_t i, k, n = new.shape[0], r = relay.shape[0]
    cdef double v
    for i in range(n):
        if is_input[i]:
            level[i] = input_rate[i] / ref_rate if new[i] else 0.0
            fast[i] = new[i] and not (inputs[i] and input_rate[i] < write_hz)
            if driven[i] and new[i] and not inputs[i]:
                level[i] = 1.0
        else:
            level[i] = 1.0 if new[i] else 0.0
            fast[i] = new[i]
    for k in range(r):  # a gate open: its source's rate, a population's at least (read before any is set)
        i = relay[k]
        if new[i]:
            v = level[gate_src[i]]
            scratch[k] = v if v > 1.0 else 1.0
    for k in range(r):
        i = relay[k]
        if new[i]:
            level[i] = scratch[k]


def bound(const uint8_t[:] new, const uint8_t[:] fast, uint8_t[:] written, uint8_t[:] bound_on,
          const int64_t[:] src, const int64_t[:] tgt, const int64_t[:] val, const int64_t[:] gate_of,
          const int64_t[:] gate_pop, const int64_t[:] clear_of, const int64_t[:] clear_pop, int64_t[:] ex,
          uint8_t[:] cleared, uint8_t[:] gated):
    """The synapses written by a third signal: written, cleared, and what they add to `ex`. Whether one changed."""
    cdef Py_ssize_t b, k, B = src.shape[0]
    cdef bint moved = False
    cdef uint8_t w, on
    for b in range(B):
        cleared[b] = 0
        gated[b] = 0
    for k in range(clear_of.shape[0]):
        if new[clear_pop[k]]:
            cleared[clear_of[k]] = 1
    for k in range(gate_of.shape[0]):
        if fast[gate_pop[k]]:
            gated[gate_of[k]] = 1
    for b in range(B):
        w = (written[b] and not cleared[b]) or (gated[b] and fast[src[b]] and fast[tgt[b]])
        written[b] = w
        on = w and new[src[b]]
        if on != bound_on[b]:
            if on:
                ex[tgt[b]] += val[b]
            else:
                ex[tgt[b]] -= val[b]
            bound_on[b] = on
            moved = True
    return moved


def groups(const int64_t[:] members, const int64_t[:] starts, const int64_t[:] ex, const int64_t[:] io,
           const int64_t[:] ir, const int64_t[:] armed, const uint8_t[:] s, const uint8_t[:] loop,
           const uint8_t[:] selector, uint8_t[:] new, int64_t theta, int64_t settle_choice):
    """Each competition's group (`members` from `starts[k]` to the next): a selector's winner holds while its input
    does; else the strongest item whose input held, the first of a tie; else what holds through its loop."""
    cdef Py_ssize_t k, j, i, a, b, G = starts.shape[0], M = members.shape[0], first
    cdef int64_t drive, best
    cdef bint holding, anyl, live, held
    for k in range(G):
        a = starts[k]
        b = starts[k + 1] if k + 1 < G else M
        holding, anyl, first, best = False, False, -1, 0
        for j in range(a, b):
            i = members[j]
            drive = ex[i] - io[i]
            live = ir[i] <= 0 and drive > theta and armed[i] >= settle_choice
            held = s[i] and ir[i] <= 0 and loop[i] and drive > -theta
            if held and selector[i] and live:
                holding = True
            if live and (not anyl or drive > best):
                best, first, anyl = drive, j, True
        for j in range(a, b):
            i = members[j]
            drive = ex[i] - io[i]
            live = ir[i] <= 0 and drive > theta and armed[i] >= settle_choice
            held = s[i] and ir[i] <= 0 and loop[i] and drive > -theta
            if holding:
                new[i] = held and selector[i] and live
            elif anyl:
                new[i] = j == first
            else:
                new[i] = held
