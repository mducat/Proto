"""The flat view (`proto.lif.lang.viewer.flat`): read as one file, it is the circuit it shows."""

import pytest

from proto.lif.circuit import shape
from proto.lif.lang.compiler import compile as compiler
from proto.lif.lang.compiler.parse import File, _own
from proto.lif.lang.viewer.flat import _conjunctions, _split_names, _stem, flat_view
from proto.lif.lang.viewer.page import resolve


def shapes(monkeypatch, name, condition=None):
    """The shape of a circuit, and that of its flat view compiled in its place with its own constants and values (the
    view with the lines that write into a population declared in another module after the rest)."""
    monkeypatch.setenv("LIF_COMPILE_CACHE", "0")  # compiled here, so that its scope is seen (not read from the cache)
    folder = resolve(name)
    text = flat_view(folder, condition, compiled=True)
    scopes, Scope = [], compiler.Scope
    monkeypatch.setattr(compiler, "Scope", lambda *args: scopes.append(Scope(*args)) or scopes[-1])
    c, net, _ = compiler.compile_net(folder, condition)
    made, modules = scopes[-1].made, scopes[-1].modules

    def named(*args):
        """A line gathered with its population may read a pattern declared further down: the compiler's first pass
        takes the names in the order of the file, so it is given them."""
        scope = Scope(*args)
        scope.made = {stem: dict(names) for stem, names in made.items()}
        for module in modules.values():
            scope.modules[module.name] = compiler.Module(scope, module.name, module.count, [])
            scope.modules[module.name].names = module.names
        return scope

    monkeypatch.setattr(compiler, "Scope", named)
    path = str(folder / "circuit.net")
    lines = _own(text.splitlines())
    monkeypatch.setattr(compiler, "expand_files", lambda _: (lines, [(path, i + 1) for i in range(len(lines))], [],
                                                             {path: File(shared=True)}))
    # the view writes `while` for the gates of the older files, which the compiler does not refuse there
    monkeypatch.setattr(compiler, "FIRM_HOLD", 0.0)
    c2, flat, _ = compiler.compile_net(folder, condition)
    return shape(net.circuit(condition), c), shape(flat.circuit(condition), c2), text


@pytest.mark.parametrize("name", ["L62", "L65", "L66.3"])
def test_the_view_compiles_to_the_circuit(monkeypatch, name):
    circuit, flat, _ = shapes(monkeypatch, name)
    assert flat == circuit


def test_a_population_stands_in_one_place(monkeypatch):
    text = flat_view(resolve("L65"), bare=True)
    assert "use \"" not in text
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip().startswith("state tried "))
    own = lines[start:lines.index("", start)]
    assert len(own) == 3 and all("tour_walk:" in line for line in own)
    assert sum(line.strip().startswith("tried[") for line in lines) == 2


def test_names_and_conjunctions():
    assert _stem("token[!=k].recruited") == "recruited"
    assert _stem("word[0, KEYS[r]]") == "word"
    assert _split_names("state a, b : N cleared by c") == [("state a : N cleared by c", "a", True),
                                                          ("state b : N cleared by c", "b", True)]
    assert _split_names("last += kept[k]") == [("last += kept[k]", "last", False)]
    assert _conjunctions("x = a & b & !c", gates=True) == "x = a while b & !c"
    assert _conjunctions("x = a & !c", gates=True) == "x = a & !c"
    assert _conjunctions("x <- permute(a[r] & y, KEY[r])", gates=True) == "x <- permute(a[r] while y, KEY[r])"
    assert _conjunctions("x = a & _BOTH & b", gates=False) == "x = a & b"
