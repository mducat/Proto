"""A small window to build an experiment's viewer page: pick the experiment, optionally the ms to show, then Build.
It runs `python -m proto.lif.lang.page` (the GPU unless CPU is ticked), shows its output, and opens the page.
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


def experiments() -> list[str]:
    """The folders under experiments/ that hold a circuit.net, by name."""
    return sorted({p.parent.name for p in (ROOT / "experiments").rglob("circuit.net") if "__pycache__" not in p.parts})


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root, self.lines, self.proc = root, queue.Queue(), None
        root.title("Proto: viewer page")
        frame = ttk.Frame(root, padding=10)
        frame.grid(sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        names = experiments()
        ttk.Label(frame, text="Experiment").grid(row=0, column=0, sticky="w")
        self.name = ttk.Combobox(frame, values=names, width=24)
        self.name.grid(row=0, column=1, sticky="w")
        if names:
            self.name.set(names[-2] if len(names) > 1 and names[-1] == "playground" else names[-1])
        ttk.Label(frame, text="Until (ms, empty: all)").grid(row=1, column=0, sticky="w")
        self.until = ttk.Entry(frame, width=12)
        self.until.grid(row=1, column=1, sticky="w")
        ttk.Label(frame, text="Seed").grid(row=2, column=0, sticky="w")
        self.seed = ttk.Entry(frame, width=6)
        self.seed.insert(0, "0")
        self.seed.grid(row=2, column=1, sticky="w")
        self.cpu = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="CPU (Brian2) instead of the GPU", variable=self.cpu).grid(row=3, column=1,
                                                                                               sticky="w")
        self.button = ttk.Button(frame, text="Build the page", command=self.build)
        self.button.grid(row=4, column=1, sticky="w", pady=6)
        self.status = ttk.Label(frame, text="Ready")
        self.status.grid(row=5, column=0, columnspan=2, sticky="w")
        self.log = tk.Text(frame, height=14, width=90, font=("Consolas", 9))
        self.log.grid(row=6, column=0, columnspan=2, sticky="nsew", pady=(6, 0))
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(6, weight=1)
        root.bind("<Return>", lambda _: self.build())
        self.poll()

    def build(self) -> None:
        if self.proc is not None:
            return
        name, until, seed = self.name.get().strip(), self.until.get().strip(), self.seed.get().strip()
        if not name:
            self.status.config(text="Pick an experiment", foreground="red")
            return
        command = [str(VENV / "python.exe"), "-u", "-m", "proto.lif.lang.page", name]
        if until:
            command += ["--until", until]
        if seed:
            command += ["--seed", seed]
        if self.cpu.get():
            command.append("--cpu")
        self.log.delete("1.0", "end")
        self.log.insert("end", " ".join(command[3:]) + "\n")
        self.status.config(text=f"Running {name} on the {'CPU' if self.cpu.get() else 'GPU'}...", foreground="")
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
                if item == 0:
                    self.status.config(text="Done: the page is open in the browser", foreground="green")
                else:
                    self.status.config(text=f"Failed (exit {item}): see the output below", foreground="red")
            else:
                self.log.insert("end", item)
                self.log.see("end")
        self.root.after(100, self.poll)


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
