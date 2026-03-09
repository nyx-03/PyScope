from __future__ import annotations

from pathlib import Path


def get_git_branch(project_path: Path) -> str | None:
    head = project_path / ".git" / "HEAD"
    if not head.exists():
        return None
    try:
        content = head.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if content.startswith("ref:"):
        return content.split("/")[-1]
    if content:
        return content[:8]
    return None
