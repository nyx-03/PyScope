from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


def _load_env() -> None:
    env_path = Path(".env")
    if env_path.exists():
        load_dotenv(env_path)
    else:
        load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    root_projects_dir: Path
    scan_max_depth: int
    scan_excluded_dirs: list[str]
    ollama_base_url: str
    ollama_model: str
    ollama_required_models: list[str]
    ollama_timeout: int
    database_path: Path
    ai_enabled: bool
    ai_max_context_chars: int
    ai_startup_check: bool


_config: AppConfig | None = None


def get_config() -> AppConfig:
    global _config
    if _config is not None:
        return _config

    _load_env()

    default_root = Path.home() / "Projects"
    if not default_root.exists():
        default_root = Path.home()
    root_projects_dir = Path(
        os.getenv("ROOT_PROJECTS_DIR", str(default_root))
    ).expanduser()
    scan_max_depth = int(os.getenv("SCAN_MAX_DEPTH", "1"))
    excluded_raw = os.getenv("SCAN_EXCLUDED_DIRS", "")
    scan_excluded_dirs = [d.strip() for d in excluded_raw.split(",") if d.strip()]
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model = os.getenv("OLLAMA_MODEL", "qwen2.5-coder")
    required_raw = os.getenv("OLLAMA_REQUIRED_MODELS", "").strip()
    if required_raw:
        ollama_required_models = [m.strip() for m in required_raw.split(",") if m.strip()]
    else:
        ollama_required_models = [ollama_model]
    ollama_timeout = int(os.getenv("OLLAMA_TIMEOUT", "120"))
    database_path = Path(os.getenv("DATABASE_PATH", "./data/pyscope.db"))
    ai_enabled = os.getenv("AI_ENABLED", "true").lower() in {"1", "true", "yes", "on"}
    ai_max_context_chars = int(os.getenv("AI_MAX_CONTEXT_CHARS", "6000"))
    ai_startup_check = os.getenv("AI_STARTUP_CHECK", "true").lower() in {"1", "true", "yes", "on"}

    _config = AppConfig(
        root_projects_dir=root_projects_dir,
        scan_max_depth=scan_max_depth,
        scan_excluded_dirs=scan_excluded_dirs,
        ollama_base_url=ollama_base_url,
        ollama_model=ollama_model,
        ollama_required_models=ollama_required_models,
        ollama_timeout=ollama_timeout,
        database_path=database_path,
        ai_enabled=ai_enabled,
        ai_max_context_chars=ai_max_context_chars,
        ai_startup_check=ai_startup_check,
    )
    return _config
