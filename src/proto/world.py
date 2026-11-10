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
