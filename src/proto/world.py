"""A small world for an agent: places joined by paths, some holding a resource."""

from dataclasses import dataclass, field


@dataclass
class PlaceWorld:
    """An undirected graph of places. It can change while the agent lives in it."""

    paths: set[frozenset[int]]
    resources: dict[int, str]
    places: list[int] = field(init=False)

    def __post_init__(self) -> None:
        self.places = sorted({place for path in self.paths for place in path})

    def neighbours(self, place: int) -> list[int]:
        return sorted(other for other in self.places if frozenset((place, other)) in self.paths)

    def enter(self, previous: int, place: int) -> None:
        """Called when the agent moves; a world with state (doors, keys) updates it here."""

    def distance(self, start: int, resource: str) -> int | None:
        """The fewest moves from a place to a resource, or None if it can't be reached."""
        frontier, seen, moves = {start}, {start}, 0
        while frontier:
            if any(self.resources.get(place) == resource for place in frontier):
                return moves
            frontier = {other for place in frontier for other in self.neighbours(place)} - seen
            seen |= frontier
            moves += 1
        return None


@dataclass
class KeyWorld(PlaceWorld):
    """A place world where some paths are doors, passable one way only while a key is held.

    Entering `key_place` gives a key (one at most). Going through a door from its outer place uses it up.
    The way back through a door is always open. So every crossing needs a trip to the key first.
    """

    key_place: int = 0
    doors: dict[int, int] = field(default_factory=dict)  # outer place -> inner place
    has_key: bool = False

    def neighbours(self, place: int) -> list[int]:
        out = super().neighbours(place)
        inner = self.doors.get(place)
        return out if inner is None or self.has_key else [p for p in out if p != inner]

    def enter(self, previous: int, place: int) -> None:
        if self.doors.get(previous) == place:
            self.has_key = False
        if place == self.key_place:
            self.has_key = True


def make_paths(*corridors: tuple[int, ...]) -> set[frozenset[int]]:
    """Paths along each corridor, given as the places it passes through."""
    return {frozenset(pair) for corridor in corridors for pair in zip(corridor, corridor[1:])}


def hub_world() -> PlaceWorld:
    """Experiments 08 and 09: a hub with three arms, food at 3, water at 6, nothing at 9."""
    return PlaceWorld(make_paths((0, 1, 2, 3), (0, 4, 5, 6), (0, 7, 8, 9)), {3: "food", 6: "water"})


def branching_world(danger: bool = False) -> PlaceWorld:
    """Experiment 10: a corridor to food at 7, water at 10, a dead end at 13, a long way round.

        10 - 9 - 8 - 0 - 1 - 2 - 3 - 4 - 5 - 6 - 7 (food)
                             |\\                  |
                      13-12-11 14 - 15 - 16 - 17 - 18

    With danger, place 5 on the short route harms the agent.
    """
    resources = {7: "food", 10: "water"}
    if danger:
        resources[5] = "danger"
    paths = make_paths((0, 1, 2, 3, 4, 5, 6, 7), (0, 8, 9, 10), (2, 11, 12, 13), (2, 14, 15, 16, 17, 18, 7))
    return PlaceWorld(paths, resources)


def key_world() -> PlaceWorld:
    """Step 5 of the roadmap: the hub world, with food and water behind doors and a key at 9.

         3 (food) ][ 2 - 1 - 0 - 4 - 5 ][ 6 (water)
                             |
                             7 - 8 - 9 (key)

    Each door (2 to 3, 5 to 6) opens once per key, from outside; the way back is open.
    """
    paths = make_paths((0, 1, 2, 3), (0, 4, 5, 6), (0, 7, 8, 9))
    return KeyWorld(paths, {3: "food", 6: "water"}, key_place=9, doors={2: 3, 5: 6})
