from __future__ import annotations

import json
import os
from typing import Iterable, List, Optional

from pyscope.core.models import Project, Dependency, Anomaly, AISummary, ProjectExplanation


class ProjectRepository:
    def __init__(self, conn) -> None:
        self.conn = conn

    def upsert_project(self, project: Project, commit: bool = True) -> int:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO projects (
                name, path, root_dir, is_missing, project_type, probable_entrypoint, git_branch,
                has_venv, has_requirements, has_pyproject, has_pipfile,
                has_poetry_lock, has_git, has_readme, has_env_file,
                has_env_example, has_dockerfile, has_docker_compose,
                has_manage_py, has_package_json, has_tests, file_count,
                python_file_count, total_size_bytes, last_modified_at,
                last_scanned_at, health_score, health_status, user_status,
                favorite, user_note
            ) VALUES (
                :name, :path, :root_dir, :is_missing, :project_type, :probable_entrypoint, :git_branch,
                :has_venv, :has_requirements, :has_pyproject, :has_pipfile,
                :has_poetry_lock, :has_git, :has_readme, :has_env_file,
                :has_env_example, :has_dockerfile, :has_docker_compose,
                :has_manage_py, :has_package_json, :has_tests, :file_count,
                :python_file_count, :total_size_bytes, :last_modified_at,
                :last_scanned_at, :health_score, :health_status, :user_status,
                :favorite, :user_note
            )
            ON CONFLICT(path) DO UPDATE SET
                name=excluded.name,
                root_dir=excluded.root_dir,
                is_missing=excluded.is_missing,
                project_type=excluded.project_type,
                probable_entrypoint=excluded.probable_entrypoint,
                git_branch=excluded.git_branch,
                has_venv=excluded.has_venv,
                has_requirements=excluded.has_requirements,
                has_pyproject=excluded.has_pyproject,
                has_pipfile=excluded.has_pipfile,
                has_poetry_lock=excluded.has_poetry_lock,
                has_git=excluded.has_git,
                has_readme=excluded.has_readme,
                has_env_file=excluded.has_env_file,
                has_env_example=excluded.has_env_example,
                has_dockerfile=excluded.has_dockerfile,
                has_docker_compose=excluded.has_docker_compose,
                has_manage_py=excluded.has_manage_py,
                has_package_json=excluded.has_package_json,
                has_tests=excluded.has_tests,
                file_count=excluded.file_count,
                python_file_count=excluded.python_file_count,
                total_size_bytes=excluded.total_size_bytes,
                last_modified_at=excluded.last_modified_at,
                last_scanned_at=excluded.last_scanned_at,
                health_score=excluded.health_score,
                health_status=excluded.health_status
            ;
            """,
            {
                "name": project.name,
                "path": project.path,
                "root_dir": project.root_dir,
                "is_missing": int(project.is_missing),
                "project_type": project.project_type,
                "probable_entrypoint": project.probable_entrypoint,
                "git_branch": project.git_branch,
                "has_venv": int(project.has_venv),
                "has_requirements": int(project.has_requirements),
                "has_pyproject": int(project.has_pyproject),
                "has_pipfile": int(project.has_pipfile),
                "has_poetry_lock": int(project.has_poetry_lock),
                "has_git": int(project.has_git),
                "has_readme": int(project.has_readme),
                "has_env_file": int(project.has_env_file),
                "has_env_example": int(project.has_env_example),
                "has_dockerfile": int(project.has_dockerfile),
                "has_docker_compose": int(project.has_docker_compose),
                "has_manage_py": int(project.has_manage_py),
                "has_package_json": int(project.has_package_json),
                "has_tests": int(project.has_tests),
                "file_count": project.file_count,
                "python_file_count": project.python_file_count,
                "total_size_bytes": project.total_size_bytes,
                "last_modified_at": project.last_modified_at,
                "last_scanned_at": project.last_scanned_at,
                "health_score": project.health_score,
                "health_status": project.health_status,
                "user_status": project.user_status,
                "favorite": int(project.favorite),
                "user_note": project.user_note,
            },
        )
        if commit:
            self.conn.commit()
        row = self.conn.execute(
            "SELECT id FROM projects WHERE path = ?", (project.path,)
        ).fetchone()
        if not row:
            raise RuntimeError(f"Failed to persist project: {project.path}")
        return int(row["id"])

    def list_projects(self, root_dir: Optional[str] = None) -> List[Project]:
        if root_dir:
            safe_root = root_dir.rstrip(os.sep)
            like_pattern = f"{safe_root}{os.sep}%"
            rows = self.conn.execute(
                """
                SELECT * FROM projects
                WHERE root_dir = ? OR (root_dir IS NULL AND path LIKE ?)
                ORDER BY name COLLATE NOCASE ASC
                """,
                (root_dir, like_pattern),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM projects ORDER BY name COLLATE NOCASE ASC"
            ).fetchall()
        return [self._row_to_project(row) for row in rows]

    def get_project(self, project_id: int) -> Optional[Project]:
        row = self.conn.execute(
            "SELECT * FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
        if not row:
            return None
        return self._row_to_project(row)

    def update_user_fields(
        self,
        project_id: int,
        user_status: Optional[str],
        user_note: Optional[str],
        favorite: Optional[bool],
        commit: bool = True,
    ) -> None:
        if user_status is None and user_note is None and favorite is None:
            return
        updates = []
        params = {}
        if user_status is not None:
            updates.append("user_status = :user_status")
            params["user_status"] = user_status
        if user_note is not None:
            updates.append("user_note = :user_note")
            params["user_note"] = user_note
        if favorite is not None:
            updates.append("favorite = :favorite")
            params["favorite"] = int(favorite)
        params["id"] = project_id
        sql = f"UPDATE projects SET {', '.join(updates)} WHERE id = :id"
        self.conn.execute(sql, params)
        if commit:
            self.conn.commit()

    def _row_to_project(self, row) -> Project:
        return Project(
            id=row["id"],
            name=row["name"],
            path=row["path"],
            root_dir=row["root_dir"],
            is_missing=bool(row["is_missing"]),
            project_type=row["project_type"],
            probable_entrypoint=row["probable_entrypoint"],
            git_branch=row["git_branch"],
            has_venv=bool(row["has_venv"]),
            has_requirements=bool(row["has_requirements"]),
            has_pyproject=bool(row["has_pyproject"]),
            has_pipfile=bool(row["has_pipfile"]),
            has_poetry_lock=bool(row["has_poetry_lock"]),
            has_git=bool(row["has_git"]),
            has_readme=bool(row["has_readme"]),
            has_env_file=bool(row["has_env_file"]),
            has_env_example=bool(row["has_env_example"]),
            has_dockerfile=bool(row["has_dockerfile"]),
            has_docker_compose=bool(row["has_docker_compose"]),
            has_manage_py=bool(row["has_manage_py"]),
            has_package_json=bool(row["has_package_json"]),
            has_tests=bool(row["has_tests"]),
            file_count=row["file_count"],
            python_file_count=row["python_file_count"],
            total_size_bytes=row["total_size_bytes"],
            last_modified_at=row["last_modified_at"],
            last_scanned_at=row["last_scanned_at"],
            health_score=row["health_score"],
            health_status=row["health_status"],
            user_status=row["user_status"],
            favorite=bool(row["favorite"]),
            user_note=row["user_note"],
        )

    def mark_missing(self, project_id: int, is_missing: bool, commit: bool = True) -> None:
        self.conn.execute(
            "UPDATE projects SET is_missing = ? WHERE id = ?",
            (int(is_missing), project_id),
        )
        if commit:
            self.conn.commit()

    def mark_missing_by_root(self, root_dir: str, paths_present: set[str], commit: bool = True) -> None:
        rows = self.conn.execute(
            "SELECT id, path FROM projects WHERE root_dir = ?",
            (root_dir,),
        ).fetchall()
        for row in rows:
            is_missing = row["path"] not in paths_present
            self.conn.execute(
                "UPDATE projects SET is_missing = ? WHERE id = ?",
                (int(is_missing), row["id"]),
            )
        if commit:
            self.conn.commit()


class DependencyRepository:
    def __init__(self, conn) -> None:
        self.conn = conn

    def replace_dependencies(
        self, project_id: int, deps: Iterable[Dependency], commit: bool = True
    ) -> None:
        self.conn.execute("DELETE FROM dependencies WHERE project_id = ?", (project_id,))
        self.conn.executemany(
            """
            INSERT INTO dependencies (project_id, dependency_name, raw_line, source_file)
            VALUES (?, ?, ?, ?)
            """,
            [
                (d.project_id, d.dependency_name, d.raw_line, d.source_file)
                for d in deps
            ],
        )
        if commit:
            self.conn.commit()

    def list_dependencies(self, project_id: int) -> List[Dependency]:
        rows = self.conn.execute(
            "SELECT * FROM dependencies WHERE project_id = ? ORDER BY dependency_name COLLATE NOCASE",
            (project_id,),
        ).fetchall()
        return [
            Dependency(
                id=row["id"],
                project_id=row["project_id"],
                dependency_name=row["dependency_name"],
                raw_line=row["raw_line"],
                source_file=row["source_file"],
            )
            for row in rows
        ]

    def list_all(self, root_dir: Optional[str] = None) -> List[dict]:
        if root_dir:
            safe_root = root_dir.rstrip(os.sep)
            like_pattern = f"{safe_root}{os.sep}%"
            rows = self.conn.execute(
                """
                SELECT d.dependency_name, d.source_file, p.id as project_id, p.name as project_name
                FROM dependencies d
                JOIN projects p ON p.id = d.project_id
                WHERE p.is_missing = 0 AND (p.root_dir = ? OR (p.root_dir IS NULL AND p.path LIKE ?))
                ORDER BY p.name COLLATE NOCASE ASC, d.dependency_name COLLATE NOCASE ASC
                """,
                (root_dir, like_pattern),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT d.dependency_name, d.source_file, p.id as project_id, p.name as project_name
                FROM dependencies d
                JOIN projects p ON p.id = d.project_id
                WHERE p.is_missing = 0
                ORDER BY p.name COLLATE NOCASE ASC, d.dependency_name COLLATE NOCASE ASC
                """
            ).fetchall()
        return [
            {
                "project_id": row["project_id"],
                "project_name": row["project_name"],
                "dependency_name": row["dependency_name"],
                "source_file": row["source_file"],
            }
            for row in rows
        ]


