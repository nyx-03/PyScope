from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Dict, List, Tuple

from pyscope.constants import IGNORED_DIRS, ENTRYPOINT_CANDIDATES
from pyscope.utils.file_utils import read_text_safe, truncate_text


MAX_CONTEXT_CHARS = 6000
MAX_README_CHARS = 2000
MAX_EXCERPT_CHARS = 1200

SECRET_PATTERNS = [
    re.compile(r"(SECRET_KEY|API_KEY|TOKEN|PASSWORD|ACCESS_KEY|PRIVATE_KEY)\\s*[:=]\\s*['\\\"]?([^'\\\"\\n]+)", re.IGNORECASE),
    re.compile(r"(AWS_SECRET_ACCESS_KEY|AWS_ACCESS_KEY_ID)\\s*[:=]\\s*['\\\"]?([^'\\\"\\n]+)", re.IGNORECASE),
    re.compile(r"(OPENAI_API_KEY|OLLAMA_API_KEY)\\s*[:=]\\s*['\\\"]?([^'\\\"\\n]+)", re.IGNORECASE),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
]


def build_context(
    project_path: Path,
    analysis: Dict[str, object],
    dependencies: List[Dict[str, str]],
    max_chars: int | None = None,
) -> Tuple[str, str]:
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
    limit = max_chars if max_chars is not None else MAX_CONTEXT_CHARS
    context = truncate_text(context, limit)
    context_hash = hashlib.sha256(context.encode("utf-8")).hexdigest()
    return context, context_hash


def build_explanation_context(
    project_path: Path,
    analysis: Dict[str, object],
    dependencies: List[Dict[str, str]],
    max_chars: int | None = None,
) -> Tuple[str, str]:
    sections: List[str] = []

    sections.append(f"Project name: {analysis.get('name')}")
    sections.append(f"Path: {project_path}")
    sections.append(f"Entry point: {analysis.get('probable_entrypoint')}")
    sections.append(f"Detected type: {analysis.get('project_type')}")

    flags = {
        "git": analysis.get("has_git"),
        "venv": analysis.get("has_venv"),
        "tests": analysis.get("has_tests"),
        "docker": analysis.get("has_dockerfile") or analysis.get("has_docker_compose"),
        "requirements": analysis.get("has_requirements"),
        "pyproject": analysis.get("has_pyproject"),
        "pipfile": analysis.get("has_pipfile"),
        "package_json": analysis.get("has_package_json"),
        "readme": analysis.get("has_readme"),
    }
    flags_text = ", ".join([f"{k}={bool(v)}" for k, v in flags.items()])
    sections.append(f"Flags: {flags_text}")

    root_files, root_dirs = _list_root(project_path)
    sections.append(f"Root folders: {', '.join(root_dirs) if root_dirs else 'none'}")
    sections.append(f"Root files: {', '.join(root_files) if root_files else 'none'}")

    readme = _read_readme(project_path)
    if readme:
        sections.append("README excerpt:\n" + readme)

    if dependencies:
        dep_names = sorted({dep['name'] for dep in dependencies})
        sections.append("Dependencies: " + ", ".join(dep_names[:60]))

    excerpts = _collect_excerpts(project_path)
    if excerpts:
        sections.append("Key file excerpts:\n" + "\n---\n".join(excerpts))

    context = "\n\n".join(sections)
    limit = max_chars if max_chars is not None else MAX_CONTEXT_CHARS
    context = truncate_text(context, limit)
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
            return truncate_text(_redact_secrets(read_text_safe(path)), MAX_README_CHARS)
    return ""


def _collect_excerpts(project_path: Path) -> List[str]:
    excerpts: List[str] = []
    for filename in ENTRYPOINT_CANDIDATES + ["settings.py", "urls.py"]:
        path = project_path / filename
        if not path.exists():
            continue
        text = truncate_text(_redact_secrets(read_text_safe(path)), MAX_EXCERPT_CHARS)
        if text:
            excerpts.append(f"{filename}:\n{text}")
    return excerpts


def _redact_secrets(text: str) -> str:
    if not text:
        return text
    redacted = text
    for pattern in SECRET_PATTERNS:
        if pattern.pattern.startswith("sk-") or pattern.pattern.startswith("ghp_"):
            redacted = pattern.sub("<REDACTED_TOKEN>", redacted)
        else:
            redacted = pattern.sub(r"\\1=<REDACTED>", redacted)
    return redacted
