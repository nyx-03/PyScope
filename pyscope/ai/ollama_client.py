from __future__ import annotations

import logging
from typing import Optional

import requests

logger = logging.getLogger(__name__)


class OllamaClient:
    def __init__(self, base_url: str, timeout: int = 120) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def is_available(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def has_model(self, model: str) -> bool:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                return False
            data = response.json()
            models = [m.get("name", "") for m in data.get("models", [])]
            return any(model in name for name in models)
        except requests.RequestException:
            return False
        except ValueError:
            return False

    def list_models(self) -> list[str]:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                return []
            data = response.json()
            return [m.get("name", "") for m in data.get("models", [])]
        except requests.RequestException:
            return []
        except ValueError:
            return []

    def generate(self, model: str, prompt: str) -> Optional[str]:
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
        }
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
            )
            if response.status_code != 200:
                logger.warning("Ollama error %s: %s", response.status_code, response.text)
                return None
            data = response.json()
            return data.get("response")
        except requests.RequestException as exc:
            logger.warning("Ollama request failed: %s", exc)
            return None
        except ValueError:
            return None
