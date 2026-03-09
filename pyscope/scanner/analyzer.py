from __future__ import annotations

import os
from pathlib import Path
from typing import Dict

from pyscope.constants import IGNORED_DIRS, IMPORTANT_FILES
from pyscope.utils.path_utils import get_git_branch
from pyscope.utils.datetime_utils import iso_from_timestamp


def analyze_project(project_path: Path) -> Dict[str, object]:
    stats = {
        "name": project_path.name,
        "has_venv": False,
        "has_requirements": False,
        "has_pyproject": False,
        "has_pipfile": False,
        "has_poetry_lock": False,
        "has_git": False,
        "has_readme": False,
        "has_env_file": False,
        "has_env_example": False,
        "has_dockerfile": False,
        "has_docker_compose": False,
        "has_manage_py": False,
        "has_package_json": False,
        "has_tests": False,
        "file_count": 0,
        "python_file_count": 0,
        "total_size_bytes": 0,
        "last_modified_at": None,
        "git_branch": None,
        "has_django_structure": False,
        "has_fastapi_app": False,
        "has_flask_app": False,
        "has_pyside_app": False,
        "has_src_layout": False,
        "has_tests_folder": False,
        "has_data_folder": False,
        "has_notebooks": False,
        "has_models_folder": False,
        "has_frontend_folder": False,
        "has_backend_folder": False,
    }

    latest_mtime = 0.0

    VENV_DIRS = {".venv", "venv", "env"}

    def _check_special_paths(p: Path) -> None:
        nonlocal stats
        name = p.name
        if name == ".git":
            stats["has_git"] = True
        if name in VENV_DIRS:
            stats["has_venv"] = True
        if name == "tests" and p.is_dir():
            stats["has_tests"] = True
            stats["has_tests_folder"] = True
        if name == "src" and p.is_dir():
            stats["has_src_layout"] = True
        if name in {"data", "datasets"} and p.is_dir():
            stats["has_data_folder"] = True
        if name in {"notebooks", "nb"} and p.is_dir():
            stats["has_notebooks"] = True
        if name == "models" and p.is_dir():
            stats["has_models_folder"] = True
        if name in {"frontend", "client", "web"} and p.is_dir():
            stats["has_frontend_folder"] = True
        if name in {"backend", "server", "api"} and p.is_dir():
            stats["has_backend_folder"] = True

    for entry in project_path.iterdir():
        _check_special_paths(entry)
        if entry.name in IGNORED_DIRS:
            continue
        if entry.is_file():
            if entry.name in IMPORTANT_FILES:
                _flag_file(stats, entry.name)

    for root, dirs, files in os.walk(project_path):
        for d in list(dirs):
            if d in IGNORED_DIRS:
                if d in VENV_DIRS:
                    stats["has_venv"] = True
                dirs.remove(d)
                continue
            _check_special_paths(Path(root) / d)
        for filename in files:
            if filename in IMPORTANT_FILES:
                _flag_file(stats, filename)
            path = Path(root) / filename
            try:
                stat = path.stat()
            except OSError:
                continue
            latest_mtime = max(latest_mtime, stat.st_mtime)
            stats["total_size_bytes"] += stat.st_size
            stats["file_count"] += 1
            if path.suffix == ".py":
                stats["python_file_count"] += 1
            if filename in {"settings.py", "urls.py"}:
                stats["has_django_structure"] = True
            if filename in {"asgi.py", "wsgi.py"}:
                stats["has_django_structure"] = True
            if filename in {"app.py", "main.py"}:
                content = _safe_read(path, max_bytes=20000)
                lowered = content.lower()
                if "fastapi(" in lowered:
                    stats["has_fastapi_app"] = True
                if "flask(" in lowered:
                    stats["has_flask_app"] = True
                if "pyside6" in lowered or "qtwidgets" in lowered:
                    stats["has_pyside_app"] = True

    stats["last_modified_at"] = iso_from_timestamp(latest_mtime) if latest_mtime else None

    if stats["has_git"]:
        stats["git_branch"] = get_git_branch(project_path)

    return stats


def _flag_file(stats: Dict[str, object], filename: str) -> None:
    if filename == "requirements.txt":
        stats["has_requirements"] = True
    elif filename == "pyproject.toml":
        stats["has_pyproject"] = True
    elif filename == "Pipfile":
        stats["has_pipfile"] = True
    elif filename == "poetry.lock":
        stats["has_poetry_lock"] = True
    elif filename.lower() == "readme.md":
        stats["has_readme"] = True
    elif filename == ".env":
        stats["has_env_file"] = True
    elif filename == ".env.example":
        stats["has_env_example"] = True
    elif filename == "Dockerfile":
        stats["has_dockerfile"] = True
    elif filename in {"docker-compose.yml", "docker-compose.yaml"}:
        stats["has_docker_compose"] = True
    elif filename == "manage.py":
        stats["has_manage_py"] = True
    elif filename == "package.json":
        stats["has_package_json"] = True
    elif filename in {"pytest.ini", "tox.ini"}:
        stats["has_tests"] = True


def _safe_read(path: Path, max_bytes: int) -> str:
    try:
        with path.open("rb") as f:
            data = f.read(max_bytes)
    except OSError:
        return ""
    if b"\x00" in data:
        return ""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        try:
            return data.decode("latin-1")
        except UnicodeDecodeError:
            return ""
