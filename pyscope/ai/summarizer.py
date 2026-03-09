from __future__ import annotations

import json
import logging
from typing import Dict, List, Optional, Tuple

from pyscope.ai.context_builder import build_context
from pyscope.ai.ollama_client import OllamaClient
from pyscope.ai.prompts import SUMMARY_PROMPT
from pyscope.core.models import AISummary
from pyscope.utils.datetime_utils import iso_now

logger = logging.getLogger(__name__)


class ProjectSummarizer:
    def __init__(self, client: OllamaClient, model_name: str) -> None:
        self.client = client
        self.model_name = model_name

    def build_context(self, project_path, analysis: Dict[str, object], dependencies: List[Dict[str, str]]) -> Tuple[str, str]:
        return build_context(project_path, analysis, dependencies)

    def generate_summary(
        self,
        project_id: int,
        project_path,
        analysis: Dict[str, object],
        dependencies: List[Dict[str, str]],
    ) -> Tuple[str, Optional[AISummary]]:
        context, context_hash = self.build_context(project_path, analysis, dependencies)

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

        summary = AISummary(
            id=None,
            project_id=project_id,
            model_name=self.model_name,
            short_summary=parsed.get("short_summary"),
            technical_summary=parsed.get("technical_summary"),
            probable_purpose=parsed.get("probable_purpose"),
            detected_stack=parsed.get("detected_stack"),
            maturity_level=parsed.get("maturity_level"),
            warnings=parsed.get("warnings") or [],
            suggested_next_steps=parsed.get("suggested_next_steps") or [],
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
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        logger.warning("Failed to parse Ollama JSON response")
        return None
