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
IMPORT_TOKENS = {
    "django",
    "wagtail",
    "fastapi",
    "flask",
    "pyside6",
    "typer",
    "click",
}

KEY_FILES_TO_SCAN = [
    "main.py",
    "app.py",
    "manage.py",
    "wsgi.py",
    "asgi.py",
    "settings.py",
    "urls.py",
]


def classify_project(project_path: Path, analysis: Dict[str, object]) -> Tuple[str, Optional[str]]:
    entrypoint = _detect_entrypoint(project_path)
    deps_text = _read_dependency_text(project_path)
    import_signals = _scan_files_for_tokens(project_path, KEY_FILES_TO_SCAN, IMPORT_TOKENS)
    import_signals.update(_scan_root_py_imports(project_path, IMPORT_TOKENS, max_files=10))

    has_django = _contains_dep(deps_text, "django") or "django" in import_signals or analysis.get("has_django_structure")
    has_wagtail = _contains_dep(deps_text, "wagtail") or "wagtail" in import_signals
    has_fastapi = _contains_dep(deps_text, "fastapi") or "fastapi" in import_signals or analysis.get("has_fastapi_app")
    has_flask = _contains_dep(deps_text, "flask") or "flask" in import_signals or analysis.get("has_flask_app")
    has_pyside = _contains_dep(deps_text, "pyside6") or "pyside6" in import_signals or analysis.get("has_pyside_app")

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
        if analysis.get("has_frontend_folder") or analysis.get("has_backend_folder"):
            return "projet fullstack", entrypoint
        return "projet Python + frontend JS", entrypoint

    if _contains_any(deps_text, DATA_DEPENDENCIES):
        return "projet data / IA", entrypoint
    if analysis.get("has_data_folder") or analysis.get("has_notebooks") or analysis.get("has_models_folder"):
        return "projet data / IA", entrypoint

    if _contains_any(deps_text, CLI_DEPENDENCIES) or import_signals.intersection(CLI_DEPENDENCIES):
        return "application CLI", entrypoint

    if analysis.get("python_file_count", 0) > 0:
        if entrypoint:
            return "script Python", entrypoint
        if analysis.get("has_src_layout") or analysis.get("has_tests_folder"):
            return "application CLI", entrypoint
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


def _scan_files_for_tokens(
    project_path: Path, filenames: list[str], tokens: set[str]
) -> set[str]:
    found: set[str] = set()
    for filename in filenames:
        path = project_path / filename
        if not path.exists() or not path.is_file():
            continue
        text = read_text_safe(path, max_bytes=20000).lower()
        for token in tokens:
            if token in text:
                found.add(token)
    return found


def _scan_root_py_imports(project_path: Path, tokens: set[str], max_files: int = 10) -> set[str]:
    found: set[str] = set()
    py_files = [p for p in project_path.iterdir() if p.is_file() and p.suffix == ".py"]
    for path in py_files[:max_files]:
        text = read_text_safe(path, max_bytes=20000).lower()
        for token in tokens:
            if token in text:
                found.add(token)
    return found
