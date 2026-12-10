"""`x += weights(xs, M)`: a matrix of the `.consts` wired as synapses (L82's eye), and the replay's inputs."""

import numpy as np

from proto.lif.config import LIFConfig
from proto.lif.lang.compiler.compile import compile_net
from proto.lif.motifs import build_merged, draw, matrix_of, weights_of
from proto.lif.circuit import namespace


def _folder(tmp_path):
    m = np.array([[2.0, 0.0, -1.0], [0.0, 3.0, 0.0]])  # a0, a1 onto b's three neurons
    np.savez(tmp_path / "w.npz", m=m, n=np.array([[1.5, -2.5]]))
    (tmp_path / "circuit.net").write_text(
        "input a : 2\nbus b\nbus c : 2\nb += weights(a, M)\nc += weights(b, N.repeat(3, 0))\n", encoding="utf-8")
    (tmp_path / "circuit.consts").write_text('M = matrix("w.npz", "m")\nN = matrix("w.npz", "n")\n', encoding="utf-8")
    (tmp_path / "circuit.params").write_text("a : size=4\nb : size=3, w=1\nc : w=2\n", encoding="utf-8")
    return tmp_path


def test_a_matrix_is_wired_neuron_by_neuron_its_signs_split(tmp_path):
    _, net, _ = compile_net(_folder(tmp_path))
    circuit = net.circuit()
    sizes = {p.name: p.size for p in circuit.populations}
    assert sizes["a_0"] == 4 and sizes["b"] == 3 and sizes["c_0"] == 20
    by = {p.name: p for p in circuit.projections}
    exc, inh = by["a_0_weighs_b_exc"], by["a_0_weighs_b_inh"]
    assert exc.connect == "matrix" and "ga_post" in exc.on_pre and "gi_post" in inh.on_pre
    pre, post = draw(exc, 0, 4, 3)
    assert set(post.tolist()) == {0} and len(pre) == 4  # every neuron of a_0 onto b's first neuron, at 2 mV
    assert np.allclose(weights_of(exc, pre, post), 2.0)
    assert np.allclose(matrix_of(inh.matrix)[:, 2], 1.0)  # -1 onto the inhibition, as 1 mV
    assert "a_1_weighs_b_inh" not in by  # a block of zeros or of one sign makes nothing
    # one population onto an array: its neurons are the rows, each population of the array a column (times w)
    assert np.allclose(matrix_of(by["b_weighs_c_0_exc"].matrix), 3.0)
    assert np.allclose(matrix_of(by["b_weighs_c_1_inh"].matrix), 5.0)


def test_the_matrix_is_in_the_fingerprint_and_the_synapses_on_brian2(tmp_path):
    from proto.lif.circuit import fingerprint

    c, net, _ = compile_net(_folder(tmp_path))
    circuit = net.circuit()
    objects, slices = build_merged(circuit, c, namespace(c), 0)
    w = {}
    for obj in objects.values():
        if hasattr(obj, "w"):
            for i, j, v in zip(obj.i[:], obj.j[:], obj.w[:] / 1e-3):
                w[(int(i), int(j))] = float(v)
    a0, b = slices["a_0"].start, slices["b"].start
    assert w[(a0, b)] == 2.0 and w[(a0, b + 2)] == 1.0 and (a0, b + 1) not in w
    np.savez(tmp_path / "w.npz", m=np.array([[2.0, 0.0, -1.0], [0.0, 3.5, 0.0]]), n=np.array([[1.5, -2.5]]))
    assert fingerprint(compile_net(tmp_path)[1].circuit()) != fingerprint(circuit)


def test_the_replay_shows_the_inputs_given_and_an_image():
    from proto.lif.lang.runner.protocol import DISPLAY
    from proto.lif.lang.viewer.replay import given, image_series

    m = DISPLAY.fullmatch('display pixel as image width 2 label "the image"')
    assert m.group(2) == "image" and m.group(3) == "2"
    events = [(0.0, "recording", True), (100.0, "pixel_0", 40.0), (100.0, "pixel_1", 25.0), (200.0, "pixel_0", False),
              (300.0, "pixel_1", False)]
    inputs = given(events, 1000.0)
    assert inputs["pixel_0"] == [[100.0, 100.1], [200.0, 0.0]] and "recording" not in inputs
    series = image_series(inputs, {"pixel_0": 4, "pixel_1": 4}, {"stem": "pixel", "kind": "image"})
    assert series == [[100.0, [100.1, 47.5]], [200.0, [0.0, 47.5]], [300.0, None]]


def test_even_wiring_gives_each_target_neuron_the_same_number_of_synapses(tmp_path):
    from proto.lif.circuit import fingerprint

    def made(params):
        (tmp_path / "circuit.net").write_text("input tonic, a, b\nx = a & !b\n", encoding="utf-8")
        (tmp_path / "circuit.consts").write_text("", encoding="utf-8")
        (tmp_path / "circuit.params").write_text(params + "x : w=8, veto=30\n", encoding="utf-8")
        c, net, _ = compile_net(tmp_path)
        return c, net.circuit()

    c, drawn = made("")
    _, even = made('WIRING = "even"\n')
    assert fingerprint(drawn, c) != fingerprint(even, c)  # another circuit: the ones written before are untouched
    veto = next(p for p in even.projections if p.source == "b" and p.target == "x")
    assert veto.connect == "even" and {p.connect for p in drawn.projections} == {"random"}
    for seed in range(50):
        pre, post = draw(veto, seed, 20, 20)
        assert np.bincount(post, minlength=20).tolist() == [10] * 20  # none with 0 or 3 of them: no neuron unheld
        assert np.all(np.diff(pre) >= 0)  # sorted by source, as the simulators take them
    assert len({tuple(draw(veto, seed, 20, 20)[0]) for seed in range(5)}) == 5  # still drawn, by the seed
