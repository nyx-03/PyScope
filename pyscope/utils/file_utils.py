from __future__ import annotations

from pathlib import Path


def read_text_safe(path: Path, max_bytes: int | None = None) -> str:
    try:
        if max_bytes is None:
            data = path.read_bytes()
        else:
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


def is_probably_binary(path: Path) -> bool:
    try:
        sample = path.read_bytes()[:2048]
    except OSError:
        return False
    return b"\x00" in sample


def truncate_text(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3] + "..."
