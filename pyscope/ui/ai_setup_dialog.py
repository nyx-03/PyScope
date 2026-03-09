from __future__ import annotations

from typing import Callable, Optional

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QHBoxLayout,
    QPushButton,
    QTextEdit,
)
from PySide6.QtCore import QUrl

from pyscope.ai.prereq_service import OllamaPrereqService, OllamaPrereqStatus
from pyscope.ui.workers import WorkerThread


OLLAMA_DOWNLOAD_URL = "https://ollama.com/download"


class AISetupDialog(QDialog):
    def __init__(
        self,
        prereq_service: OllamaPrereqService,
        required_models: list[str],
        on_disable_ai: Callable[[], None],
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Configuration IA locale")
        self.setModal(True)
        self.resize(520, 360)

        self.prereq_service = prereq_service
        self.required_models = required_models
        self.on_disable_ai = on_disable_ai
        self._download_worker: Optional[WorkerThread] = None

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        self.title_label = QLabel("Vérification du moteur IA local")
        self.title_label.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.message_label = QLabel("")
        self.message_label.setWordWrap(True)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #9fb3c8;")

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setVisible(False)

        self.btn_install = QPushButton("Installer Ollama")
        self.btn_retry = QPushButton("Réessayer")
        self.btn_continue = QPushButton("Continuer sans IA")
        self.btn_download = QPushButton("Télécharger le modèle")
        self.btn_cancel_download = QPushButton("Annuler le téléchargement")

        buttons_row = QHBoxLayout()
        buttons_row.addWidget(self.btn_install)
        buttons_row.addWidget(self.btn_download)
        buttons_row.addWidget(self.btn_retry)
        buttons_row.addStretch(1)
        buttons_row.addWidget(self.btn_cancel_download)
        buttons_row.addWidget(self.btn_continue)

        layout.addWidget(self.title_label)
        layout.addWidget(self.message_label)
        layout.addWidget(self.status_label)
        layout.addWidget(self.log_box)
        layout.addLayout(buttons_row)

        self.btn_install.clicked.connect(self._open_ollama_download)
        self.btn_retry.clicked.connect(self.run_check)
        self.btn_continue.clicked.connect(self._continue_without_ai)
        self.btn_download.clicked.connect(self._download_model)
        self.btn_cancel_download.clicked.connect(self._cancel_download)

        self._set_buttons(install=False, download=False, retry=False, continue_btn=False, cancel_dl=False)

    def run_check(self) -> None:
        self.message_label.setText("Vérification en cours…")
        self.status_label.setText("")
        self.log_box.clear()
        self.log_box.setVisible(False)
        self._set_buttons(install=False, download=False, retry=False, continue_btn=False, cancel_dl=False)

        def task():
            return self.prereq_service.check_status()

        self._worker = WorkerThread(task)
        self._worker.finished.connect(self._on_check_done)
        self._worker.failed.connect(self._on_check_failed)
        self._worker.start()

    def _on_check_done(self, status: OllamaPrereqStatus) -> None:
        if not status.installed:
            self.message_label.setText("Le moteur IA local n’est pas installé.")
            self.status_label.setText("Installez Ollama pour activer les fonctions IA.")
            self._set_buttons(install=True, download=False, retry=True, continue_btn=True, cancel_dl=False)
            return
        if not status.reachable:
            self.message_label.setText("Ollama est installé mais ne répond pas.")
            self.status_label.setText("Assurez-vous que le service local est démarré.")
            self._set_buttons(install=False, download=False, retry=True, continue_btn=True, cancel_dl=False)
            return
        if status.missing_models:
            model_list = ", ".join(status.missing_models)
            self.message_label.setText("Le modèle requis n’est pas encore téléchargé.")
            self.status_label.setText(f"Modèle attendu : {model_list}")
            self._set_buttons(install=False, download=True, retry=True, continue_btn=True, cancel_dl=False)
            return
        self.message_label.setText("Tout est prêt. L’IA locale est disponible.")
        self.status_label.setText("Vous pouvez utiliser toutes les fonctionnalités IA.")
        self._set_buttons(install=False, download=False, retry=False, continue_btn=False, cancel_dl=False)
        QTimer.singleShot(600, self.accept)

    def _on_check_failed(self, message: str) -> None:
        self.message_label.setText("Impossible de vérifier l’IA locale.")
        self.status_label.setText(message)
        self._set_buttons(install=False, download=False, retry=True, continue_btn=True, cancel_dl=False)

    def _download_model(self) -> None:
        if not self.required_models:
            return
        model = self.required_models[0]
        self.message_label.setText("Téléchargement du modèle en cours…")
        self.status_label.setText(model)
        self.log_box.clear()
        self.log_box.setVisible(True)
        self._set_buttons(install=False, download=False, retry=False, continue_btn=False, cancel_dl=True)

        def progress(line: str) -> None:
            self.log_box.append(line)
            if line:
                self.status_label.setText(line)

        def task(cancelled=None):
            return self.prereq_service.pull_model(model, progress_cb=progress, cancelled=cancelled)

        self._download_worker = WorkerThread(task)
        self._download_worker.finished.connect(self._on_download_done)
        self._download_worker.failed.connect(self._on_download_failed)
        self._download_worker.start()

    def _on_download_done(self, result: dict) -> None:
        status = result.get("status")
        if status == "success":
            self.message_label.setText("Modèle téléchargé avec succès.")
            self.status_label.setText("Vérification finale…")
            self._set_buttons(install=False, download=False, retry=False, continue_btn=False, cancel_dl=False)
            self.run_check()
            return
        if status == "cancelled":
            self.message_label.setText("Téléchargement annulé.")
        else:
            self.message_label.setText("Le téléchargement a échoué.")
        self.status_label.setText(result.get("message", ""))
        self._set_buttons(install=False, download=True, retry=True, continue_btn=True, cancel_dl=False)

    def _on_download_failed(self, message: str) -> None:
        self.message_label.setText("Le téléchargement a échoué.")
        self.status_label.setText(message)
        self._set_buttons(install=False, download=True, retry=True, continue_btn=True, cancel_dl=False)

    def _cancel_download(self) -> None:
        if self._download_worker:
            self._download_worker.cancel()
            self.status_label.setText("Annulation en cours…")

    def _continue_without_ai(self) -> None:
        self.on_disable_ai()
        self.accept()

    def _open_ollama_download(self) -> None:
        QDesktopServices.openUrl(QUrl(OLLAMA_DOWNLOAD_URL))

    def _set_buttons(
        self,
        install: bool,
        download: bool,
        retry: bool,
        continue_btn: bool,
        cancel_dl: bool,
    ) -> None:
        self.btn_install.setVisible(install)
        self.btn_download.setVisible(download)
        self.btn_retry.setVisible(retry)
        self.btn_continue.setVisible(continue_btn)
        self.btn_cancel_download.setVisible(cancel_dl)
