import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pyscope.core.database import Database
from pyscope.core.models import Project, Dependency, Anomaly, AISummary, ProjectExplanation
from pyscope.core.repositories import (
    ProjectRepository,
    DependencyRepository,
    AnomalyRepository,
    AISummaryRepository,
    ProjectExplanationRepository,
)


class TestRepositories(unittest.TestCase):
    def test_project_and_related_tables(self):
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "pyscope.db"
            db = Database(db_path)
            try:
                conn = db.connection()
                project_repo = ProjectRepository(conn)
                dep_repo = DependencyRepository(conn)
                anomaly_repo = AnomalyRepository(conn)
                summary_repo = AISummaryRepository(conn)
                explanation_repo = ProjectExplanationRepository(conn)

                project = Project(
                    id=None,
                    name="demo",
                    path=str(Path(tmp) / "demo"),
                    root_dir=str(Path(tmp)),
                    is_missing=False,
                    project_type="projet FastAPI",
                    probable_entrypoint="main.py",
                    git_branch="main",
                    has_venv=True,
                    has_requirements=True,
                    has_pyproject=False,
                    has_pipfile=False,
                    has_poetry_lock=False,
                    has_git=True,
                    has_readme=True,
                    has_env_file=False,
                    has_env_example=True,
                    has_dockerfile=False,
                    has_docker_compose=False,
                    has_manage_py=False,
                    has_package_json=False,
                    has_tests=True,
                    file_count=10,
                    python_file_count=5,
                    total_size_bytes=1234,
                    last_modified_at=None,
                    last_scanned_at=None,
                    health_score=80,
                    health_status="Bon",
                    user_status=None,
                    favorite=False,
                    user_note=None,
                )
                project_id = project_repo.upsert_project(project)

                deps = [
                    Dependency(None, project_id, "fastapi", "fastapi==0.110", "requirements.txt"),
                    Dependency(None, project_id, "uvicorn", "uvicorn==0.29", "requirements.txt"),
                ]
                dep_repo.replace_dependencies(project_id, deps)

                anomalies = [
                    Anomaly(None, project_id, "README manquant", "low"),
                ]
                anomaly_repo.replace_anomalies(project_id, anomalies)

                summary = AISummary(
                    id=None,
                    project_id=project_id,
                    model_name="qwen2.5-coder",
                    short_summary="ok",
                    technical_summary="tech",
                    probable_purpose="purpose",
                    detected_stack="Python, FastAPI",
                    maturity_level="early",
                    warnings=["warn"],
                    suggested_next_steps=["step"],
                    generated_at="2026-03-09T00:00:00+00:00",
                    context_hash="abc",
                )
                summary_repo.save_summary(summary)

                explanation = ProjectExplanation(
                    id=None,
                    project_id=project_id,
                    model_name="qwen2.5-coder",
                    overview="Vue d'ensemble",
                    probable_purpose="Objectif",
                    detected_stack="Python, FastAPI",
                    project_structure="Structure",
                    key_files=["main.py", "app/"],
                    entrypoint="main.py",
                    local_run="uvicorn main:app",
                    watchouts=["Config manquante"],
                    next_steps=["Ajouter tests"],
                    generated_at="2026-03-09T00:00:00+00:00",
                    context_hash="exp-hash",
                    status="success",
                    error_message=None,
                )
                explanation_repo.save(explanation)

                loaded = project_repo.get_project(project_id)
                self.assertIsNotNone(loaded)
                self.assertEqual(loaded.root_dir, str(Path(tmp)))
                self.assertFalse(loaded.is_missing)

                self.assertEqual(len(dep_repo.list_dependencies(project_id)), 2)
                self.assertEqual(len(anomaly_repo.list_anomalies(project_id)), 1)
                self.assertIsNotNone(summary_repo.get_latest_summary(project_id))
                self.assertIsNotNone(explanation_repo.get_latest(project_id))
            finally:
                db.close()

    def test_mark_missing(self):
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "pyscope.db"
            db = Database(db_path)
            try:
                conn = db.connection()
                project_repo = ProjectRepository(conn)

                root = str(Path(tmp) / "root")
                a_path = str(Path(root) / "A")
                b_path = str(Path(root) / "B")

                for p in [a_path, b_path]:
                    project = Project(
                        id=None,
                        name=Path(p).name,
                        path=p,
                        root_dir=root,
                        is_missing=False,
                        project_type=None,
                        probable_entrypoint=None,
                        git_branch=None,
                        has_venv=False,
                        has_requirements=False,
                        has_pyproject=False,
                        has_pipfile=False,
                        has_poetry_lock=False,
                        has_git=False,
                        has_readme=False,
                        has_env_file=False,
                        has_env_example=False,
                        has_dockerfile=False,
                        has_docker_compose=False,
                        has_manage_py=False,
                        has_package_json=False,
                        has_tests=False,
                        file_count=0,
                        python_file_count=0,
                        total_size_bytes=0,
                        last_modified_at=None,
                        last_scanned_at=None,
                        health_score=0,
                        health_status=None,
                        user_status=None,
                        favorite=False,
                        user_note=None,
                    )
                    project_repo.upsert_project(project)

                project_repo.mark_missing_by_root(root, {a_path})
                rows = project_repo.list_projects(root)
                missing_map = {p.path: p.is_missing for p in rows}
                self.assertFalse(missing_map[a_path])
                self.assertTrue(missing_map[b_path])
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
