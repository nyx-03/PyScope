from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable


SCHEMA_STATEMENTS: Iterable[str] = [
    """
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        path TEXT NOT NULL UNIQUE,
        root_dir TEXT,
        is_missing INTEGER DEFAULT 0,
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
    CREATE TABLE IF NOT EXISTS project_explanations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        model_name TEXT NOT NULL,
        overview TEXT,
        probable_purpose TEXT,
        detected_stack TEXT,
        project_structure TEXT,
        key_files_json TEXT,
        entrypoint TEXT,
        local_run TEXT,
        watchouts_json TEXT,
        next_steps_json TEXT,
        generated_at TEXT,
        context_hash TEXT,
        status TEXT,
        error_message TEXT,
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
    """
    CREATE INDEX IF NOT EXISTS idx_project_explanations_project ON project_explanations(project_id);
    """,
]

SCHEMA_VERSION = 3


class Database:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._local = threading.local()
        conn = self.connection()
        self._init_schema(conn)

    def _configure_connection(self, conn: sqlite3.Connection) -> None:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")

    def _init_schema(self, conn: sqlite3.Connection) -> None:
        cursor = conn.cursor()
        for stmt in SCHEMA_STATEMENTS:
            cursor.execute(stmt)
        conn.commit()
        self._init_schema_version(conn)
        self._run_migrations(conn)

    def _init_schema_version(self, conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_version (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                version INTEGER NOT NULL
            );
            """
        )
        row = conn.execute("SELECT version FROM schema_version WHERE id = 1;").fetchone()
        if row is None:
            conn.execute("INSERT INTO schema_version (id, version) VALUES (1, 0);")
            conn.commit()

    def _get_schema_version(self, conn: sqlite3.Connection) -> int:
        row = conn.execute("SELECT version FROM schema_version WHERE id = 1;").fetchone()
        return int(row["version"]) if row else 0

    def _set_schema_version(self, conn: sqlite3.Connection, version: int) -> None:
        conn.execute("UPDATE schema_version SET version = ? WHERE id = 1;", (version,))

    def _run_migrations(self, conn: sqlite3.Connection) -> None:
        version = self._get_schema_version(conn)

        if version < 1:
            self._ensure_column(conn, "projects", "root_dir", "TEXT")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_projects_root_dir ON projects(root_dir);")
            self._set_schema_version(conn, 1)

        if version < 2:
            self._ensure_column(conn, "projects", "is_missing", "INTEGER DEFAULT 0")
            self._set_schema_version(conn, 2)

        if version < 3:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS project_explanations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER NOT NULL,
                    model_name TEXT NOT NULL,
                    overview TEXT,
                    probable_purpose TEXT,
                    detected_stack TEXT,
                    project_structure TEXT,
                    key_files_json TEXT,
                    entrypoint TEXT,
                    local_run TEXT,
                    watchouts_json TEXT,
                    next_steps_json TEXT,
                    generated_at TEXT,
                    context_hash TEXT,
                    status TEXT,
                    error_message TEXT,
                    FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE,
                    UNIQUE(project_id, model_name, context_hash)
                );
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_project_explanations_project ON project_explanations(project_id);"
            )
            self._set_schema_version(conn, 3)

        conn.commit()

    def _ensure_column(self, conn: sqlite3.Connection, table: str, column: str, col_def: str) -> None:
        rows = conn.execute(f"PRAGMA table_info({table});").fetchall()
        existing = {row["name"] for row in rows}
        if column not in existing:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_def};")

    def connection(self) -> sqlite3.Connection:
        conn = getattr(self._local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(self.db_path)
            self._configure_connection(conn)
            self._local.conn = conn
        return conn

    @contextmanager
    def transaction(self) -> sqlite3.Connection:
        conn = self.connection()
        try:
            conn.execute("BEGIN")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    def close(self) -> None:
        conn = getattr(self._local, "conn", None)
        if conn is not None:
            conn.close()
            self._local.conn = None

    def __enter__(self) -> "Database":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()
