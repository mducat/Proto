"""An experiment's page (`proto.lif.view.motifs.common.write_page`): one file with its scripts, styles and data."""

import base64
import json
import re
import zlib

from proto.lif.view.motifs.common import ASSETS, write_page

GRAPH = {"title": "t", "statements": True, "parts": ["the relay: a input passed on"], "modules": {}, "lesions": {}, "kinds": {},
         "links": [], "nodes": [{"id": 0, "part": "the relay: a input passed on", "name": "x", "pops": ["x"], "where": "lib_a/circuit.net:3"}]}


def _page(tmp_path, **more):
    out = tmp_path / "page.html"
    run = {"name": "whole", "group": "g", "summary": "s", "expect": "e", "bin": 10.0, "end": 200.0, "phases": [], "rates": {},
           "activity": {"bin": 100.0, "n": 2, "rates": {"x": base64.b64encode(bytes([3, 90])).decode()}}, **more}
    write_page({"seed": 0, "runs": [run], "names": [("the relay", "relay", "Senses")], "description": "a </script> in it"}, out)
    html = out.read_text(encoding="utf-8")
    payload = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1))
    return html, json.loads(zlib.decompress(base64.b64decode(payload["deflated"]))), payload["blobs"]


def test_the_page_is_one_file_with_its_scripts_and_its_data(tmp_path):
    html, data, blobs = _page(tmp_path, blueprint=GRAPH)
    for name in ASSETS:  # each put at its place
        assert f"/*{name.upper().replace('.', '_')}*/" not in html
    assert "function Blueprint(" in html and "function Replay(" in html and "function sceneAll(" in html
    assert data["description"] == "a </script> in it"
    assert zlib.decompress(base64.b64decode(blobs[0])) == bytes([3, 90]) and data["runs"][0]["activity"]["names"] == ["x"]


def test_the_page_names_the_parts_and_folds_the_leaks_without_changing_the_run(tmp_path):
    window = {"label": "the whole run", "t0": 0, "t1": 200, "rates": [],
              "leaks": [["match_0_w1", 9, "a", "b", 40, 30], ["match_3_w0", 30, "a", "b", 40, 30], ["want", 6, "a", "b", 40, 30]]}
    _, data, _ = _page(tmp_path, blueprint=GRAPH, windows=[window])
    run = data["runs"][0]
    assert run["blueprint"]["short"]["names"] == {GRAPH["parts"][0]: ["relay", "Senses"]} and "names" not in data
    assert "short" not in GRAPH and "families" not in window
    families = run["windows"][0]["families"]
    assert [(f["name"], len(f["rows"]), f["top"]) for f in families] == [("match_k_wj", 2, 30), ("want", 1, 6)]


def test_every_element_the_scripts_ask_for_is_in_the_page(tmp_path):
    """An id asked for with `$("id")` or `getElementById("id")` and written nowhere stops the page as it opens."""
    html, _, _ = _page(tmp_path)
    ids = set(re.findall(r'id="([\w-]+)"', html))
    asked = set(re.findall(r'(?:getElementById|(?<![\w.])\$)\("([\w-]+)"\)', html[html.index("// The page of an experiment"):]))
    assert asked and asked <= ids, asked - ids
