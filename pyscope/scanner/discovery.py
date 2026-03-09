from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, List, Set

from pyscope.constants import IGNORED_DIRS


def discover_projects(
    root_dir: Path,
    max_depth: int = 1,
    extra_ignored: Iterable[str] | None = None,
) -> List[Path]:
    if not root_dir.exists() or not root_dir.is_dir():
        return []

    ignored: Set[str] = set(IGNORED_DIRS)
    if extra_ignored:
        ignored.update(extra_ignored)

    projects: List[Path] = []
    root_depth = len(root_dir.parts)

    for dirpath, dirnames, _ in os.walk(root_dir):
        current = Path(dirpath)
        depth = len(current.parts) - root_depth
        if depth == 0:
            dirnames[:] = [d for d in dirnames if d not in ignored]
            if max_depth == 1:
                projects.extend([current / d for d in sorted(dirnames)])
                dirnames[:] = []
            continue
        if depth > max_depth:
            dirnames[:] = []
            continue
        if current.name in ignored:
            dirnames[:] = []
            continue
        projects.append(current)
        dirnames[:] = []

    return sorted(set(projects))
