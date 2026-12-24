"""lib/kind_rules against the experiments it was made from: with an experiment's constants it gives that experiment's
circuit (`shape`: the same populations and synapses, whatever their names and order), and its protocol's steps run on
it. No simulation."""

import ast
import re
from pathlib import Path

import pytest

from proto.lif.circuit import shape
from proto.lif.lang import compile_net
from proto.lif.lang.runner.protocol import Drawn, protocol, translate

EXPERIMENTS = Path(__file__).parents[1] / "experiments"
RULES, LIBRARY = EXPERIMENTS / "lif" / "12_rules", EXPERIMENTS / "lib" / "kinds" / "kind_rules"
SECOND = "SECOND_STORE = 1\nALT_KEY = PERM[2]\n"  # L87's and L92's alternative; L89 put it in the first store

# each part of the library once; the other controls (L85 to L94) were compared by hand when it was written
CASES = [("l85_both_needed", "both", "OPENINGS = 2"),
         ("l86_rule_revised", "no revision", "CONTRADICTED = 1"),
         ("l87_either_thing", "added", "GONE = 1\nADDED = 1"),
         ("l89_mixed_rule", "mixed", "REVISE = 1\nGONE = 1\nALTERNATIVE = 1\nPUT_DOWN = 1\nBAN = 1\nTRAITS = 15"),
         ("l92_explore_by_need", "by need", "GONE = 1\nALTERNATIVE = 1\nPLACES = 1\n" + SECOND),
         ("l93_chained_rules", "chained", "GONE = 1\nCHAINED = 1\nTRAITS = 13"),
         ("l94_never_seen", "rule", "GONE = 1\nCHAINED = 1\nLOST = 1\nTRAITS = 13")]


def folder(path: Path, consts: str = "", text: str | None = None) -> Path:
    for name, more in (("net", ""), ("consts", consts), ("params", "")):
        (path / f"circuit.{name}").write_text(f'use "{LIBRARY.as_posix()}"\n{more}\n', encoding="utf-8")
    if text is not None:
        (path / "circuit.protocol").write_text(text.replace("LIBRARY", LIBRARY.as_posix()), encoding="utf-8")
    return path


@pytest.mark.parametrize("name, condition, consts", CASES, ids=[f"{n.split('_')[0]} {c}" for n, c, _ in CASES])
def test_the_library_gives_the_circuit_of_the_experiment(tmp_path, name, condition, consts):
    if not (RULES / name / "circuit.net").is_file():
        pytest.skip(f"{name} is not in this checkout")
    theirs = compile_net(RULES / name, condition)[1].circuit()
    assert shape(compile_net(folder(tmp_path, consts))[1].circuit()) == shape(theirs)


EVERY_STEP = '''experiment T
conditions "only"
seeds "T"
measure ms = mean("ms question")
use "LIBRARY"
schedule:
    on tonic
    rng = draw(1)
    ring, tour, edges = ring_world(rng)
    objects = [int(o) for o in rng.permutation(9)]
    a_key, a_door, door_object, thing_object = 12, 13, 9, 10
    KEY, DOOR = (0, 1, 2), (3, 4, 5)
    pulse clear_prog for 300
    wait 400
    show_kind(a_key, KEY)
    show_kind(a_door, DOOR)
    show_tour(objects, tour)
    show_thing(objects[ring[2]], door_object, DOOR, False)
    show_thing(objects[ring[4]], thing_object, KEY, True)
    scene(edges, objects)
    show_network([str(k) for k in range(MODULES)])
    forget_door()
    if PUT_DOWN == 1:
        thing_handed(0, thing_object)
    be_at(door_object)
    place = tour[0]
    for attempt in range(6):
        target, why = next_place(str(attempt), {2 + i: tour[i] for i in range(9)})
        if target is None:
            break
        place, stopped, barred = go_to(edges, objects, place, target, (ring[0], 4))
        off recording
    says_shut(door_object, "door")
    thing_taken(0)
    if GONE == 1:
        nothing_there(0)
    if PUT_DOWN == 1:
        thing_put_down(0)
    door_opened(door_object, "door")
    if CHAINED == 1:
        door_keeps(thing_object)
    ended = ask_rule(a_door)
    read current over 100 above 20 as "rule" expect 0
    question_over()
    if PLACES == 1:
        move = look_round(edges, objects, place)
        if move is not None:
            place = reach(edges, place, move)
            step_out(objects, place, move, True)
        head_out()
        place, stopped, barred = carry(edges, objects, place, None)
    off recording
'''


@pytest.mark.parametrize("consts", ["REVISE = 1", "REVISE = 1\nGONE = 1\nALTERNATIVE = 1\nPUT_DOWN = 1\nBAN = 1", "GONE = 1\nPLACES = 1",
                                    "GONE = 1\nCHAINED = 1"], ids=["revised", "put down", "places", "chained"])
def test_the_steps_run_on_the_circuit(tmp_path, consts, monkeypatch):
    spec = protocol(folder(tmp_path, consts, EVERY_STEP))
    waited, wait = set(), Drawn.wait
    monkeypatch.setattr(Drawn, "wait", lambda self, names, t0, t1: waited.update(names) or wait(self, names, t0, t1))
    known = {p.name for p in compile_net(tmp_path)[1].circuit().populations} | {"recording"}
    walked = False
    for draw in (None, *range(200)):  # every wait to its end, then answered by chance
        run = spec.played(("only", 100 + (draw or 0) % 5), draw)
        on = {name for _, name, _ in run.events}
        assert not on - known, "inputs the circuit does not have"
        walked |= "follow" in on
    assert walked
    assert not waited - known, "a wait on populations the circuit does not have"


def test_no_step_hides_a_name_of_the_circuit(tmp_path):
    """A protocol's names are one set: a step called `go` would hide the populations go_0 to go_3 from what waits on
    them (it did), and an argument called `here` the input."""
    tree = ast.parse(translate((LIBRARY / "circuit.protocol").read_text(encoding="utf-8").replace('use "', '# use "')))
    steps = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
    defined = {n.name for n in steps} | {a.arg for n in steps for a in n.args.args}
    defined |= {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    circuit = compile_net(folder(tmp_path, "GONE = 1\nPLACES = 1\nCHAINED = 1\nALTERNATIVE = 1"))[1].circuit()
    assert not defined & {re.sub(r"(_\d+)+$", "", p.name) for p in circuit.populations}
