from __future__ import annotations

from pathlib import Path
from typing import List

from pyscope.constants import IGNORED_DIRS


def discover_projects(root_dir: Path) -> List[Path]:
    if not root_dir.exists() or not root_dir.is_dir():
        return []

    projects: List[Path] = []
    for entry in sorted(root_dir.iterdir()):
        if not entry.is_dir():
            continue
        if entry.name in IGNORED_DIRS:
            continue
        projects.append(entry)
    return projects