class AnomalyRepository:
    def __init__(self, conn) -> None:
        self.conn = conn

    def replace_anomalies(
        self, project_id: int, anomalies: Iterable[Anomaly], commit: bool = True
    ) -> None:
        self.conn.execute("DELETE FROM project_anomalies WHERE project_id = ?", (project_id,))
        self.conn.executemany(
            """
            INSERT INTO project_anomalies (project_id, message, severity)
            VALUES (?, ?, ?)
            """,
            [(a.project_id, a.message, a.severity) for a in anomalies],
        )
        if commit:
            self.conn.commit()

    def list_anomalies(self, project_id: int) -> List[Anomaly]:
        rows = self.conn.execute(
            "SELECT * FROM project_anomalies WHERE project_id = ?",
            (project_id,),
        ).fetchall()
        return [
            Anomaly(
                id=row["id"],
                project_id=row["project_id"],
                message=row["message"],
                severity=row["severity"],
            )
            for row in rows
        ]

    def list_all(self, root_dir: Optional[str] = None) -> List[dict]:
        if root_dir:
            safe_root = root_dir.rstrip(os.sep)
            like_pattern = f"{safe_root}{os.sep}%"
            rows = self.conn.execute(
                """
                SELECT a.message, a.severity, p.id as project_id, p.name as project_name
                FROM project_anomalies a
                JOIN projects p ON p.id = a.project_id
                WHERE p.is_missing = 0 AND (p.root_dir = ? OR (p.root_dir IS NULL AND p.path LIKE ?))
                ORDER BY a.severity DESC, p.name COLLATE NOCASE ASC
                """,
                (root_dir, like_pattern),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT a.message, a.severity, p.id as project_id, p.name as project_name
                FROM project_anomalies a
                JOIN projects p ON p.id = a.project_id
                WHERE p.is_missing = 0
                ORDER BY a.severity DESC, p.name COLLATE NOCASE ASC
                """
            ).fetchall()
        return [
            {
                "project_id": row["project_id"],
                "project_name": row["project_name"],
                "message": row["message"],
                "severity": row["severity"],
            }
            for row in rows
        ]


class AISummaryRepository:
    def __init__(self, conn) -> None:
        self.conn = conn

    def get_cached_summary(self, project_id: int, model_name: str, context_hash: str) -> Optional[AISummary]:
        row = self.conn.execute(
            """
            SELECT * FROM project_ai_summaries
            WHERE project_id = ? AND model_name = ? AND context_hash = ?
            ORDER BY generated_at DESC LIMIT 1
            """,
            (project_id, model_name, context_hash),
        ).fetchone()
        if not row:
            return None
        return self._row_to_summary(row)

    def get_latest_summary(self, project_id: int) -> Optional[AISummary]:
        row = self.conn.execute(
            """
            SELECT * FROM project_ai_summaries
            WHERE project_id = ?
            ORDER BY generated_at DESC LIMIT 1
            """,
            (project_id,),
        ).fetchone()
        if not row:
            return None
        return self._row_to_summary(row)

    def list_latest_by_project_ids(self, project_ids: List[int]) -> dict[int, AISummary]:
        if not project_ids:
            return {}
        placeholders = ",".join(["?"] * len(project_ids))
        rows = self.conn.execute(
            f"""
            SELECT * FROM project_ai_summaries
            WHERE project_id IN ({placeholders})
            ORDER BY project_id, generated_at DESC
            """,
            project_ids,
        ).fetchall()
        result: dict[int, AISummary] = {}
        for row in rows:
            pid = row["project_id"]
            if pid not in result:
                result[pid] = self._row_to_summary(row)
        return result

    def save_summary(self, summary: AISummary, commit: bool = True) -> None:
        self.conn.execute(
            """
            INSERT OR IGNORE INTO project_ai_summaries (
                project_id, model_name, short_summary, technical_summary,
                probable_purpose, detected_stack, maturity_level, warnings_json,
                suggested_next_steps_json, generated_at, context_hash
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                summary.project_id,
                summary.model_name,
                summary.short_summary,
                summary.technical_summary,
                summary.probable_purpose,
                summary.detected_stack,
                summary.maturity_level,
                json.dumps(summary.warnings, ensure_ascii=False),
                json.dumps(summary.suggested_next_steps, ensure_ascii=False),
                summary.generated_at,
                summary.context_hash,
            ),
        )
        if commit:
            self.conn.commit()

    def _row_to_summary(self, row) -> AISummary:
        return AISummary(
            id=row["id"],
            project_id=row["project_id"],
            model_name=row["model_name"],
            short_summary=row["short_summary"],
            technical_summary=row["technical_summary"],
            probable_purpose=row["probable_purpose"],
            detected_stack=row["detected_stack"],
            maturity_level=row["maturity_level"],
            warnings=json.loads(row["warnings_json"] or "[]"),
            suggested_next_steps=json.loads(row["suggested_next_steps_json"] or "[]"),
            generated_at=row["generated_at"],
            context_hash=row["context_hash"],
        )


