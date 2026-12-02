# Experiment L60: pointers instead of wires (`l60_lif_pointers.py`)

The links of L53 to L59 are wired. Each ordered pair of modules and each relation has a latch, a setter and a
handover gate, so their cost grows as K² × R.

Here each module holds, per relation, the identity of the next module as a code of B = log₂K bits. A step reads the
current module's pointer onto an address bus, and the module whose identity matches the address is reached. This is
binding by indirection (Kriete et al. 2013), and its cost grows as K × R × log K.

## The circuit

L54's recruitment, modules, agent and answer, L55's current token and token step, with its links replaced:

- **Identity.** Module k's bits are fixed (bit b is k >> b & 1). While the module is recruited, it drives a write bus
  (`wbus_b_v`) with its bits.
- **The pointer.** `ptr_j_r_b_v` is a pair of holding latches per bit and value.
  - It is set by `set_j_r` (the relation's cue relayed while `last_j`, vetoed by `rec_j`), relayed while the bit is on
    the write bus. So the module written last gets a pointer to the one written now.
  - A bit's two values compete (30 mV each way).
- **Last.** L54's `last_j`, dropped when another module is recruited (`leave_j`, driven by every other recruitment).
- **The read.** `ar_r_j` (L54's ask relayed while module j is matched) is relayed while `ptr_j_r_b_v` holds, onto an
  address bus (`abus_b_v`).
- **The address.** Module k is reached (`res_in_k`) when each of its bits is on the address bus. The other value of
  each bit vetoes it, so a module that differs by one bit is not reached.

**Fixes found while tuning:**
- *Leaks into every pointer.* With the write bus (260 Hz) as the source, every module's pointer gates leaked, and
  their holding latches took the leak. The setter of the module written last is now the source, and the bus only
  gives the permission.
- *A pointer to itself.* A module's own recruitment, with the cue on, wrote a pointer to itself. `rec_j` now vetoes
  `set_j_r`.
- *Both values of a bit.* The next recruitment's bits leaked into the pointer just written and set the other value
  too, which then vetoed every module at the read. The two values of a bit now compete.

## Conditions

| Condition | What changes |
|---|---|
| pointers | as above |
| no veto | the address checked by excitation alone, with no veto by a mismatching bit: the lesion of the address |
| wires | L55's token step, its wired links (the reference) |

## Questions and measures

L55's: the path X r1 A r2 B r3 A r2 C, on L50's clock. The measures are the questions of one, two, three and four
steps answered right, and the questions answered wrong. Settings were tuned on 8 tuning seeds, in three rounds, and
are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L60_GPU=8`, 4 min 39 s for the three conditions on an RTX 4070), with
standard errors over seeds (`results/l60_lif_pointers_gpu.txt`):

| Condition | One | Two | Three | Four | Wrong |
|---|---:|---:|---:|---:|---:|
| pointers | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.98 ± 0.02 | 0.00 ± 0.00 |
| no veto | 0.97 ± 0.01 | 0.05 ± 0.02 | 0.62 ± 0.06 | 0.17 ± 0.04 | 0.33 ± 0.02 |
| wires | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.97 ± 0.02 | 0.00 ± 0.00 |

**Pointers.** They hold L55's path as surely as the wires, both visits of A included (four steps 0.98 against 0.97).

**No veto.** Without the veto by a mismatching bit, the address reaches modules that share some of its bits, and a
third of the answers are wrong (0.33). Questions of one and three steps mostly survive, because they end at an A
whose module shares bits with the right one.

## The cost

**At K = 8 modules and R = 2 relations**, counted from the circuits:
- the wired links take 21,280 neurons (latches, setters, labels and handover gates with their holds);
- the pointers take 13,360 (pointer latches, their write and read gates, setters, the two buses);
- the rest of the circuit is the same in both, about 13,500.

**Per unit of growth:**
- the links cost about 380 neurons per ordered pair of modules (with two relations);
- the pointers cost about 560 per module and bit (with two relations).

**What that gives:**

| | K = 8 | K = 16 | K = 64 |
|---|---:|---:|---:|
| wires (380 × K(K−1)) | 21k | 91k | 1.5M |
| pointers (560 × K × log₂K) | 13k | 36k | 215k |

These larger circuits are counted, not built.


**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l60_lif_pointers_brian2_check.txt`, 26 min on
Brian2 for 16 runs): the gain of pointers over no veto, paired by seed, at four steps +0.792 ± 0.125 on both, at two +0.958 against +1.000 (difference −0.042 ± 0.042).

## Limits

- **A module's identity is a fixed binary code**, wired into its connections to the buses: a code of log₂K bits needs
  K to be known in advance.
- **The buses are shared.** One pointer is read at a time; two steps at once would mix their addresses.
- **The step runs on L50's clock**, not on L56's loop.
- **The objects in the modules are still localist** (a population per object per module); L61 puts distributed codes
  there.
- **Not checked on Brian2.**
- **Functional markers only** (§9.3, §9.4).

## Then

L61: distributed codes for objects, identities and relations in a shared space of fixed size, so that a module's size
no longer depends on the number of objects.
