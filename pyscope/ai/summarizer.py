from __future__ import annotations

import json
import logging
from typing import Dict, List, Optional, Tuple, Any

from pyscope.ai.context_builder import build_context
from pyscope.ai.ollama_client import OllamaClient
from pyscope.ai.prompts import SUMMARY_PROMPT
from pyscope.core.models import AISummary
from pyscope.utils.datetime_utils import iso_now

logger = logging.getLogger(__name__)


class ProjectSummarizer:
    def __init__(self, client: OllamaClient, model_name: str, enabled: bool = True, max_context_chars: int = 6000) -> None:
        self.client = client
        self.model_name = model_name
        self.enabled = enabled
        self.max_context_chars = max_context_chars

    def build_context(self, project_path, analysis: Dict[str, object], dependencies: List[Dict[str, str]]) -> Tuple[str, str]:
        return build_context(project_path, analysis, dependencies, max_chars=self.max_context_chars)

    def generate_summary(
        self,
        project_id: int,
        project_path,
        analysis: Dict[str, object],
        dependencies: List[Dict[str, str]],
    ) -> Tuple[str, Optional[AISummary]]:
        context, context_hash = self.build_context(project_path, analysis, dependencies)

        if not self.enabled:
            logger.info("AI disabled, skipping summary")
            return context_hash, None
        if not self.client.is_available():
            logger.info("Ollama unavailable, skipping summary")
            return context_hash, None
        if not self.client.has_model(self.model_name):
            logger.info("Model %s not available in Ollama", self.model_name)
            return context_hash, None

        prompt = SUMMARY_PROMPT.format(context=context)
        response = self.client.generate(self.model_name, prompt)
        if not response:
            return context_hash, None

        parsed = _parse_json_response(response)
        if not parsed:
            return context_hash, None
        validated = _validate_summary_payload(parsed)
        if not validated:
            logger.warning("Invalid AI summary payload")
            return context_hash, None

        summary = AISummary(
            id=None,
            project_id=project_id,
            model_name=self.model_name,
            short_summary=validated.get("short_summary"),
            technical_summary=validated.get("technical_summary"),
            probable_purpose=validated.get("probable_purpose"),
            detected_stack=validated.get("detected_stack"),
            maturity_level=validated.get("maturity_level"),
            warnings=validated.get("warnings") or [],
            suggested_next_steps=validated.get("suggested_next_steps") or [],
            generated_at=iso_now(),
            context_hash=context_hash,
        )
        return context_hash, summary


def _parse_json_response(text: str) -> Optional[Dict[str, object]]:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None


def _validate_summary_payload(payload: Dict[str, Any]) -> Optional[Dict[str, object]]:
    max_field = 4000
    max_list_items = 20
    required = [
        "short_summary",
        "technical_summary",
        "probable_purpose",
        "detected_stack",
        "maturity_level",
        "warnings",
        "suggested_next_steps",
    ]
    if not all(key in payload for key in required):
        return None

    maturity = payload.get("maturity_level")
    if maturity not in {"experimental", "early", "stable", "mature"}:
        payload["maturity_level"] = "early"

    warnings = payload.get("warnings")
    if not isinstance(warnings, list):
        payload["warnings"] = [str(warnings)] if warnings else []
    else:
        payload["warnings"] = [str(x) for x in warnings][:max_list_items]

    steps = payload.get("suggested_next_steps")
    if not isinstance(steps, list):
        payload["suggested_next_steps"] = [str(steps)] if steps else []
    else:
        payload["suggested_next_steps"] = [str(x) for x in steps][:max_list_items]

    for key in ["short_summary", "technical_summary", "probable_purpose", "detected_stack"]:
        value = payload.get(key)
        if key == "detected_stack" and isinstance(value, list):
            value = ", ".join(str(v) for v in value)
        payload[key] = str(value).strip() if value is not None else ""
        if len(payload[key]) > max_field:
            payload[key] = payload[key][: max_field - 3] + "..."

    return payload
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        logger.warning("Failed to parse Ollama JSON response")
        return None
