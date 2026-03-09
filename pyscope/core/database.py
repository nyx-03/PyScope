from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable


SCHEMA_STATEMENTS: Iterable[str] = [
    """
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        path TEXT NOT NULL UNIQUE,
        project_type TEXT,
        probable_entrypoint TEXT,
        git_branch TEXT,
        has_venv INTEGER DEFAULT 0,
        has_requirements INTEGER DEFAULT 0,
        has_pyproject INTEGER DEFAULT 0,
        has_pipfile INTEGER DEFAULT 0,
        has_poetry_lock INTEGER DEFAULT 0,
        has_git INTEGER DEFAULT 0,
        has_readme INTEGER DEFAULT 0,
        has_env_file INTEGER DEFAULT 0,
        has_env_example INTEGER DEFAULT 0,
        has_dockerfile INTEGER DEFAULT 0,
        has_docker_compose INTEGER DEFAULT 0,
        has_manage_py INTEGER DEFAULT 0,
        has_package_json INTEGER DEFAULT 0,
        has_tests INTEGER DEFAULT 0,
        file_count INTEGER DEFAULT 0,
        python_file_count INTEGER DEFAULT 0,
        total_size_bytes INTEGER DEFAULT 0,
        last_modified_at TEXT,
        last_scanned_at TEXT,
        health_score INTEGER DEFAULT 0,
        health_status TEXT,
        user_status TEXT,
        favorite INTEGER DEFAULT 0,
        user_note TEXT
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS dependencies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        dependency_name TEXT NOT NULL,
        raw_line TEXT NOT NULL,
        source_file TEXT NOT NULL,
        FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS project_anomalies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        message TEXT NOT NULL,
        severity TEXT NOT NULL,
        FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS project_ai_summaries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        model_name TEXT NOT NULL,
        short_summary TEXT,
        technical_summary TEXT,
        probable_purpose TEXT,
        detected_stack TEXT,
        maturity_level TEXT,
        warnings_json TEXT,
        suggested_next_steps_json TEXT,
        generated_at TEXT,
        context_hash TEXT,
        FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE,
        UNIQUE(project_id, model_name, context_hash)
    );
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_projects_name ON projects(name);
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_projects_type ON projects(project_type);
    """,
]


class Database:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON;")
        self._init_schema()

    def _init_schema(self) -> None:
        cursor = self._conn.cursor()
        for stmt in SCHEMA_STATEMENTS:
            cursor.execute(stmt)
        self._conn.commit()

    def connection(self) -> sqlite3.Connection:
        return self._conn

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "Database":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()
