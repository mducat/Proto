"""The spiking core: assemblies of LIF neurons under one shared inhibitory population (essay §2, §3, §5.1).

A concept is an assembly of excitatory neurons joined by strong recurrent synapses. An assembly that
is driven past a point sustains itself, which is ignition, and the shared inhibition lets one
assembly win. Adaptation makes a sustained state end. Nothing here computes coherence or decides
what is held: `states` reads that from the spikes afterwards, as an observer.

Brian2 runs the network. All randomness goes through `brian2.seed`, set from the seed given here.
Every object has a fixed name, because Brian2 orders the objects of a network by name, and automatic
names depend on how many networks came before, which changed the order the noise was drawn in.
"""

import os
import sys
from dataclasses import dataclass

import brian2 as b2
import numpy as np

from .circuit import Circuit, build, describe, namespace
from .config import LIFConfig

def _compiler_works() -> bool:
    """Whether Cython can compile here. On Windows, MSVC's environment must load: from some shells
    (Git Bash) vcvarsall gives back nothing, and Brian2's "auto" would then fail on new code instead
    of falling back."""
    if sys.platform != "win32":
        return True
    # vcvarsall calls vswhere, which is not on the PATH. In a process with no window (every job of `proto.jobs`) its
    # complaint lands in the UTF-16 list of variables and shifts it by a byte: no compiler was found, with no word said.
    installer = os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft Visual Studio", "Installer")
    if os.path.isdir(installer) and installer not in os.environ.get("PATH", ""):
        os.environ["PATH"] = installer + os.pathsep + os.environ.get("PATH", "")
    try:
        from setuptools._distutils.compilers.C import msvc
        return bool(msvc._get_vc_env("x86_amd64"))
    except Exception:
        return False


# Cython where a C++ compiler works (about 1.7 times faster), NumPy otherwise. Results are the same
# either way up to floating-point rounding, which over a long run can change individual spikes.
b2.prefs.codegen.target = "cython" if _compiler_works() else "numpy"
b2.prefs.logging.console_log_level = "WARNING"

@dataclass(frozen=True)
class Stimulus:
    concept: int
    strength: float  # mV of steady drive to every neuron of the assembly


@dataclass(frozen=True)
class State:
    """An interval during which a set of assemblies was active, read from the spikes."""

    onset: float  # ms
    offset: float
    concepts: tuple[int, ...]


