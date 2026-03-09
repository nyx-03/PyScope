from __future__ import annotations

from typing import Dict, List, Tuple


def compute_health(
    analysis: Dict[str, object],
    project_type: str,
    entrypoint: str | None,
    anomalies: List[Dict[str, str]],
) -> Tuple[int, str]:
    score = 0

    weights = {
        "venv": 10,
        "deps": 15,
        "readme": 10,
        "git": 10,
        "entrypoint": 10,
        "tests": 15,
        "docker": 5,
        "pyproject": 5,
        "structure": 10,
        "python": 5,
        "env": 5,
    }

    has_deps = bool(
        analysis.get("has_requirements")
        or analysis.get("has_pyproject")
        or analysis.get("has_pipfile")
        or analysis.get("has_poetry_lock")
    )
    has_env = bool(analysis.get("has_env_file") or analysis.get("has_env_example"))
    has_structure = bool((analysis.get("file_count") or 0) >= 10)
    has_python = bool((analysis.get("python_file_count") or 0) > 0)

    if analysis.get("has_venv"):
        score += weights["venv"]
    if has_deps:
        score += weights["deps"]
    if analysis.get("has_readme"):
        score += weights["readme"]
    if analysis.get("has_git"):
        score += weights["git"]
    if entrypoint:
        score += weights["entrypoint"]
    if analysis.get("has_tests"):
        score += weights["tests"]
    if analysis.get("has_dockerfile") or analysis.get("has_docker_compose"):
        score += weights["docker"]
    if analysis.get("has_pyproject"):
        score += weights["pyproject"]
    if has_structure:
        score += weights["structure"]
    if has_python:
        score += weights["python"]
    if has_env:
        score += weights["env"]

    for anomaly in anomalies:
        severity = anomaly.get("severity", "low")
        if severity == "high":
            score -= 15
        elif severity == "medium":
            score -= 8
        else:
            score -= 4

    score = max(0, min(100, score))

    if score >= 90:
        status = "Excellent"
    elif score >= 75:
        status = "Bon"
    elif score >= 55:
        status = "Moyen"
    elif score >= 35:
        status = "Faible"
    else:
        status = "À revoir"

    return score, status
