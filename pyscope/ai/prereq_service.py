from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from typing import Callable, Optional

from pyscope.ai.ollama_client import OllamaClient


@dataclass
class OllamaPrereqStatus:
    installed: bool
    reachable: bool
    missing_models: list[str]
    models: list[str]
    error: Optional[str] = None


class OllamaPrereqService:
    def __init__(self, client: OllamaClient, required_models: list[str]) -> None:
        self.client = client
        self.required_models = required_models

    def is_installed(self) -> bool:
        return shutil.which("ollama") is not None

    def check_status(self) -> OllamaPrereqStatus:
        if not self.is_installed():
            return OllamaPrereqStatus(
                installed=False,
                reachable=False,
                missing_models=self.required_models,
                models=[],
                error="Ollama non installé",
            )
        reachable = self.client.is_available()
        if not reachable:
            return OllamaPrereqStatus(
                installed=True,
                reachable=False,
                missing_models=self.required_models,
                models=[],
                error="Ollama non accessible",
            )
        models = self.client.list_models()
        missing = [m for m in self.required_models if not any(m in name for name in models)]
        return OllamaPrereqStatus(
            installed=True,
            reachable=True,
            missing_models=missing,
            models=models,
            error=None,
        )

    def pull_model(
        self,
        model: str,
        progress_cb: Optional[Callable[[str], None]] = None,
        cancelled=None,
    ) -> dict:
        if not self.is_installed():
            return {"status": "error", "message": "Ollama non installé"}
        try:
            proc = subprocess.Popen(
                ["ollama", "pull", model],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
        except OSError:
            return {"status": "error", "message": "Impossible de lancer Ollama"}

        if proc.stdout:
            for line in proc.stdout:
                if cancelled is not None and cancelled.is_set():
                    proc.terminate()
                    return {"status": "cancelled", "message": "Téléchargement annulé"}
                if progress_cb:
                    progress_cb(line.strip())

        exit_code = proc.wait()
        if exit_code != 0:
            return {"status": "error", "message": f"Téléchargement échoué (code {exit_code})"}
        return {"status": "success", "message": "Modèle téléchargé"}
