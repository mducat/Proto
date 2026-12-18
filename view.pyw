"""A small window to build an experiment's viewer page: pick the experiment (by its id and title, or type an id, an old
folder name or a word of its title: `proto.lif.lang.viewer.page.resolve`), optionally the ms to show, then Build.
The experiments are listed by family (newest first), each with its steps, and a word typed in Find filters them.
It runs `python -m proto.lif.lang page` (the GPU unless CPU is ticked), shows its output, and opens the page.
A page asked again is drawn from the cache (results/traces/cache/, keyed by the text of the circuit's files and of the
libraries they use, not by the Python code): "No cache" runs it again (`--fresh`) and keeps the new run.
Double-click to start it: it runs itself again with the project's .venv, without a console."""

from __future__ import annotations

import os
import queue
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv" / "Scripts"

if Path(sys.executable).resolve().parent != VENV.resolve():
    subprocess.Popen([str(VENV / "pythonw.exe"), str(Path(__file__).resolve())], cwd=ROOT)
    sys.exit()

import tkinter as tk  # noqa: E402
from tkinter import ttk  # noqa: E402

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def experiments() -> list[tuple[str, str, list]]:
    """The experiments that have a protocol, grouped: (group, its title, [(id or name, title, [its steps as (id,
    title)])]). The families of the spiking core (`experiments/lif/12_rules`, titled by their README in
    docs/experiments/lif/), newest first, each experiment with its steps (L66 -> L66.1, L66.2, ...) in the order of
    their ids; then the benches and the playground. Libraries (no schedule) and scratch copies are left out."""
    sys.path.insert(0, str(ROOT / "src"))
    from proto.lif.lang.experiments.ids import label
    from proto.lif.lang.viewer.page import folders

    def order(key):
        parts = key.split(".")
        number = parts[0][1:].rstrip("abcdefghijklmnopqrstuvwxyz") if key.startswith("l") else ""
        if not number.isdigit():
            return (1, 0, key, ())
        return (0, int(number), parts[0], tuple((0, int(p)) if p.isdigit() else (1, p) for p in parts[1:]))

    groups: dict[str, dict] = {}
    for key, folder in sorted(folders().items(), key=lambda item: order(item[0])):
        rel = folder.resolve().relative_to(ROOT / "experiments").parts
        if not (folder / "circuit.protocol").is_file() or rel[0] == "lib" or rel[0].startswith("scratch_"):
            continue
        text = label(folder)
        ident, _, title = text.partition(" ") if text[:1] == "L" else (key, "", text)
        if rel[0] == "lif":
            readme = ROOT / "docs" / "experiments" / "lif" / rel[1] / "README.md"
            head = readme.read_text(encoding="utf-8").splitlines()[0].lstrip("# ") if readme.is_file() else rel[1]
            group = (rel[1], head)
        else:
            group = ("~" + rel[0], {"bench": "Benches: a part of a circuit alone", "playground": "Playground"}.get(rel[0], rel[0]))
        items = groups.setdefault(group, {})
        stem = ident.split(".")[0] if "." in ident else ident
        if "." in ident:
            items.setdefault(stem, [stem, "", []])[2].append((ident, title))
            if not items[stem][1]:  # the experiment's title: its folder's, else its first step's
                items[stem][1] = _title(folder.parent) or title
        else:
            items.setdefault(stem, [stem, title, []])[1] = title
    families = sorted((g for g in groups if not g[0].startswith("~")), reverse=True)
    others = sorted(g for g in groups if g[0].startswith("~"))
    return [(g[0], g[1], [tuple(v) for v in groups[g].values()]) for g in families + others]


def _title(folder: Path) -> str:
    """The title of an experiment with steps, from its folder's name (`l66_closed_loop`: closed loop)."""
    _, _, words = folder.name.partition("_")
    return words.replace("_", " ").capitalize()


