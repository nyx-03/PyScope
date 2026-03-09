from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from pyscope.config import get_config
from pyscope.core.database import Database
from pyscope.core.services import ProjectService
from pyscope.ai.ollama_client import OllamaClient
from pyscope.ai.summarizer import ProjectSummarizer
from pyscope.ai.explainer import ProjectExplainer
from pyscope.ai.prereq_service import OllamaPrereqService
from pyscope.logging_config import setup_logging
from pyscope.ui.main_window import MainWindow
from pyscope.ui.styles import APP_STYLESHEET


def main() -> int:
    config = get_config()
    setup_logging(Path("./data/pyscope.log"))

    db = Database(config.database_path)
    client = OllamaClient(config.ollama_base_url, timeout=config.ollama_timeout)
    summarizer = ProjectSummarizer(
        client,
        config.ollama_model,
        enabled=config.ai_enabled,
        max_context_chars=config.ai_max_context_chars,
    )
    explainer = ProjectExplainer(
        client,
        config.ollama_model,
        enabled=config.ai_enabled,
        max_context_chars=max(config.ai_max_context_chars, 8000),
    )
    service = ProjectService(db, summarizer, explainer)
    prereq_service = OllamaPrereqService(client, config.ollama_required_models)

    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLESHEET)

    window = MainWindow(service, prereq_service, config.root_projects_dir)
    window.show()

    exit_code = app.exec()
    db.close()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
