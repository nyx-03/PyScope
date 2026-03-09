from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, List


@dataclass
class Project:
    id: Optional[int]
    name: str
    path: str
    root_dir: Optional[str]
    is_missing: bool
    project_type: Optional[str]
    probable_entrypoint: Optional[str]
    git_branch: Optional[str]
    has_venv: bool
    has_requirements: bool
    has_pyproject: bool
    has_pipfile: bool
    has_poetry_lock: bool
    has_git: bool
    has_readme: bool
    has_env_file: bool
    has_env_example: bool
    has_dockerfile: bool
    has_docker_compose: bool
    has_manage_py: bool
    has_package_json: bool
    has_tests: bool
    file_count: int
    python_file_count: int
    total_size_bytes: int
    last_modified_at: Optional[str]
    last_scanned_at: Optional[str]
    health_score: int
    health_status: Optional[str]
    user_status: Optional[str]
    favorite: bool
    user_note: Optional[str]


@dataclass
class Dependency:
    id: Optional[int]
    project_id: int
    dependency_name: str
    raw_line: str
    source_file: str


@dataclass
class Anomaly:
    id: Optional[int]
    project_id: int
    message: str
    severity: str


@dataclass
class AISummary:
    id: Optional[int]
    project_id: int
    model_name: str
    short_summary: Optional[str]
    technical_summary: Optional[str]
    probable_purpose: Optional[str]
    detected_stack: Optional[str]
    maturity_level: Optional[str]
    warnings: List[str]
    suggested_next_steps: List[str]
    generated_at: Optional[str]
    context_hash: Optional[str]


@dataclass
class ProjectExplanation:
    id: Optional[int]
    project_id: int
    model_name: str
    overview: Optional[str]
    probable_purpose: Optional[str]
    detected_stack: Optional[str]
    project_structure: Optional[str]
    key_files: List[str]
    entrypoint: Optional[str]
    local_run: Optional[str]
    watchouts: List[str]
    next_steps: List[str]
    generated_at: Optional[str]
    context_hash: Optional[str]
    status: Optional[str]
    error_message: Optional[str]