def signs(root, size: int) -> tuple:
    """Images of a +, a - and nothing, `size` pixels square: the indicators of the tree's groups (closed, open, leaf)."""
    images = []
    for kind in ("+", "-", ""):
        image = tk.PhotoImage(master=root, width=size, height=size)
        if kind:
            ink, mid, w = "#404040", size // 2, max(2, size // 8)
            image.put("#808080", to=(1, 1, size - 1, 2)); image.put("#808080", to=(1, size - 2, size - 1, size - 1))
            image.put("#808080", to=(1, 1, 2, size - 1)); image.put("#808080", to=(size - 2, 1, size - 1, size - 1))
            image.put(ink, to=(4, mid - w // 2, size - 4, mid - w // 2 + w))
            if kind == "+":
                image.put(ink, to=(mid - w // 2, 4, mid - w // 2 + w, size - 4))
        images.append(image)
    return tuple(images)


MODES = {"the GPU": [], "the CPU (Brian2)": ["--cpu"], "as logic (--lite, a boolean per population)": ["--lite"],
         "as its gates (--gates, one node per operator)": ["--gates"]}

class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root, self.lines, self.proc, self.cached = root, queue.Queue(), None, False
        root.title("Proto: viewer page")
        frame = ttk.Frame(root, padding=10)
        frame.grid(sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        self.groups = experiments()
        ttk.Label(frame, text="Find").grid(row=0, column=0, sticky="w")
        self.find = ttk.Entry(frame, width=40)
        self.find.grid(row=0, column=1, sticky="w")
        self.find.bind("<KeyRelease>", lambda _: self.fill())
        tree_frame = ttk.Frame(frame)
        tree_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(4, 6))
        from tkinter import font as tkfont

        line = tkfont.nametofont("TkDefaultFont").metrics("linespace")
        style = ttk.Style(root)
        style.configure("Treeview", rowheight=int(line * 1.4))  # rows that fit their text at any scale
        # + and - larger than the theme's, to open and close a group: each group's image, set from its state by
        # `signed` (the theme's indicator is left out: its states differ between versions of Tk)
        self.signs = signs(root, int(line * 1.1))
        style.layout("Treeview.Item", [("Treeitem.padding", {"sticky": "nswe", "children": [
            ("Treeitem.image", {"side": "left", "sticky": ""}),
            ("Treeitem.focus", {"side": "left", "sticky": "", "children": [
                ("Treeitem.text", {"side": "left", "sticky": ""})]})]})])
        self.tree = ttk.Treeview(tree_frame, columns=("title",), height=14, selectmode="browse")
        self.tree.heading("#0", text="Experiment", anchor="w")
        self.tree.heading("title", text="Title", anchor="w")
        self.tree.column("#0", width=300, stretch=False)
        self.tree.column("title", width=560)
        scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        self.tree.bind("<<TreeviewSelect>>", lambda _: self.picked())
        self.tree.bind("<Button-1>", self.click)
        for event in ("<<TreeviewOpen>>", "<<TreeviewClose>>"):  # opened or closed by the keyboard or a double-click
            self.tree.bind(event, lambda _: self.root.after_idle(self.signed))
        self.tree.bind("<Double-1>", self.double)  # a step or an experiment alone builds; a group opens or closes
        ttk.Label(frame, text="Experiment").grid(row=2, column=0, sticky="w")
        self.name = ttk.Entry(frame, width=20)  # filled by the list, or an id, a folder or a word of a title typed
        self.name.grid(row=2, column=1, sticky="w")
        self.fill()
        ttk.Label(frame, text="Until (ms, empty: all)").grid(row=3, column=0, sticky="w")
        self.until = ttk.Entry(frame, width=12)
        self.until.grid(row=3, column=1, sticky="w")
        ttk.Label(frame, text="Seed").grid(row=4, column=0, sticky="w")
        self.seed = ttk.Entry(frame, width=6)
        self.seed.insert(0, "0")
        self.seed.grid(row=4, column=1, sticky="w")
        ttk.Label(frame, text="Run on").grid(row=5, column=0, sticky="w")
        self.mode = ttk.Combobox(frame, state="readonly", width=40,
                                 values=list(MODES))  # the GPU, Brian2, or as logic (a check, never a result)
        self.mode.current(0)
        self.mode.grid(row=5, column=1, sticky="w")
        self.button = ttk.Button(frame, text="Build the page", command=self.build)
        self.main = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="The main condition only (the protocol's first)", variable=self.main).grid(
            row=6, column=1, sticky="w")
        self.fresh = tk.BooleanVar(value=False)  # run again though the run is kept (`--fresh`): the cache's key is
        # the text of the circuit's files, so a change to the Python code, or to another experiment, is not seen
        ttk.Checkbutton(frame, text="No cache: run again, even if this run is kept (--fresh)",
                        variable=self.fresh).grid(row=7, column=1, sticky="w")
        self.button.grid(row=8, column=1, sticky="w", pady=6)
        self.status = ttk.Label(frame, text="Ready")
        self.status.grid(row=9, column=0, columnspan=2, sticky="w")
        self.log = tk.Text(frame, height=10, width=90, font=("Consolas", 9))
        self.log.grid(row=10, column=0, columnspan=2, sticky="nsew", pady=(6, 0))
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(1, weight=1)
        frame.rowconfigure(10, weight=1)
        root.bind("<Return>", lambda _: self.build())
        self.poll()

    def fill(self) -> None:
        """The list, filtered by the words typed in Find (each in the id or the title); the newest family open, every
        family open while filtering."""
        words = self.find.get().lower().split()
        match = lambda *texts: all(any(w in t.lower() for t in texts) for w in words)
        self.tree.delete(*self.tree.get_children())
        first = True
        for key, head, items in self.groups:
            shown = [(ident, title, [st for st in steps if match(st[0], st[1], ident, title)])
                     for ident, title, steps in items]
            shown = [(i, t, st) for i, t, st in shown if st or match(i, t, head)]
            if not shown:
                continue
            group = self.tree.insert("", "end", text=head, open=bool(words) or first)
            first = False
            for ident, title, steps in reversed(shown):  # newest first
                node = self.tree.insert(group, "end", iid=None, text=ident, values=(title,), open=bool(words))
                for step, step_title in steps:
                    self.tree.insert(node, "end", text=step, values=(step_title,))
        self.signed()

    def signed(self, items=None) -> None:
        """Each group's sign as it stands: - open, + closed; nothing on a row without children."""
        for item in self.tree.get_children(*items) if items else self.tree.get_children():
            kids = self.tree.get_children(item)
            self.tree.item(item, image=(self.signs[1] if self.tree.item(item, "open") else self.signs[0]) if kids
                           else self.signs[2])
            if kids:
                self.signed((item,))

    def click(self, event) -> str | None:
        """A click on a group's sign opens or closes it, and nothing else (no selection)."""
        item = self.tree.identify_row(event.y)
        if item and self.tree.identify_element(event.x, event.y) == "image" and self.tree.get_children(item):
            self.tree.item(item, open=not self.tree.item(item, "open"))
            self.signed()
            return "break"
        return None

    def double(self, event) -> str | None:
        item = self.tree.identify_row(event.y)
        if item and self.tree.parent(item) and not self.tree.get_children(item):
            self.build()
            return "break"
        return None  # a group: the tree's own double-click opens or closes it

    def picked(self) -> None:
        item = self.tree.focus()
        if not item or not self.tree.parent(item):  # a family: opened or closed by its sign
            return
        steps = self.tree.get_children(item)
        if steps:  # an experiment with steps runs one step: its last, unless one is picked (its group left as it is)
            item = steps[-1]
        self.name.delete(0, "end")
        self.name.insert(0, self.tree.item(item, "text"))

    def build(self) -> None:
        if self.proc is not None:
            return
        name, until, seed = self.name.get().strip(), self.until.get().strip(), self.seed.get().strip()
        name = name.split()[0] if name else name  # the id (`L66.2`) of `L66.2 its title`, or a name typed
        if not name:
            self.status.config(text="Pick an experiment", foreground="red")
            return
        command = [str(VENV / "python.exe"), "-u", "-m", "proto.lif.lang", "page", name]
        if until:
            command += ["--until", until]
        if seed:
            command += ["--seed", seed]
        if self.main.get():
            command += ["--main"]
        command += MODES[self.mode.get()]
        if self.fresh.get():
            command += ["--fresh"]
        self.cached = False
        self.log.delete("1.0", "end")
        self.log.insert("end", " ".join(command[3:]) + "\n")
        self.status.config(text=f"Running {name}, {self.mode.get()}...", foreground="")
        self.button.state(["disabled"])
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        self.proc = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                                     creationflags=NO_WINDOW, env=env)
        threading.Thread(target=self.read, args=(self.proc,), daemon=True).start()

    def read(self, proc: subprocess.Popen) -> None:
        for line in proc.stdout:
            self.lines.put(line)
        self.lines.put(proc.wait())

    def poll(self) -> None:
        while not self.lines.empty():
            item = self.lines.get()
            if isinstance(item, int):
                self.proc = None
                self.button.state(["!disabled"])
                if item == 0 and self.cached:
                    self.status.config(text="Done, drawn from the cache (tick No cache to run again): the page is "
                                            "open in the browser", foreground="green")
                elif item == 0:
                    self.status.config(text="Done: the page is open in the browser", foreground="green")
                else:
                    self.status.config(text=f"Failed (exit {item}): see the output below", foreground="red")
            else:
                self.cached = self.cached or ": from the cache" in item
                self.log.insert("end", item)
                self.log.see("end")
        self.root.after(100, self.poll)


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
