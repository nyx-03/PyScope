from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List, Tuple

from pyscope.constants import IGNORED_DIRS, ENTRYPOINT_CANDIDATES
from pyscope.utils.file_utils import read_text_safe, truncate_text


MAX_CONTEXT_CHARS = 6000
MAX_README_CHARS = 2000
MAX_EXCERPT_CHARS = 1200


def build_context(project_path: Path, analysis: Dict[str, object], dependencies: List[Dict[str, str]]) -> Tuple[str, str]:
    sections: List[str] = []

    sections.append(f"Project name: {analysis.get('name')}")
    sections.append(f"Path: {project_path}")
    sections.append(f"Entry point: {analysis.get('probable_entrypoint')}")
    sections.append(f"Detected type: {analysis.get('project_type')}")

    root_files, root_dirs = _list_root(project_path)
    sections.append(f"Root folders: {', '.join(root_dirs) if root_dirs else 'none'}")
    sections.append(f"Root files: {', '.join(root_files) if root_files else 'none'}")

    readme = _read_readme(project_path)
    if readme:
        sections.append("README excerpt:\n" + readme)

    if dependencies:
        dep_names = sorted({dep["name"] for dep in dependencies})
        sections.append("Dependencies: " + ", ".join(dep_names[:50]))

    excerpts = _collect_excerpts(project_path)
    if excerpts:
        sections.append("Key file excerpts:\n" + "\n---\n".join(excerpts))

    context = "\n\n".join(sections)
    context = truncate_text(context, MAX_CONTEXT_CHARS)
    context_hash = hashlib.sha256(context.encode("utf-8")).hexdigest()
    return context, context_hash


def _list_root(project_path: Path) -> Tuple[List[str], List[str]]:
    files: List[str] = []
    dirs: List[str] = []
    for entry in project_path.iterdir():
        if entry.name in IGNORED_DIRS:
            continue
        if entry.is_dir():
            dirs.append(entry.name)
        elif entry.is_file():
            files.append(entry.name)
    return sorted(files), sorted(dirs)


def _read_readme(project_path: Path) -> str:
    for name in ("README.md", "readme.md", "README.txt"):
        path = project_path / name
        if path.exists():
            return truncate_text(read_text_safe(path), MAX_README_CHARS)
    return ""


def _collect_excerpts(project_path: Path) -> List[str]:
    excerpts: List[str] = []
    for filename in ENTRYPOINT_CANDIDATES + ["settings.py", "urls.py"]:
        path = project_path / filename
        if not path.exists():
            continue
        text = truncate_text(read_text_safe(path), MAX_EXCERPT_CHARS)
        if text:
            excerpts.append(f"{filename}:\n{text}")
    return excerpts
