from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple, Any

from pyscope.ai.context_builder import build_explanation_context
from pyscope.ai.ollama_client import OllamaClient
from pyscope.ai.prompts import EXPLANATION_PROMPT
from pyscope.ai.response_utils import parse_json_response
from pyscope.core.models import ProjectExplanation
from pyscope.utils.datetime_utils import iso_now

logger = logging.getLogger(__name__)


class ProjectExplainer:
    def __init__(self, client: OllamaClient, model_name: str, enabled: bool = True, max_context_chars: int = 8000) -> None:
        self.client = client
        self.model_name = model_name
        self.enabled = enabled
        self.max_context_chars = max_context_chars

    def build_context(self, project_path, analysis: Dict[str, object], dependencies: List[Dict[str, str]]) -> Tuple[str, str]:
        return build_explanation_context(project_path, analysis, dependencies, max_chars=self.max_context_chars)

    def generate_explanation(
        self,
        project_id: int,
        project_path,
        analysis: Dict[str, object],
        dependencies: List[Dict[str, str]],
        force: bool = False,
    ) -> Tuple[str, Optional[ProjectExplanation]]:
        context, context_hash = self.build_context(project_path, analysis, dependencies)

        if not self.enabled:
            return context_hash, _error_explanation(project_id, self.model_name, context_hash, "IA désactivée")
        if not self.client.is_available():
            return context_hash, _error_explanation(project_id, self.model_name, context_hash, "Ollama indisponible")
        if not self.client.has_model(self.model_name):
            return context_hash, _error_explanation(
                project_id, self.model_name, context_hash, f"Modèle manquant ({self.model_name})"
            )

        prompt = EXPLANATION_PROMPT.format(context=context)
        response = self.client.generate(self.model_name, prompt)
        if not response:
            return context_hash, _error_explanation(project_id, self.model_name, context_hash, "Réponse IA vide")

        parsed = parse_json_response(response)
        if not parsed:
            return context_hash, _error_explanation(project_id, self.model_name, context_hash, "Réponse IA invalide")

        validated = _validate_explanation_payload(parsed)
        if not validated:
            return context_hash, _error_explanation(project_id, self.model_name, context_hash, "Réponse IA non conforme")

        explanation = ProjectExplanation(
            id=None,
            project_id=project_id,
            model_name=self.model_name,
            overview=validated.get("overview"),
            probable_purpose=validated.get("probable_purpose"),
            detected_stack=validated.get("detected_stack"),
            project_structure=validated.get("project_structure"),
            key_files=validated.get("key_files") or [],
            entrypoint=validated.get("entrypoint"),
            local_run=validated.get("local_run"),
            watchouts=validated.get("watchouts") or [],
            next_steps=validated.get("next_steps") or [],
            generated_at=iso_now(),
            context_hash=context_hash,
            status="success",
            error_message=None,
        )
        return context_hash, explanation


def _error_explanation(project_id: int, model_name: str, context_hash: str, message: str) -> ProjectExplanation:
    return ProjectExplanation(
        id=None,
        project_id=project_id,
        model_name=model_name,
        overview=None,
        probable_purpose=None,
        detected_stack=None,
        project_structure=None,
        key_files=[],
        entrypoint=None,
        local_run=None,
        watchouts=[],
        next_steps=[],
        generated_at=iso_now(),
        context_hash=context_hash,
        status="error",
        error_message=message,
    )


def _validate_explanation_payload(payload: Dict[str, Any]) -> Optional[Dict[str, object]]:
    max_field = 6000
    max_list_items = 25
    required = [
        "overview",
        "probable_purpose",
        "detected_stack",
        "project_structure",
        "key_files",
        "entrypoint",
        "local_run",
        "watchouts",
        "next_steps",
    ]
    if not all(key in payload for key in required):
        return None

    for key in ["overview", "probable_purpose", "project_structure", "entrypoint", "local_run"]:
        value = payload.get(key)
        payload[key] = str(value).strip() if value is not None else ""
        if len(payload[key]) > max_field:
            payload[key] = payload[key][: max_field - 3] + "..."

    stack = payload.get("detected_stack")
    if isinstance(stack, list):
        stack = ", ".join(str(s) for s in stack)
    payload["detected_stack"] = str(stack).strip() if stack is not None else ""

    for list_key in ["key_files", "watchouts", "next_steps"]:
        items = payload.get(list_key)
        if not isinstance(items, list):
            items = [str(items)] if items else []
        payload[list_key] = [str(x).strip() for x in items if str(x).strip()][:max_list_items]

    return payload
