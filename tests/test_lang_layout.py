"""The package's layout (`proto.lif.lang`'s subpackages): the old module paths and the tools by name."""

import importlib
import subprocess
import sys

from proto.lif.lang import MOVED


def test_old_paths_are_the_same_modules():
    for old, new in MOVED.items():
        assert importlib.import_module(f"proto.lif.lang.{old}") is importlib.import_module(new)


def test_old_and_new_commands_run():
    for command in (["-m", "proto.lif.lang.run", "--help"], ["-m", "proto.lif.lang", "run", "--help"]):
        done = subprocess.run([sys.executable, *command], capture_output=True, text=True, timeout=300,
                              stdin=subprocess.DEVNULL)
        assert done.returncode == 0 and "usage:" in done.stdout, done.stderr