class ProjectExplanationRepository:
    def __init__(self, conn) -> None:
        self.conn = conn

    def get_cached(self, project_id: int, model_name: str, context_hash: str) -> Optional[ProjectExplanation]:
        row = self.conn.execute(
            """
            SELECT * FROM project_explanations
            WHERE project_id = ? AND model_name = ? AND context_hash = ?
            ORDER BY generated_at DESC LIMIT 1
            """,
            (project_id, model_name, context_hash),
        ).fetchone()
        if not row:
            return None
        return self._row_to_explanation(row)

    def get_latest(self, project_id: int) -> Optional[ProjectExplanation]:
        row = self.conn.execute(
            """
            SELECT * FROM project_explanations
            WHERE project_id = ?
            ORDER BY generated_at DESC LIMIT 1
            """,
            (project_id,),
        ).fetchone()
        if not row:
            return None
        return self._row_to_explanation(row)

    def save(self, explanation: ProjectExplanation) -> None:
        self.conn.execute(
            """
            INSERT INTO project_explanations (
                project_id, model_name, overview, probable_purpose, detected_stack,
                project_structure, key_files_json, entrypoint, local_run, watchouts_json,
                next_steps_json, generated_at, context_hash, status, error_message
            ) VALUES (
                :project_id, :model_name, :overview, :probable_purpose, :detected_stack,
                :project_structure, :key_files_json, :entrypoint, :local_run, :watchouts_json,
                :next_steps_json, :generated_at, :context_hash, :status, :error_message
            )
            """,
            {
                "project_id": explanation.project_id,
                "model_name": explanation.model_name,
                "overview": explanation.overview,
                "probable_purpose": explanation.probable_purpose,
                "detected_stack": explanation.detected_stack,
                "project_structure": explanation.project_structure,
                "key_files_json": json.dumps(explanation.key_files),
                "entrypoint": explanation.entrypoint,
                "local_run": explanation.local_run,
                "watchouts_json": json.dumps(explanation.watchouts),
                "next_steps_json": json.dumps(explanation.next_steps),
                "generated_at": explanation.generated_at,
                "context_hash": explanation.context_hash,
                "status": explanation.status,
                "error_message": explanation.error_message,
            },
        )
        self.conn.commit()

    def _row_to_explanation(self, row) -> ProjectExplanation:
        return ProjectExplanation(
            id=row["id"],
            project_id=row["project_id"],
            model_name=row["model_name"],
            overview=row["overview"],
            probable_purpose=row["probable_purpose"],
            detected_stack=row["detected_stack"],
            project_structure=row["project_structure"],
            key_files=json.loads(row["key_files_json"] or "[]"),
            entrypoint=row["entrypoint"],
            local_run=row["local_run"],
            watchouts=json.loads(row["watchouts_json"] or "[]"),
            next_steps=json.loads(row["next_steps_json"] or "[]"),
            generated_at=row["generated_at"],
            context_hash=row["context_hash"],
            status=row["status"],
            error_message=row["error_message"],
        )