class LIFCore:
    """One network, or several independent copies of it run side by side (`replicas`).

    Replicas share nothing: no synapse joins two of them, and each draws its own noise. They receive
    the same inputs, which is what experiments that train many agents on one schedule need, and one
    network of many copies runs much faster than many networks, since most of a step's time is a cost
    per object, not per neuron. Methods that read activity take the replica to read.
    """

    def __init__(self, config: LIFConfig, seed: int = 0, replicas: int = 1, circuit: Circuit | None = None):
        """`circuit` replaces the one the configuration describes, for a lesion (`Circuit.without`)."""
        self.config = c = config
        self.replicas = replicas
        b2.seed(seed)
        b2.defaultclock.dt = c.dt * b2.ms
        self.namespace = namespace(c)
        objects, labels = build(circuit or describe(c), c, replicas, self.namespace)
        self.__dict__.update(objects)  # exc, inh, links, associations, spikes... by their names in the circuit
        self._concept, self._replica = labels["exc"]
        if "ends" in labels:
            self._end_concept, self._end_replica = labels["ends"]
        if "goal_units" in labels:
            self._goal, self._goal_replica = labels["goal_units"]
        if "need_units" in labels:
            self._need, self._need_replica = labels["need_units"]
        self.drive = np.zeros(c.concepts)  # the steady drive of the last run, to find inputs that start
        self.network = b2.Network(*objects.values())

    @property
    def t(self) -> float:
        return float(self.network.t / b2.ms)

    def run(self, duration: float, stimuli: tuple[Stimulus, ...] = ()) -> None:
        """Run for some ms with a steady drive to the stimulated assemblies."""
        c = self.config
        drive = np.zeros(c.concepts)
        for stimulus in stimuli:
            drive[stimulus.concept] += stimulus.strength
        # Afferents answer the onset of an input more than its steady part. At onset they excite their
        # assembly and, through interneurons of their own (not the shared population, which a held
        # state keeps saturated), inhibit every assembly: feedforward inhibition. The held state
        # loses its footing while the new input's assembly has a head start.
        rise = np.clip(drive - self.drive, 0, None)
        if rise.max() > 0:
            self.exc.ff += c.onset_inhibition * rise.max() / 25.0 * b2.mV
            self.exc.onset += c.onset_excitation * rise[self._concept] / 25.0 * b2.mV
        self.drive = drive
        # Arousal is a uniform background drive, like a neuromodulatory tone: it reaches every assembly
        # and has no onset.
        self.exc.drive = (drive[self._concept] + c.arousal) * b2.mV
        self.network.run(duration * b2.ms, namespace=self.namespace)

    def set_learning(self, on: bool) -> None:
        """Turn plasticity between assemblies (links and associations) on or off. A placeholder for the
        plasticity selector still to come."""
        self.links.learning = 1.0 if on else 0.0
        if self.config.association_max:
            self.associations.learning = 1.0 if on else 0.0

    def set_link_gain(self, gain: float) -> None:
        """Scale what links transmit, without changing what they learn. A hand switch, like the rate
        model's `Mesh.recalling`: an agent turns links up only while a plan unrolls, standing for a
        neuromodulator (acetylcholine is the usual candidate) that no part of the network sets yet."""
        self.links.gain = gain

    def association(self, first: int, second: int, replica: int = 0) -> float:
        """Mean weight of the associations from one assembly's core to another's, in mV."""
        pre, post = np.asarray(self.associations.i), np.asarray(self.associations.j)
        chosen = (self._concept[pre] == first) & (self._concept[post] == second) & (self._replica[post] == replica)
        return float(np.asarray(self.associations.w / b2.mV)[chosen].mean())

    def link_strength(self, first: int, second: int, replica: int = 0) -> float:
        """Mean weight of the links from one assembly to another, in mV."""
        source = self._end_concept if self.config.per_end else self._concept
        post_index = np.asarray(self.links.j)
        pre, post = source[np.asarray(self.links.i)], self._concept[post_index]
        chosen = (pre == first) & (post == second) & (self._replica[post_index] == replica)
        return float(np.asarray(self.links.w / b2.mV)[chosen].mean())

    def link_matrix(self, replica: int = 0) -> np.ndarray:
        """Mean weight of the links between each pair of assemblies, in mV."""
        n = self.config.concepts
        source = self._end_concept if self.config.per_end else self._concept
        post = np.asarray(self.links.j)
        keep = self._replica[post] == replica
        pair = source[np.asarray(self.links.i)[keep]] * n + self._concept[post[keep]]
        count = np.bincount(pair, minlength=n * n)
        total = np.bincount(pair, weights=np.asarray(self.links.w / b2.mV)[keep], minlength=n * n)
        return (total / np.maximum(count, 1)).reshape(n, n)

    def association_matrix(self, replica: int = 0) -> np.ndarray:
        """Mean weight of the associations between each pair of assemblies, in mV."""
        n = self.config.concepts
        post = np.asarray(self.associations.j)
        keep = self._replica[post] == replica
        pair = self._concept[np.asarray(self.associations.i)[keep]] * n + self._concept[post[keep]]
        count = np.bincount(pair, minlength=n * n)
        total = np.bincount(pair, weights=np.asarray(self.associations.w / b2.mV)[keep], minlength=n * n)
        return (total / np.maximum(count, 1)).reshape(n, n)

    def scale_link(self, first: int, second: int, factor: float) -> None:
        """Multiply the links from one assembly to another."""
        source = self._end_concept if self.config.per_end else self._concept
        chosen = (source[np.asarray(self.links.i)] == first) & (self._concept[np.asarray(self.links.j)] == second)
        weights = np.asarray(self.links.w)
        weights[chosen] *= factor
        self.links.w = weights * b2.volt

    def scale_association(self, first: int, second: int, factor: float) -> None:
        """Multiply the associations from one assembly's core to another's, both ways."""
        pre, post = self._concept[np.asarray(self.associations.i)], self._concept[np.asarray(self.associations.j)]
        chosen = ((pre == first) & (post == second)) | ((pre == second) & (post == first))
        weights = np.asarray(self.associations.w)
        weights[chosen] *= factor
        self.associations.w = weights * b2.volt

    def set_inhibitory_weight(self, concept: int, weight: float) -> None:
        """How strongly the shared inhibition reaches an assembly: its trust, inverted (§3)."""
        self.exc.inh_weight[self._concept == concept] = weight

    def rates(self, start: float = 0.0, end: float | None = None, replica: int = 0) -> tuple[np.ndarray, np.ndarray]:
        """Smoothed rate of each assembly in Hz, in bins of `rate_bin` ms. Returns bin starts and rates."""
        c = self.config
        end = self.t if end is None else end
        edges = np.arange(start, end + c.rate_bin / 2, c.rate_bin)
        index = np.asarray(self.spikes.i)
        mine = self._replica[index] == replica
        times = np.asarray(self.spikes.t / b2.ms)[mine]
        concept = self._concept[index[mine]]
        counts = np.stack([np.histogram(times[concept == k], edges)[0] for k in range(c.concepts)])
        rates = counts / (c.per_concept * c.rate_bin / 1000.0)
        width = max(1, int(round(c.rate_smooth / c.rate_bin)))
        kernel = np.ones(width) / width
        smooth = np.stack([np.convolve(r, kernel, mode="same") for r in rates])
        return edges[:-1], smooth

    def set_needs(self, needs) -> None:
        """Drive each need's units in proportion to the need, 0 to 1 (L16): an input from the body."""
        c = self.config
        self.need_units.drive = (c.need_bias + c.need_gain * np.asarray(needs, dtype=float)[self._need]) * b2.mV

    def gate_rate(self, start: float, end: float, replica: int = 0) -> float:
        """Mean rate over an interval of the gate's most active group, in Hz (one group if it is "summed")."""
        c = self.config
        groups = c.needs if c.gate == "per_need" else 1
        index, times = np.asarray(self.gate_spikes.i), np.asarray(self.gate_spikes.t / b2.ms)
        inside = (times >= start) & (times < end) & (index // (groups * c.per_gate) == replica)
        counts = np.bincount(index[inside] // c.per_gate % groups, minlength=groups)
        return counts.max() / (c.per_gate * (end - start) / 1000.0)

    def voices(self, start: float, end: float, replica: int = 0) -> np.ndarray:
        """Mean rate of each goal's units over an interval, in Hz, in the order of `config.goals`."""
        c = self.config
        index = np.asarray(self.goal_spikes.i)
        times = np.asarray(self.goal_spikes.t / b2.ms)
        inside = (times >= start) & (times < end) & (self._goal_replica[index] == replica)
        counts = np.bincount(self._goal[index[inside]], minlength=len(c.goals))
        return counts / (c.per_goal * (end - start) / 1000.0)

    def voice_trace(self, start: float, end: float, replica: int = 0) -> tuple[np.ndarray, np.ndarray]:
        """Smoothed rate of each goal in Hz, in bins of `rate_bin` ms, as `rates` does for assemblies."""
        c = self.config
        edges = np.arange(start, end + c.rate_bin / 2, c.rate_bin)
        index = np.asarray(self.goal_spikes.i)
        mine = self._goal_replica[index] == replica
        times = np.asarray(self.goal_spikes.t / b2.ms)[mine]
        goal = self._goal[index[mine]]
        counts = np.stack([np.histogram(times[goal == g], edges)[0] for g in range(len(c.goals))])
        rates = counts / (c.per_goal * c.rate_bin / 1000.0)
        width = max(1, int(round(c.rate_smooth / c.rate_bin)))
        kernel = np.ones(width) / width
        return edges[:-1], np.stack([np.convolve(r, kernel, mode="same") for r in rates])

    def end_rates(self, start: float, end: float, replica: int = 0) -> np.ndarray:
        """Mean rate of each assembly's end cells over an interval, in Hz."""
        c = self.config
        index = np.asarray(self.end_spikes.i)
        times = np.asarray(self.end_spikes.t / b2.ms)
        concept = self._end_concept[index]
        inside = (times >= start) & (times < end) & (self._end_replica[index] == replica)
        counts = np.bincount(concept[inside], minlength=c.concepts)
        return counts / (c.per_end * (end - start) / 1000.0)

    def states(self, start: float = 0.0, end: float | None = None, replica: int = 0) -> list[State]:
        """Intervals during which the same set of assemblies stayed active for at least `min_state` ms."""
        c = self.config
        bins, rates = self.rates(start, end, replica)
        active = rates >= c.active_rate
        found: list[State] = []
        current, since = (), None
        for index, column in enumerate(active.T):
            concepts = tuple(int(k) for k in np.flatnonzero(column))
            if concepts != current:
                if current and bins[index] - since >= c.min_state:
                    found.append(State(since, float(bins[index]), current))
                current, since = concepts, float(bins[index])
        if current and since is not None and (end or self.t) - since >= c.min_state:
            found.append(State(since, float(bins[-1] + c.rate_bin), current))
        return found
