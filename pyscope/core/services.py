from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from pyscope.core.database import Database
from pyscope.core.models import Project, Dependency, Anomaly, AISummary, ProjectExplanation
from pyscope.core.repositories import (
    ProjectRepository,
    DependencyRepository,
    AnomalyRepository,
    AISummaryRepository,
    ProjectExplanationRepository,
)
from pyscope.scanner.discovery import discover_projects
from pyscope.scanner.analyzer import analyze_project
from pyscope.scanner.dependency_parser import parse_dependencies
from pyscope.scanner.project_classifier import classify_project
from pyscope.scanner.health import compute_health
from pyscope.scanner.anomalies import detect_anomalies
from pyscope.ai.summarizer import ProjectSummarizer
from pyscope.ai.explainer import ProjectExplainer
from pyscope.utils.datetime_utils import iso_now


logger = logging.getLogger(__name__)

ProgressCallback = Callable[[int, int, str], None]


class ProjectService:
    def __init__(self, db: Database, summarizer: ProjectSummarizer, explainer: ProjectExplainer) -> None:
        self.db = db
        self.summarizer = summarizer
        self.explainer = explainer

    def list_projects(self, root_dir: Optional[Path] = None) -> List[Project]:
        project_repo = ProjectRepository(self.db.connection())
        return project_repo.list_projects(str(root_dir) if root_dir else None)

    def get_project_detail(
        self, project_id: int
    ) -> Tuple[Optional[Project], List[Dependency], List[Anomaly], Optional[AISummary], Optional[ProjectExplanation]]:
        project_repo = ProjectRepository(self.db.connection())
        dependency_repo = DependencyRepository(self.db.connection())
        anomaly_repo = AnomalyRepository(self.db.connection())
        summary_repo = AISummaryRepository(self.db.connection())
        explanation_repo = ProjectExplanationRepository(self.db.connection())
        project = project_repo.get_project(project_id)
        if not project:
            return None, [], [], None, None
        deps = dependency_repo.list_dependencies(project_id)
        anomalies = anomaly_repo.list_anomalies(project_id)
        summary = summary_repo.get_latest_summary(project_id)
        explanation = explanation_repo.get_latest(project_id)
        return project, deps, anomalies, summary, explanation

    def update_user_fields(self, project_id: int, user_status: Optional[str], user_note: Optional[str], favorite: Optional[bool]) -> None:
        project_repo = ProjectRepository(self.db.connection())
        project_repo.update_user_fields(project_id, user_status, user_note, favorite)

    def set_ai_enabled(self, enabled: bool) -> None:
        self.summarizer.enabled = enabled
        self.explainer.enabled = enabled

    def get_latest_summary(self, project_id: int) -> Optional[AISummary]:
        summary_repo = AISummaryRepository(self.db.connection())
        return summary_repo.get_latest_summary(project_id)

    def get_latest_summaries(self, project_ids: List[int]) -> dict[int, AISummary]:
        summary_repo = AISummaryRepository(self.db.connection())
        return summary_repo.list_latest_by_project_ids(project_ids)

    def get_latest_explanation(self, project_id: int) -> Optional[ProjectExplanation]:
        explanation_repo = ProjectExplanationRepository(self.db.connection())
        return explanation_repo.get_latest(project_id)

    def generate_explanation(self, project_id: int, force: bool = False) -> Optional[ProjectExplanation]:
        project_repo = ProjectRepository(self.db.connection())
        dependency_repo = DependencyRepository(self.db.connection())
        explanation_repo = ProjectExplanationRepository(self.db.connection())

        project = project_repo.get_project(project_id)
        if not project:
            return None
        deps = dependency_repo.list_dependencies(project_id)
        dep_dicts = [
            {"name": d.dependency_name, "raw": d.raw_line, "source": d.source_file}
            for d in deps
        ]

        analysis = {
            "name": project.name,
            "project_type": project.project_type,
            "probable_entrypoint": project.probable_entrypoint,
            "has_venv": project.has_venv,
            "has_requirements": project.has_requirements,
            "has_pyproject": project.has_pyproject,
            "has_pipfile": project.has_pipfile,
            "has_poetry_lock": project.has_poetry_lock,
            "has_git": project.has_git,
            "has_readme": project.has_readme,
            "has_env_file": project.has_env_file,
            "has_env_example": project.has_env_example,
            "has_dockerfile": project.has_dockerfile,
            "has_docker_compose": project.has_docker_compose,
            "has_manage_py": project.has_manage_py,
            "has_package_json": project.has_package_json,
            "has_tests": project.has_tests,
        }

        context_hash = None
        if not force:
            _, context_hash = self.explainer.build_context(Path(project.path), analysis, dep_dicts)
            cached = explanation_repo.get_cached(project_id, self.explainer.model_name, context_hash)
            if cached:
                return cached

        context_hash, explanation = self.explainer.generate_explanation(
            project_id, Path(project.path), analysis, dep_dicts, force=force
        )
        if not explanation:
            return None

        explanation_repo.save(explanation)
        return explanation

    def list_all_anomalies(self, root_dir: Path) -> List[dict]:
        anomaly_repo = AnomalyRepository(self.db.connection())
        return anomaly_repo.list_all(str(root_dir))

    def list_all_dependencies(self, root_dir: Path) -> List[dict]:
        dependency_repo = DependencyRepository(self.db.connection())
        return dependency_repo.list_all(str(root_dir))

    def scan_all(
        self,
        root_dir: Path,
        progress: Optional[ProgressCallback] = None,
        max_depth: int = 1,
        excluded_dirs: Optional[List[str]] = None,
        cancelled=None,
    ) -> List[Project]:
        project_paths = discover_projects(root_dir, max_depth=max_depth, extra_ignored=excluded_dirs)
        total = len(project_paths)
        results: List[Project] = []
        for idx, project_path in enumerate(project_paths, start=1):
            if cancelled is not None and cancelled.is_set():
                break
            if progress:
                progress(idx, total, f"Analyzing {project_path.name}...")
            project = self._analyze_and_store(project_path, root_dir)
            results.append(project)
        if progress:
            progress(total, total, "Scan complete")
            self._mark_missing_projects(root_dir, project_paths)
        return results

    def rescan_project(
        self, project_path: Path, root_dir: Optional[Path] = None
    ) -> Project:
        project = self._analyze_and_store(project_path, root_dir)
        if root_dir:
            self._mark_missing_projects(
                root_dir,
                discover_projects(root_dir, max_depth=1, extra_ignored=None),
            )
        return project

    def regenerate_ai_summary(self, project_id: int) -> Optional[AISummary]:
        project_repo = ProjectRepository(self.db.connection())
        dependency_repo = DependencyRepository(self.db.connection())
        summary_repo = AISummaryRepository(self.db.connection())
        project = project_repo.get_project(project_id)
        if not project:
            return None
        deps = dependency_repo.list_dependencies(project_id)
        dep_dicts = [
            {"name": d.dependency_name, "raw": d.raw_line, "source": d.source_file}
            for d in deps
        ]
        analysis = {
            "name": project.name,
            "project_type": project.project_type,
            "probable_entrypoint": project.probable_entrypoint,
        }
        _, context_hash = self.summarizer.build_context(Path(project.path), analysis, dep_dicts)
        cached = summary_repo.get_cached_summary(project_id, self.summarizer.model_name, context_hash)
        if cached:
            return cached
        _, summary = self.summarizer.generate_summary(project_id, Path(project.path), analysis, dep_dicts)
        if summary:
            summary_repo.save_summary(summary)
        return summary

    def _analyze_and_store(self, project_path: Path, root_dir: Optional[Path] = None) -> Project:
        if root_dir is None:
            root_dir = project_path.parent
        analysis = analyze_project(project_path)
        project_type, entrypoint = classify_project(project_path, analysis)
        deps = parse_dependencies(project_path)
        anomalies = detect_anomalies(project_path, analysis, project_type, entrypoint)
        health_score, health_status = compute_health(analysis, project_type, entrypoint, anomalies)

        analysis["project_type"] = project_type
        analysis["probable_entrypoint"] = entrypoint

        project = Project(
            id=None,
            name=analysis["name"],
            path=str(project_path),
            root_dir=str(root_dir),
            is_missing=False,
            project_type=project_type,
            probable_entrypoint=entrypoint,
            git_branch=analysis.get("git_branch"),
            has_venv=analysis["has_venv"],
            has_requirements=analysis["has_requirements"],
            has_pyproject=analysis["has_pyproject"],
            has_pipfile=analysis["has_pipfile"],
            has_poetry_lock=analysis["has_poetry_lock"],
            has_git=analysis["has_git"],
            has_readme=analysis["has_readme"],
            has_env_file=analysis["has_env_file"],
            has_env_example=analysis["has_env_example"],
            has_dockerfile=analysis["has_dockerfile"],
            has_docker_compose=analysis["has_docker_compose"],
            has_manage_py=analysis["has_manage_py"],
            has_package_json=analysis["has_package_json"],
            has_tests=analysis["has_tests"],
            file_count=analysis["file_count"],
            python_file_count=analysis["python_file_count"],
            total_size_bytes=analysis["total_size_bytes"],
            last_modified_at=analysis["last_modified_at"],
            last_scanned_at=iso_now(),
            health_score=health_score,
            health_status=health_status,
            user_status=analysis.get("user_status"),
            favorite=analysis.get("favorite", False),
            user_note=analysis.get("user_note"),
        )

        dep_models = [
            Dependency(
                id=None,
                project_id=0,
                dependency_name=dep["name"],
                raw_line=dep["raw"],
                source_file=dep["source"],
            )
            for dep in deps
        ]

        anomaly_models = [
            Anomaly(id=None, project_id=0, message=a["message"], severity=a["severity"])
            for a in anomalies
        ]

        with self.db.transaction() as conn:
            project_repo = ProjectRepository(conn)
            dependency_repo = DependencyRepository(conn)
            anomaly_repo = AnomalyRepository(conn)

            project_id = project_repo.upsert_project(project, commit=False)
            project.id = project_id

            for dep in dep_models:
                dep.project_id = project_id
            dependency_repo.replace_dependencies(project_id, dep_models, commit=False)

            for anomaly in anomaly_models:
                anomaly.project_id = project_id
            anomaly_repo.replace_anomalies(project_id, anomaly_models, commit=False)

        _, context_hash = self.summarizer.build_context(project_path, analysis, deps)
        summary_repo = AISummaryRepository(self.db.connection())
        cached = summary_repo.get_cached_summary(project_id, self.summarizer.model_name, context_hash)
        if cached:
            logger.info("Using cached AI summary for %s", project.name)
        else:
            _, summary = self.summarizer.generate_summary(project_id, project_path, analysis, deps)
            if summary:
                summary_repo.save_summary(summary)

        return project

    def _mark_missing_projects(self, root_dir: Path, project_paths: List[Path]) -> None:
        project_repo = ProjectRepository(self.db.connection())
        present_paths = {str(p) for p in project_paths}
        project_repo.mark_missing_by_root(str(root_dir), present_paths)
