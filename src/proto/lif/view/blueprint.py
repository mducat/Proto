"""A circuit written with `proto.lif.net`, drawn as a blueprint: a page with a node per motif, its inputs on the
left, its outputs on the right, and links between them for the projections.

The page draws `Net.graph()`. Nodes made in a loop are folded into one (×N) and unfold on a click; the blocks
of `net.part` are frames; a menu shows what a lesion cuts. A click on a node lists its ports, its populations
with their kinds, and its links. The layout is ELK's layered algorithm (elkjs, loaded from a CDN: the page needs
the network the first time it is opened); nodes can be dragged, the view panned and zoomed.

    .venv\\Scripts\\python -m proto.lif.view.blueprint l32_lif_program --condition program --out results/blueprints/l32.html

The experiment is a module of `experiments/lif/<family>/` with `net_of(condition)`, named without its folder.
"""

import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).parent
TEMPLATE = HERE / "blueprint.html"
ELK = "https://cdn.jsdelivr.net/npm/elkjs@0.9.3/lib/elk.bundled.js"  # the layout, loaded by the page


def assets() -> tuple[str, str]:
    """The component's style and script (`blueprint.css`, `blueprint.js`), for a page that embeds blueprints: it
    calls `Blueprint(element, graph, options)`, and loads `ELK` before."""
    return (HERE / "blueprint.css").read_text(encoding="utf-8"), (HERE / "blueprint.js").read_text(encoding="utf-8")


def write(graph: dict, path, title: str) -> None:
    """The page for `graph` (`Net.graph()`), at `path`."""
    from .names import named

    style, script = assets()
    page = TEMPLATE.read_text(encoding="utf-8").replace("/*BLUEPRINT_CSS*/", style).replace("/*BLUEPRINT_JS*/", script)
    data = json.dumps({"title": title, "short": named(graph), **graph}, separators=(",", ":")).replace("</", "<\\/")
    page = page.replace("/*DATA*/null", data).replace("<title>Blueprint</title>", f"<title>{title}</title>")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Draw an experiment's circuit as a blueprint.")
    parser.add_argument("experiment", help="a module of experiments/lif/<family>/ with net_of(condition), e.g. l32_lif_program")
    parser.add_argument("--condition", help="the condition to build (by default the experiment's first)")
    parser.add_argument("--out", help="the page to write (by default results/blueprints/<experiment>.html)")
    args = parser.parse_args()
    from ...experiments import lif_path, on_path

    try:
        path = lif_path(args.experiment)
    except (FileNotFoundError, ValueError, StopIteration) as e:
        raise SystemExit(f"{args.experiment}: {e}")
    on_path()
    spec = importlib.util.spec_from_file_location(args.experiment, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    condition = args.condition or module.CONDITIONS[0]
    _, net = module.net_of(condition)
    out = Path(args.out or Path("results") / "blueprints" / f"{args.experiment}.html")
    net.blueprint(out, f"{args.experiment}: {condition}")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
