from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from pyscope.core.database import Database
from pyscope.core.models import Project, Dependency, Anomaly, AISummary
from pyscope.core.repositories import (
    ProjectRepository,
    DependencyRepository,
    AnomalyRepository,
    AISummaryRepository,
)
from pyscope.scanner.discovery import discover_projects
from pyscope.scanner.analyzer import analyze_project
from pyscope.scanner.dependency_parser import parse_dependencies
from pyscope.scanner.project_classifier import classify_project
from pyscope.scanner.health import compute_health
from pyscope.scanner.anomalies import detect_anomalies
from pyscope.ai.summarizer import ProjectSummarizer
from pyscope.utils.datetime_utils import iso_now


logger = logging.getLogger(__name__)

ProgressCallback = Callable[[int, int, str], None]


class ProjectService:
    def __init__(self, db: Database, summarizer: ProjectSummarizer) -> None:
        self.db = db
        self.project_repo = ProjectRepository(db.connection())
        self.dependency_repo = DependencyRepository(db.connection())
        self.anomaly_repo = AnomalyRepository(db.connection())
        self.summary_repo = AISummaryRepository(db.connection())
        self.summarizer = summarizer

    def list_projects(self) -> List[Project]:
        return self.project_repo.list_projects()

    def get_project_detail(self, project_id: int) -> Tuple[Optional[Project], List[Dependency], List[Anomaly], Optional[AISummary]]:
        project = self.project_repo.get_project(project_id)
        if not project:
            return None, [], [], None
        deps = self.dependency_repo.list_dependencies(project_id)
        anomalies = self.anomaly_repo.list_anomalies(project_id)
        summary = self.summary_repo.get_latest_summary(project_id)
        return project, deps, anomalies, summary

    def update_user_fields(self, project_id: int, user_status: Optional[str], user_note: Optional[str], favorite: Optional[bool]) -> None:
        self.project_repo.update_user_fields(project_id, user_status, user_note, favorite)

    def scan_all(self, root_dir: Path, progress: Optional[ProgressCallback] = None) -> List[Project]:
        project_paths = discover_projects(root_dir)
        total = len(project_paths)
        results: List[Project] = []
        for idx, project_path in enumerate(project_paths, start=1):
            if progress:
                progress(idx, total, f"Analyzing {project_path.name}...")
            project = self._analyze_and_store(project_path)
            results.append(project)
        if progress:
            progress(total, total, "Scan complete")
        return results

    def rescan_project(self, project_path: Path) -> Project:
        return self._analyze_and_store(project_path)

    def regenerate_ai_summary(self, project_id: int) -> Optional[AISummary]:
        project = self.project_repo.get_project(project_id)
        if not project:
            return None
        deps = self.dependency_repo.list_dependencies(project_id)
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
        cached = self.summary_repo.get_cached_summary(project_id, self.summarizer.model_name, context_hash)
        if cached:
            return cached
        _, summary = self.summarizer.generate_summary(project_id, Path(project.path), analysis, dep_dicts)
        if summary:
            self.summary_repo.save_summary(summary)
        return summary

    def _analyze_and_store(self, project_path: Path) -> Project:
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

        project_id = self.project_repo.upsert_project(project)
        project.id = project_id

        dep_models = [
            Dependency(
                id=None,
                project_id=project_id,
                dependency_name=dep["name"],
                raw_line=dep["raw"],
                source_file=dep["source"],
            )
            for dep in deps
        ]
        self.dependency_repo.replace_dependencies(project_id, dep_models)

        anomaly_models = [
            Anomaly(id=None, project_id=project_id, message=a["message"], severity=a["severity"])
            for a in anomalies
        ]
        self.anomaly_repo.replace_anomalies(project_id, anomaly_models)

        _, context_hash = self.summarizer.build_context(project_path, analysis, deps)
        cached = self.summary_repo.get_cached_summary(project_id, self.summarizer.model_name, context_hash)
        if cached:
            logger.info("Using cached AI summary for %s", project.name)
        else:
            _, summary = self.summarizer.generate_summary(project_id, project_path, analysis, deps)
            if summary:
                self.summary_repo.save_summary(summary)

        return project
