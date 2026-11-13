"""The mesh: units holding latent patterns, joined by links (essay §2).

This is a rate model, so of the "frequency and amplitude coupling" in §2 only
amplitude is represented. Spiking and oscillation belong to the LIF prototype.
"""

import numpy as np

from ..config import Config


def normalize(x: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(x)
    return x / norm if norm > 0 else x


class Mesh:
    def __init__(self, config: Config, rng: np.random.Generator):
        self.config = config
        self.rng = rng
        self.n_units = 0
        self.recalling = True  # False: successor links drive no one, as while perceiving a world
        self.perceiving = False  # an input this step (set by the system)
        self._patterns = np.zeros((config.capacity, config.dim))
        self._links = np.zeros((config.capacity, config.capacity))
        self._successors = np.zeros((config.capacity, config.capacity))
        self._activation = np.zeros(config.capacity)
        self._adaptation = np.zeros(config.capacity)
        self.groups: list[np.ndarray] = []  # units allocated together, in order
        self.parent: dict[int, int] = {}  # group -> the group it specialised from
        self._candidates: dict[int, list[list]] = {}  # group -> [sum of residuals, count, presentations then]
        self._presentations: dict[int, int] = {}  # group -> presentations it matched best
        self.part_of: dict[int, int] = {}  # group -> the whole it was partitioned from
        self.concepts: set[int] = set()  # groups imprinted through the identity pathway (§9.7)
        self.group_area: dict[int, int] = {}  # group -> its area of input, when not the first (§9.7)
        self.nodes: dict[int, int] = {}
        self.recall: dict[int, int] = {}  # concept group -> its recall group (§9.7, `recall_area`)  # group -> step it was made, for conjunction nodes (no pattern)
        self._fresh = True  # the next input starts a presentation

    # The public views cover allocated units only, so an empty mesh is size 0.
    @property
    def patterns(self) -> np.ndarray:
        return self._patterns[: self.n_units]

    @property
    def links(self) -> np.ndarray:
        return self._links[: self.n_units, : self.n_units]

    @property
    def successors(self) -> np.ndarray:
        """Directed links: entry [i, j] says how much unit i leads to unit j."""
        return self._successors[: self.n_units, : self.n_units]

    @property
    def activation(self) -> np.ndarray:
        return self._activation[: self.n_units]

    @property
    def adaptation(self) -> np.ndarray:
        return self._adaptation[: self.n_units]

    def imprint(self, stimulus: np.ndarray, restricted: bool = False) -> np.ndarray:
        """Let a stimulus shape the mesh, and return the units that hold it.

        Units that match drift toward the stimulus. If none match, new replicas
        are allocated. When the mesh is full, an unmatched stimulus is dropped.
        A view restricted by attention is partitioned under `allocation="specialise"`.
        """
        x = normalize(stimulus)
        if self.config.allocation == "specialise":
            return self._partition(x) if restricted else self._specialise(x)
        if self.config.allocation != "threshold":
            raise ValueError(f"unknown allocation: {self.config.allocation}")
        matched = np.flatnonzero(self.patterns @ x >= self.config.novelty_threshold)
        if matched.size == 0:
            return self._allocate(x)
        moved = self.patterns[matched] + self.config.pattern_lr * x
        self._patterns[matched] = moved / np.linalg.norm(moved, axis=1, keepdims=True)
        return matched

    def presentation_over(self) -> None:
        """No input this step: the next input is a new presentation."""
        self._fresh = True

    def group_pattern(self, group: int) -> np.ndarray:
        return normalize(self.patterns[self.groups[group]].mean(axis=0))

    def _specialise(self, x: np.ndarray) -> np.ndarray:
        """Match before allocating, and turn a persistent residual into a subcategory (§2, C12).

        The input is matched against each group's pattern. With no group within the novelty threshold, a
        new one is allocated. Otherwise only the best group drifts toward the input, and, once per
        presentation, the residual against it counts toward the candidate residual it resembles, or
        starts a new one. A candidate seen in `persistent_after` presentations becomes a group of its own,
        at the parent's pattern plus the candidate's mean residual, unless it was seen in nearly all the
        group's presentations since it started (`bias_share`): then it is the group's own error, and the
        group moves by it instead.
        """
        c = self.config
        fresh, self._fresh = self._fresh, False
        if not self.groups:
            return self._allocate(x)
        similarity = np.array([self.group_pattern(g) @ x for g in range(len(self.groups))])
        best = int(similarity.argmax())
        if similarity[best] < c.novelty_threshold:
            return self._allocate(x)
        units = self.groups[best]
        if fresh:
            self._presentations[best] = self._presentations.get(best, 0) + 1
            pattern = self.group_pattern(best)
            residual = x - (x @ pattern) * pattern
            if np.linalg.norm(residual) >= c.residual_min:
                child = self._count_residual(best, residual)
                if child is not None:
                    return child
        moved = self.patterns[units] + c.pattern_lr * x
        self._patterns[units] = moved / np.linalg.norm(moved, axis=1, keepdims=True)
        return units

    def _partition(self, x: np.ndarray) -> np.ndarray:
        """A view restricted to one region: match a part, or count the residual against a whole (§2, C12).

        A group within the novelty threshold is the part itself: it drifts. A group only within
        `view_threshold` is a whole the view belongs to: it doesn't drift (the view isn't the whole), and
        the view, counted once per presentation, joins the candidate view it resembles. A candidate seen in
        `persistent_after` presentations becomes a part, at the mean of its views, recorded as part of that
        whole. With no group within `view_threshold`, a new one is allocated.
        """
        c = self.config
        fresh, self._fresh = self._fresh, False
        if not self.groups:
            return self._allocate(x)
        similarity = np.array([self.group_pattern(g) @ x for g in range(len(self.groups))])
        if not c.reuse_parts:  # only the parts of the whole the view belongs to can match it
            wholes = [g for g in range(len(self.groups)) if g not in self.part_of]
            whole = max(wholes, key=lambda g: similarity[g])
            others = [g for g, parent in self.part_of.items() if parent != whole]
            similarity[others] = -1.0
        best = int(similarity.argmax())
        if similarity[best] >= c.novelty_threshold:
            units = self.groups[best]
            moved = self.patterns[units] + c.pattern_lr * x
            self._patterns[units] = moved / np.linalg.norm(moved, axis=1, keepdims=True)
            return units
        if similarity[best] < c.view_threshold:
            return self._allocate(x)
        if not fresh:
            return self.groups[best]
        candidates = self._candidates.setdefault(-1 - best, [])  # views of this whole's parts
        fits = [normalize(cand[0]) @ x for cand in candidates]
        if fits and max(fits) >= c.novelty_threshold:
            candidate = candidates[int(np.argmax(fits))]
            candidate[0] = candidate[0] + x
            candidate[1] += 1
        else:
            if len(candidates) >= c.candidates:
                del candidates[min(range(len(candidates)), key=lambda i: candidates[i][1])]
            candidate = [x.copy(), 1, 0]
            candidates.append(candidate)
        if candidate[1] < c.persistent_after or self.n_units + c.replication > c.capacity:
            return self.groups[best]
        del candidates[next(i for i, cand in enumerate(candidates) if cand is candidate)]
        units = self._allocate(normalize(candidate[0]))
        self.part_of[len(self.groups) - 1] = best
        return units

    def _count_residual(self, group: int, residual: np.ndarray) -> np.ndarray | None:
        c = self.config
        candidates = self._candidates.setdefault(group, [])
        direction = normalize(residual)
        fits = [normalize(candidate[0]) @ direction for candidate in candidates]
        if fits and max(fits) >= c.persistence:
            candidate = candidates[int(np.argmax(fits))]
            candidate[0] = candidate[0] + residual
            candidate[1] += 1
        else:
            if len(candidates) >= c.candidates:
                del candidates[min(range(len(candidates)), key=lambda i: candidates[i][1])]
            candidate = [residual.copy(), 1, self._presentations[group]]
            candidates.append(candidate)
        if candidate[1] < c.persistent_after:
            return None
        del candidates[next(i for i, cand in enumerate(candidates) if cand is candidate)]
        share = candidate[1] / (self._presentations[group] - candidate[2] + 1)
        units = self.groups[group]
        if share >= c.bias_share:  # the group's own error: move it
            moved = self.patterns[units] + candidate[0] / candidate[1]
            self._patterns[units] = moved / np.linalg.norm(moved, axis=1, keepdims=True)
            return None
        if self.n_units + c.replication > c.capacity:
            return None
        units = self._allocate(normalize(self.group_pattern(group) + candidate[0] / candidate[1]))
        self.parent[len(self.groups) - 1] = group
        return units

    def _allocate(self, x: np.ndarray) -> np.ndarray:
        c = self.config
        count = min(c.replication, c.capacity - self.n_units)
        units = np.arange(self.n_units, self.n_units + count)
        for unit in units:
            jitter = self.rng.normal(0, c.replica_noise / np.sqrt(c.dim), c.dim)
            self._patterns[unit] = normalize(x + jitter)
        self.n_units += count
        self.groups.append(units)
        self._links[np.ix_(units, units)] = c.replica_link
        self._links[units, units] = 0.0
        return units

    def mark_concept(self, units: np.ndarray) -> None:
        """The groups holding these units came through the identity pathway: they are concepts.

        With `recall_area`, a new concept gets its recall group.
        """
        units = set(int(u) for u in units)
        new = [g for g, members in enumerate(self.groups) if units & set(members.tolist()) and g not in self.concepts]
        self.concepts.update(new)
        if self.config.recall_area:
            for g in new:
                self._add_recall(g)

    def _add_recall(self, concept: int) -> None:
        """A recall group for a concept: units with no pattern, driven by it and feeding it back weakly."""
        c = self.config
        count = min(c.replication, c.capacity - self.n_units)
        if count == 0:
            return
        units = np.arange(self.n_units, self.n_units + count)
        self._patterns[units] = 0.0
        self.n_units += count
        self.groups.append(units)
        self._links[np.ix_(units, units)] = c.replica_link
        self._links[units, units] = 0.0
        members = self.groups[concept]
        self._links[np.ix_(units, members)] = c.recall_up  # row: drive to the recall group from the concept
        self._links[np.ix_(members, units)] = c.recall_down
        self.recall[concept] = len(self.groups) - 1

    def recall_units(self) -> np.ndarray:
        """1 for the units of recall groups, 0 for the others."""
        mask = np.zeros(self.n_units)
        for g in self.recall.values():
            mask[self.groups[g]] = 1.0
        return mask

    def link_recall(self, earlier: int, later: int) -> None:
        """Set the successor link from one recall group to another at `recall_link`, within the budget."""
        successors = self.successors
        a, b = self.groups[earlier], self.groups[later]
        successors[np.ix_(a, b)] = np.maximum(successors[np.ix_(a, b)], self.config.recall_link / len(b))
        outgoing = successors[a].sum(axis=1, keepdims=True)
        successors[a] /= np.maximum(outgoing, 1.0)

    def concept_units(self) -> np.ndarray:
        """1 for the units of concept groups, 0 for the others."""
        mask = np.zeros(self.n_units)
        for g in self.concepts:
            mask[self.groups[g]] = 1.0
        return mask

    def mark_area(self, units: np.ndarray, area: int) -> None:
        """The groups holding these units came through an area of input other than the first."""
        units = set(int(u) for u in units)
        for g, members in enumerate(self.groups):
            if units & set(members.tolist()):
                self.group_area[g] = area

    def node_units(self) -> np.ndarray:
        """1 for the units of conjunction nodes, 0 for the others."""
        mask = np.zeros(self.n_units)
        for g in self.nodes:
            mask[self.groups[g]] = 1.0
        return mask

    def areas(self) -> np.ndarray | None:
        """The area of each unit, for inhibition (§9.7), or None while the mesh is one area.

        Concepts are an area of their own (-2), and so are recall groups (4). With `area_inhibition` each area
        of input is one too, and so are nodes (-3). Without it, copies and nodes share area 0.
        """
        if not self.concepts and not (self.config.area_inhibition and (self.group_area or self.nodes)):
            return None
        if self.recall:  # the recall groups are an area of their own (4)
            labels = self.areas_without_recall()
            labels[self.recall_units() > 0] = 4
            return labels
        return self.areas_without_recall()

    def areas_without_recall(self) -> np.ndarray:
        labels = np.zeros(self.n_units)
        if self.config.area_inhibition:
            for g, area in self.group_area.items():
                labels[self.groups[g]] = area
            for g in self.nodes:
                labels[self.groups[g]] = -3
        for g in self.concepts:
            labels[self.groups[g]] = -2
        return labels

    def bind(self, groups: list[int], t: int) -> int | None:
        """Allocate a conjunction node linked to the units of `groups`, and return its group (§9.7).

        Its units have no pattern, so no input reaches them, they predict nothing and are matched by
        nothing: only links drive them. None when the mesh is full.
        """
        c = self.config
        count = min(c.replication, c.capacity - self.n_units)
        if count == 0:
            return None
        units = np.arange(self.n_units, self.n_units + count)
        self._patterns[units] = 0.0
        self.n_units += count
        self.groups.append(units)
        self._links[np.ix_(units, units)] = c.replica_link
        self._links[units, units] = 0.0
        node = len(self.groups) - 1
        self.nodes[node] = t
        self.extend(node, groups)
        return node

    def extend(self, node: int, groups: list[int]) -> None:
        """Link a node to the units of more groups, at `node_link`."""
        units = self.groups[node]
        for g in groups:
            self._links[np.ix_(units, self.groups[g])] = self.config.node_link
            self._links[np.ix_(self.groups[g], units)] = self.config.node_link

    def bound(self, node: int, group: int) -> bool:
        """Whether a node still binds a group: its links to it at least half `node_link`."""
        return float(self.links[np.ix_(self.groups[node], self.groups[group])].mean()) >= self.config.node_link / 2

    def input_drive(self, stimulus: np.ndarray, strength: float) -> np.ndarray:
        """Input to each unit: thresholded similarity to the stimulus."""
        floor = self.config.tuning_floor
        similarity = self.patterns @ normalize(stimulus)
        return strength * np.clip((similarity - floor) / (1 - floor), 0, 1)

    def update(self, external: np.ndarray) -> None:
        """Advance activation and adaptation by one step."""
        c = self.config
        a = self.activation
        linked = self.links @ a
        if self.concepts:
            # a concept brings up its copies only in thought, and weakly (feedback): perception is bottom-up
            # (§9.7), or a concept would bring up its copy in every role
            feedback = c.concept_feedback if self.recalling and not self.perceiving else 0.0
            mask = self.concept_units()
            linked -= (1.0 - feedback) * (1.0 - mask) * (self.links @ (a * mask))
        if self.nodes and c.node_gain != 1.0 and self.recalling and not self.perceiving:
            # in thought, a node's drive to the units it binds is multiplied (pattern completion)
            mask = self.node_units()
            linked += (c.node_gain - 1.0) * (1.0 - mask) * (self.links @ (a * mask))
        drive = (
            external
            + c.arousal
            + c.link_gain * linked
            + (c.successor_gain * (self.adaptation @ self._successor_weights()) if self.recalling else 0.0)
            - c.adaptation_strength * self.adaptation * (self._adaptation_gain() if self.nodes else 1.0)
            + self.rng.normal(0, c.noise, self.n_units)
        )
        target = 1 / (1 + np.exp(-c.gain * (drive - c.threshold)))
        self.activation[:] = a + (target - a) / c.tau
        self.adaptation[:] += (a - self.adaptation) / c.tau_adaptation

    def _adaptation_gain(self) -> np.ndarray | float:
        """`node_adaptation` for the units of nodes, 1 for the others."""
        if self.config.node_adaptation == 1.0:
            return 1.0
        return 1.0 + (self.config.node_adaptation - 1.0) * self.node_units()

    def _successor_weights(self) -> np.ndarray:
        """How strongly each unit drives each of its successors.

        The most frequent successor gets the unit's whole learned drive, and the
        others get a share in proportion to how often they followed. So a branch
        point doesn't split its drive, and inhibition settles which branch wins.
        """
        successors = self.successors
        if not self.config.relative_successors:
            return successors
        learned = successors.sum(axis=1, keepdims=True)
        strongest = successors.max(axis=1, keepdims=True, initial=0)
        share = np.divide(successors, strongest, out=np.zeros_like(successors), where=strongest > 0)
        return share ** self.config.successor_share_power * learned / self.config.replication

    def reinforce(self, rate: float = 1.0, concept_rate: float | None = None) -> None:
        """Units active together strengthen their link (§2, step 2), and units out of step weaken it.

        `rate` scales the whole change (residual plasticity, §2). With `concept_rate`, links that touch a
        concept unit change at that rate instead (§9.7).
        """
        c = self.config
        a = self.activation
        links = self.links
        mismatch = np.abs(a[:, None] - a[None, :])
        if concept_rate is not None:
            mask = self.concept_units()
            touches = np.maximum(mask[:, None], mask[None, :])
            rate = rate + (concept_rate - rate) * touches
        if self.nodes or self.recall:  # the links of nodes and recall groups are set when made, and stay
            mask = self.node_units() + self.recall_units()
            rate = rate * (1.0 - np.maximum(mask[:, None], mask[None, :]))
        links += rate * (c.hebbian_lr * np.outer(a, a) - c.link_depression * mismatch - c.link_decay * links)
        np.clip(links, 0, 1, out=links)
        np.fill_diagonal(links, 0)

    def link_successors(self, earlier: tuple[int, ...], later: tuple[int, ...], rate: float = 1.0) -> None:
        """One state followed another, so strengthen the directed link between them.

        A unit's outgoing links share a budget of 1, so what follows it most often
        takes most of its influence.
        """
        successors = self.successors
        successors[np.ix_(earlier, later)] += rate * self.config.successor_lr
        np.fill_diagonal(successors, 0)
        outgoing = successors.sum(axis=1, keepdims=True)
        successors /= np.maximum(outgoing, 1.0)

    def forget_successors(self, earlier: np.ndarray, later: np.ndarray) -> None:
        """Erase a directed link. What it held of the shared budget returns to the unit's other successors."""
        successors = self.successors
        before = successors[earlier].sum(axis=1, keepdims=True)
        successors[np.ix_(earlier, later)] = 0.0
        after = successors[earlier].sum(axis=1, keepdims=True)
        successors[earlier] *= np.divide(before, after, out=np.ones_like(after), where=after > 0)
