from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List

from pyscope.utils.file_utils import read_text_safe


def detect_anomalies(
    project_path: Path,
    analysis: Dict[str, object],
    project_type: str,
    entrypoint: str | None,
) -> List[Dict[str, str]]:
    anomalies: List[Dict[str, str]] = []

    if not analysis.get("has_readme"):
        anomalies.append({"message": "README manquant", "severity": "low"})
    if not (analysis.get("has_requirements") or analysis.get("has_pyproject") or analysis.get("has_pipfile")):
        anomalies.append({"message": "Aucun système de dépendances détecté", "severity": "medium"})
    if not analysis.get("has_venv"):
        anomalies.append({"message": "Aucun environnement virtuel détecté", "severity": "low"})
    if analysis.get("has_env_example") and not analysis.get("has_env_file"):
        anomalies.append({"message": ".env.example présent sans .env", "severity": "low"})
    if analysis.get("python_file_count", 0) > 0 and not entrypoint:
        anomalies.append({"message": "Projet Python sans point d'entrée clair", "severity": "medium"})
    if analysis.get("file_count", 0) < 3:
        anomalies.append({"message": "Projet presque vide", "severity": "medium"})

    req_path = project_path / "requirements.txt"
    if req_path.exists():
        content = read_text_safe(req_path).strip()
        if not content:
            anomalies.append({"message": "requirements.txt vide", "severity": "low"})

    if project_type in {"projet Django", "projet Wagtail"}:
        if not (project_path / "settings.py").exists() and not _find_file(project_path, "settings.py"):
            anomalies.append({"message": "Projet Django incomplet (settings.py manquant)", "severity": "high"})
        if not _find_file(project_path, "urls.py"):
            anomalies.append({"message": "urls.py manquant pour un projet Django", "severity": "medium"})

    return anomalies


def _find_file(project_path: Path, filename: str) -> bool:
    for root, _, files in os.walk(project_path):
        if filename in files:
            return True
    return False
