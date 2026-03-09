from __future__ import annotations

from pathlib import Path
from typing import Dict, List

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib

from pyscope.utils.file_utils import read_text_safe


def parse_dependencies(project_path: Path) -> List[Dict[str, str]]:
    deps: List[Dict[str, str]] = []

    req_file = project_path / "requirements.txt"
    if req_file.exists():
        deps.extend(_parse_requirements(req_file))

    pyproject = project_path / "pyproject.toml"
    if pyproject.exists():
        deps.extend(_parse_pyproject(pyproject))

    pipfile = project_path / "Pipfile"
    if pipfile.exists():
        deps.extend(_parse_pipfile(pipfile))

    return deps


def _parse_requirements(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    text = read_text_safe(path)
    for line in text.splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#"):
            continue
        name = _normalize_dep_name(raw)
        if name:
            items.append({"name": name, "raw": raw, "source": "requirements.txt"})
    return items


def _parse_pyproject(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    try:
        data = tomllib.loads(read_text_safe(path))
    except Exception:
        return items

    project_deps = data.get("project", {}).get("dependencies", [])
    if isinstance(project_deps, list):
        for raw in project_deps:
            name = _normalize_dep_name(str(raw))
            if name:
                items.append({"name": name, "raw": str(raw), "source": "pyproject.toml"})

    poetry_deps = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
    if isinstance(poetry_deps, dict):
        for name, raw in poetry_deps.items():
            if name.lower() == "python":
                continue
            items.append({"name": str(name), "raw": f"{name} = {raw}", "source": "pyproject.toml"})

    return items


def _parse_pipfile(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    try:
        data = tomllib.loads(read_text_safe(path))
    except Exception:
        return items

    for section in ("packages", "dev-packages"):
        packages = data.get(section, {})
        if isinstance(packages, dict):
            for name, raw in packages.items():
                items.append({"name": str(name), "raw": f"{name} = {raw}", "source": "Pipfile"})

    return items


def _normalize_dep_name(raw: str) -> str:
    raw = raw.strip()
    for sep in [" ", "=", "<", ">", "!", "[", ";", ","]:
        if sep in raw:
            raw = raw.split(sep, 1)[0]
            break
    return raw.strip()
