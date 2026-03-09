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
    ollama_base_url: str
    ollama_model: str
    ollama_timeout: int
    database_path: Path


_config: AppConfig | None = None


def get_config() -> AppConfig:
    global _config
    if _config is not None:
        return _config

    _load_env()

    root_projects_dir = Path(
        os.getenv("ROOT_PROJECTS_DIR", "/Users/ludo/PycharmProjects")
    ).expanduser()
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model = os.getenv("OLLAMA_MODEL", "qwen2.5-coder")
    ollama_timeout = int(os.getenv("OLLAMA_TIMEOUT", "120"))
    database_path = Path(os.getenv("DATABASE_PATH", "./data/pyscope.db"))

    _config = AppConfig(
        root_projects_dir=root_projects_dir,
        ollama_base_url=ollama_base_url,
        ollama_model=ollama_model,
        ollama_timeout=ollama_timeout,
        database_path=database_path,
    )
    return _config
