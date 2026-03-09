from __future__ import annotations

import json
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

    poetry_lock = project_path / "poetry.lock"
    if poetry_lock.exists():
        deps.extend(_parse_poetry_lock(poetry_lock))

    uv_lock = project_path / "uv.lock"
    if uv_lock.exists():
        deps.extend(_parse_uv_lock(uv_lock))

    setup_py = project_path / "setup.py"
    if setup_py.exists():
        deps.extend(_parse_setup_py(setup_py))

    package_json = project_path / "package.json"
    if package_json.exists():
        deps.extend(_parse_package_json(package_json))

    env_yml = project_path / "environment.yml"
    if env_yml.exists():
        deps.extend(_parse_environment_yml(env_yml))

    setup_cfg = project_path / "setup.cfg"
    if setup_cfg.exists():
        deps.extend(_parse_setup_cfg(setup_cfg))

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


def _parse_poetry_lock(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    text = read_text_safe(path)
    current = None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[[package]]"):
            current = {}
            continue
        if current is None:
            continue
        if line.startswith("name ="):
            name = line.split("=", 1)[1].strip().strip("\"'")
            current["name"] = name
        if line.startswith("version =") and "name" in current:
            version = line.split("=", 1)[1].strip().strip("\"'")
            raw = f"{current['name']}=={version}"
            items.append({"name": current["name"], "raw": raw, "source": "poetry.lock"})
            current = None
    return items


def _parse_uv_lock(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    try:
        data = tomllib.loads(read_text_safe(path))
    except Exception:
        return items

    packages = data.get("package", [])
    if isinstance(packages, list):
        for pkg in packages:
            name = str(pkg.get("name", "")).strip()
            version = str(pkg.get("version", "")).strip()
            if not name:
                continue
            raw = f"{name}=={version}" if version else name
            items.append({"name": name, "raw": raw, "source": "uv.lock"})
    return items


def _parse_setup_py(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    text = read_text_safe(path, max_bytes=30000)
    in_requires = False
    for line in text.splitlines():
        raw = line.strip()
        if "install_requires" in raw and "=" in raw:
            in_requires = True
            continue
        if in_requires:
            if raw.startswith("]") or raw.startswith(")") or raw.startswith("#"):
                in_requires = False
                continue
            if raw.startswith(("'", "\"")):
                dep = raw.strip(",").strip("'\"")
                name = _normalize_dep_name(dep)
                if name:
                    items.append({"name": name, "raw": dep, "source": "setup.py"})
            elif raw and raw[0].isalpha():
                name = _normalize_dep_name(raw)
                if name:
                    items.append({"name": name, "raw": raw, "source": "setup.py"})
    return items


def _parse_package_json(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    try:
        data = json.loads(read_text_safe(path))
    except Exception:
        return items
    for section in ("dependencies", "devDependencies"):
        deps = data.get(section, {})
        if isinstance(deps, dict):
            for name, version in deps.items():
                raw = f"{name}@{version}"
                items.append({"name": str(name), "raw": raw, "source": "package.json"})
    return items


def _parse_environment_yml(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    text = read_text_safe(path, max_bytes=30000)
    in_deps = False
    for line in text.splitlines():
        raw = line.strip()
        if raw.startswith("dependencies:"):
            in_deps = True
            continue
        if in_deps:
            if raw.startswith("- "):
                dep = raw[2:].strip()
                if dep:
                    name = _normalize_dep_name(dep)
                    items.append({"name": name, "raw": dep, "source": "environment.yml"})
            elif raw and not raw.startswith("-"):
                in_deps = False
    return items


def _parse_setup_cfg(path: Path) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    text = read_text_safe(path, max_bytes=30000)
    in_requires = False
    for line in text.splitlines():
        raw = line.strip()
        if raw.startswith("[options]"):
            in_requires = False
            continue
        if raw.startswith("install_requires"):
            in_requires = True
            continue
        if in_requires:
            if raw.startswith("#") or not raw:
                continue
            if raw.startswith("["):
                in_requires = False
                continue
            dep = raw.strip(",")
            name = _normalize_dep_name(dep)
            if name:
                items.append({"name": name, "raw": dep, "source": "setup.cfg"})
    return items
