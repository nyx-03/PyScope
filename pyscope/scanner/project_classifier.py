from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple

from pyscope.constants import ENTRYPOINT_CANDIDATES
from pyscope.utils.file_utils import read_text_safe


DATA_DEPENDENCIES = {
    "numpy",
    "pandas",
    "scikit-learn",
    "sklearn",
    "torch",
    "tensorflow",
    "keras",
    "xgboost",
    "lightgbm",
    "jupyter",
    "matplotlib",
    "seaborn",
}

CLI_DEPENDENCIES = {"click", "typer", "argparse"}


def classify_project(project_path: Path, analysis: Dict[str, object]) -> Tuple[str, Optional[str]]:
    entrypoint = _detect_entrypoint(project_path)
    deps_text = _read_dependency_text(project_path)

    has_django = _contains_dep(deps_text, "django")
    has_wagtail = _contains_dep(deps_text, "wagtail")
    has_fastapi = _contains_dep(deps_text, "fastapi")
    has_flask = _contains_dep(deps_text, "flask")
    has_pyside = _contains_dep(deps_text, "pyside6")

    if analysis.get("has_manage_py") and has_wagtail:
        return "projet Wagtail", entrypoint or "manage.py"
    if analysis.get("has_manage_py") and has_django:
        return "projet Django", entrypoint or "manage.py"
    if has_fastapi:
        return "projet FastAPI", entrypoint
    if has_flask:
        return "projet Flask", entrypoint
    if has_pyside:
        return "projet PySide6 / Qt desktop", entrypoint

    if analysis.get("has_package_json") and analysis.get("python_file_count", 0) > 0:
        if has_django or has_fastapi or has_flask:
            return "projet fullstack", entrypoint
        return "projet Python + frontend JS", entrypoint

    if _contains_any(deps_text, DATA_DEPENDENCIES):
        return "projet data / IA", entrypoint

    if _contains_any(deps_text, CLI_DEPENDENCIES):
        return "application CLI", entrypoint

    if analysis.get("python_file_count", 0) > 0:
        if entrypoint:
            return "script Python", entrypoint
        return "projet inconnu", entrypoint

    return "projet inconnu", entrypoint


def _detect_entrypoint(project_path: Path) -> Optional[str]:
    for candidate in ENTRYPOINT_CANDIDATES:
        if (project_path / candidate).exists():
            return candidate
    for file in project_path.iterdir():
        if file.is_file() and file.suffix == ".py":
            return file.name
    return None


def _read_dependency_text(project_path: Path) -> str:
    texts = []
    for filename in ("requirements.txt", "pyproject.toml", "Pipfile"):
        path = project_path / filename
        if path.exists():
            texts.append(read_text_safe(path))
    return "\n".join(texts).lower()


def _contains_dep(text: str, dep: str) -> bool:
    return dep.lower() in text


def _contains_any(text: str, deps: set[str]) -> bool:
    return any(dep.lower() in text for dep in deps)
