from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path


def open_in_finder(path: Path) -> None:
    if _is_mac():
        subprocess.run(["open", str(path)], check=False)
    elif _is_windows():
        os.startfile(str(path))  # type: ignore[attr-defined]
    else:
        subprocess.run(["xdg-open", str(path)], check=False)


def open_in_terminal(path: Path) -> None:
    if _is_mac():
        subprocess.run(["open", "-a", "Terminal", str(path)], check=False)
        return
    if _is_windows():
        subprocess.run(
            ["cmd", "/c", "start", "cmd", "/K", f"cd /d {path}"],
            check=False,
        )
        return
    for cmd in [
        ["x-terminal-emulator", "--working-directory", str(path)],
        ["gnome-terminal", "--working-directory", str(path)],
        ["konsole", "--workdir", str(path)],
        ["xterm", "-e", f"cd '{path}'; exec $SHELL"],
    ]:
        if shutil.which(cmd[0]):
            subprocess.run(cmd, check=False)
            return


def open_in_vscode(path: Path) -> None:
    if shutil.which("code") or shutil.which("code.cmd"):
        subprocess.run(["code", str(path)], check=False)
    elif _is_mac():
        subprocess.run(["open", "-a", "Visual Studio Code", str(path)], check=False)
    elif _is_windows():
        os.startfile(str(path))  # type: ignore[attr-defined]
    else:
        subprocess.run(["xdg-open", str(path)], check=False)


def open_in_pycharm(path: Path) -> None:
    if _is_mac():
        subprocess.run(["open", "-a", "PyCharm", str(path)], check=False)
        return
    for cmd in ["pycharm", "pycharm64", "pycharm.sh", "pycharm64.exe"]:
        if shutil.which(cmd):
            subprocess.run([cmd, str(path)], check=False)
            return
    if _is_windows():
        os.startfile(str(path))  # type: ignore[attr-defined]
    else:
        subprocess.run(["xdg-open", str(path)], check=False)


def _is_windows() -> bool:
    return sys.platform.startswith("win")


def _is_mac() -> bool:
    return sys.platform == "darwin"
