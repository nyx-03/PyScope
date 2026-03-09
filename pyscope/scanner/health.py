from __future__ import annotations

from typing import Dict, List, Tuple


def compute_health(
    analysis: Dict[str, object],
    project_type: str,
    entrypoint: str | None,
    anomalies: List[Dict[str, str]],
) -> Tuple[int, str]:
    score = 0

    if analysis.get("has_venv"):
        score += 10
    if analysis.get("has_requirements") or analysis.get("has_pyproject") or analysis.get("has_pipfile"):
        score += 10
    if analysis.get("has_readme"):
        score += 8
    if analysis.get("has_git"):
        score += 8
    if entrypoint:
        score += 8
    if analysis.get("has_tests"):
        score += 8
    if analysis.get("has_dockerfile") or analysis.get("has_docker_compose"):
        score += 4
    if analysis.get("has_pyproject"):
        score += 4

    for anomaly in anomalies:
        severity = anomaly.get("severity", "low")
        if severity == "high":
            score -= 12
        elif severity == "medium":
            score -= 7
        else:
            score -= 3

    score = max(0, min(100, score))

    if score >= 85:
        status = "Excellent"
    elif score >= 70:
        status = "Bon"
    elif score >= 50:
        status = "Moyen"
    elif score >= 30:
        status = "Faible"
    else:
        status = "À revoir"

    return score, status
