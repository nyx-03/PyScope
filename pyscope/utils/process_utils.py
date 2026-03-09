from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def open_in_finder(path: Path) -> None:
    subprocess.run(["open", str(path)], check=False)


def open_in_terminal(path: Path) -> None:
    subprocess.run(["open", "-a", "Terminal", str(path)], check=False)


def open_in_vscode(path: Path) -> None:
    if shutil.which("code"):
        subprocess.run(["code", str(path)], check=False)
    else:
        subprocess.run(["open", "-a", "Visual Studio Code", str(path)], check=False)


def open_in_pycharm(path: Path) -> None:
    subprocess.run(["open", "-a", "PyCharm", str(path)], check=False)
