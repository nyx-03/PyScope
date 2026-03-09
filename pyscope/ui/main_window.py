from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from PySide6.QtCore import QSettings, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QWidget,
    QProgressBar,
    QFileDialog,
    QStackedWidget,
)

from pyscope.core.models import Project
from pyscope.core.services import ProjectService
from pyscope.ai.prereq_service import OllamaPrereqService
from pyscope.ui.navigation_sidebar import NavigationSidebar
from pyscope.ui.pages.dashboard_page import DashboardPage
from pyscope.ui.pages.projects_page import ProjectsPage
from pyscope.ui.pages.anomalies_page import AnomaliesPage
from pyscope.ui.pages.dependencies_page import DependenciesPage
from pyscope.ui.pages.ai_page import AIPage
from pyscope.ui.pages.settings_page import SettingsPage
from pyscope.ui.pages.history_page import HistoryPage
from pyscope.ui.dialogs import show_error, show_info
from pyscope.ui.ai_setup_dialog import AISetupDialog
from pyscope.ui.workers import WorkerThread
from pyscope.utils.process_utils import (
    open_in_finder,
    open_in_terminal,
    open_in_vscode,
    open_in_pycharm,
)
from pyscope.config import get_config


class MainWindow(QMainWindow):
    def __init__(self, service: ProjectService, prereq_service: OllamaPrereqService, root_dir: Path) -> None:
        super().__init__()
        self.service = service
        self.prereq_service = prereq_service
        self.settings = QSettings("PyScope", "PyScope")
        self.root_dir = self._load_root_dir(root_dir)
        self.projects: List[Project] = []
        self.current_project: Optional[Project] = None
        self._scan_before_paths: set[str] = set()

        self.setWindowTitle("PyScope")
        self.resize(1200, 760)
        screen = QGuiApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.setGeometry(geo)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        top_bar = QHBoxLayout()
        title = QLabel("PyScope")
        title.setStyleSheet("font-size: 18px; font-weight: 700;")
        self.root_label = QLabel(str(root_dir))
        self.root_label.setStyleSheet("color: #9fb3c8;")
        self.scan_btn = QPushButton("Scanner")
        self.refresh_btn = QPushButton("Actualiser")
        self.settings_btn = QPushButton("Paramètres")
        self.cancel_btn = QPushButton("Annuler")
        self.cancel_btn.setEnabled(False)
        self.ai_status_label = QLabel("")
        self.ai_status_label.setObjectName("AiStatus")
        self.ai_status_label.setStyleSheet("color: #9fb3c8;")
        self.settings_btn.setEnabled(True)

        top_bar.addWidget(title)
        top_bar.addSpacing(12)
        top_bar.addWidget(self.root_label)
        top_bar.addStretch(1)
        top_bar.addWidget(self.scan_btn)
        top_bar.addWidget(self.refresh_btn)
        top_bar.addWidget(self.settings_btn)
        top_bar.addWidget(self.cancel_btn)
        top_bar.addSpacing(8)
        top_bar.addWidget(self.ai_status_label)

        self.sidebar = NavigationSidebar(
            [
                "Dashboard",
                "Projets",
                "Anomalies",
                "Dépendances",
                "IA",
                "Paramètres",
                "Historique",
            ]
        )
        self.stack = QStackedWidget()

        self.dashboard_page = DashboardPage()
        self.projects_page = ProjectsPage()
        self.anomalies_page = AnomaliesPage()
        self.dependencies_page = DependenciesPage()
        self.ai_page = AIPage()
        self.settings_page = SettingsPage()
        self.history_page = HistoryPage()

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.projects_page)
        self.stack.addWidget(self.anomalies_page)
        self.stack.addWidget(self.dependencies_page)
        self.stack.addWidget(self.ai_page)
        self.stack.addWidget(self.settings_page)
        self.stack.addWidget(self.history_page)

        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_label = QLabel("Prêt")

        status_bar = QHBoxLayout()
        status_bar.addWidget(self.progress_label)
        status_bar.addStretch(1)
        status_bar.addWidget(self.progress_bar)

        header = QWidget()
        header.setObjectName("HeaderPanel")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(10, 10, 10, 10)
        header_layout.setSpacing(8)
        header_layout.addLayout(top_bar)

        layout.addWidget(header)

        content = QHBoxLayout()
        content.setSpacing(10)
        content.addWidget(self.sidebar)
        content.addWidget(self.stack, 1)
        layout.addLayout(content)
        layout.addLayout(status_bar)

        self.setCentralWidget(container)

        self.scan_btn.clicked.connect(self.start_scan)
        self.refresh_btn.clicked.connect(self.refresh_list)
        self.settings_btn.clicked.connect(self.open_settings_page)
        self.cancel_btn.clicked.connect(self.cancel_scan)
        self.projects_page.filters.filters_changed.connect(self.apply_filters)
        self.projects_page.project_selected.connect(self.load_project)
        self.projects_page.project_detail_panel.action_requested.connect(self.handle_action)
        self.projects_page.project_detail_panel.note_saved.connect(self.save_note)
        self.projects_page.project_detail_panel.status_changed.connect(self.change_status)
        self.projects_page.project_detail_panel.favorite_toggled.connect(self.toggle_favorite)
        self.dashboard_page.project_selected.connect(self._open_project_from_page)
        self.anomalies_page.project_selected.connect(self._open_project_from_page)
        self.dependencies_page.project_selected.connect(self._open_project_from_page)
        self.ai_page.project_selected.connect(self._open_project_from_page)
        self.settings_page.choose_root_requested.connect(self.choose_root_dir)
        self.settings_page.ai_check_requested.connect(self.run_ai_prereq_dialog)
        self.sidebar.page_changed.connect(self.stack.setCurrentIndex)

        self._update_root_label()
        self._update_ai_status()
        self.refresh_list()

        config = get_config()
        if config.ai_startup_check:
            QTimer.singleShot(200, self.run_ai_prereq_dialog)

    def _load_root_dir(self, fallback: Path) -> Path:
        stored = self.settings.value("root_projects_dir", type=str)
        if stored:
            path = Path(stored).expanduser()
            if path.exists() and path.is_dir():
                return path
        return fallback

    def _update_root_label(self) -> None:
        self.root_label.setText(str(self.root_dir))

    def _update_ai_status(self) -> None:
        if not self.service.summarizer.enabled:
            self.ai_status_label.setText("IA: désactivée")
            self.ai_status_label.setProperty("status", "disabled")
            self.ai_status_label.style().polish(self.ai_status_label)
            return
        available = self.service.summarizer.client.is_available()
        if not available:
            self.ai_status_label.setText("IA: Ollama indisponible")
            self.ai_status_label.setProperty("status", "offline")
            self.ai_status_label.style().polish(self.ai_status_label)
            return
        model_ok = self.service.summarizer.client.has_model(self.service.summarizer.model_name)
        if model_ok:
            self.ai_status_label.setText(f"IA: {self.service.summarizer.model_name} OK")
            self.ai_status_label.setProperty("status", "ok")
        else:
            self.ai_status_label.setText(f"IA: modèle manquant ({self.service.summarizer.model_name})")
            self.ai_status_label.setProperty("status", "missing")
        self.ai_status_label.style().polish(self.ai_status_label)

    def choose_root_dir(self) -> None:
        selected = QFileDialog.getExistingDirectory(
            self,
            "Choisir le dossier à scanner",
            str(self.root_dir),
        )
        if not selected:
            return
        new_path = Path(selected)
        if not new_path.exists() or not new_path.is_dir():
            show_error(self, "Erreur", "Le dossier sélectionné est invalide.")
            return
        self.root_dir = new_path
        self.settings.setValue("root_projects_dir", str(new_path))
        self._update_root_label()
        self.refresh_list()

    def open_settings_page(self) -> None:
        index = self.stack.indexOf(self.settings_page)
        if index >= 0:
            self.stack.setCurrentIndex(index)
            self.sidebar.list.setCurrentRow(index)

    def run_ai_prereq_dialog(self) -> None:
        dialog = AISetupDialog(
            self.prereq_service,
            self.prereq_service.required_models,
            on_disable_ai=self._disable_ai_features,
            parent=self,
        )
        dialog.run_check()
        dialog.exec()
        self._update_ai_status()

    def _disable_ai_features(self) -> None:
        self.service.set_ai_enabled(False)

    def refresh_list(self) -> None:
        self.projects = self.service.list_projects(self.root_dir)
        self.projects_page.filters.update_types([p.project_type for p in self.projects if p.project_type])
        self.dashboard_page.update_projects(self.projects)
        self.anomalies_page.update_anomalies(self.service.list_all_anomalies(self.root_dir))
        self.dependencies_page.update_dependencies(self.service.list_all_dependencies(self.root_dir))
        project_ids = [p.id for p in self.projects if p.id]
        summaries = self.service.get_latest_summaries(project_ids)
        self.ai_page.update_summaries(
            [
                {
                    "project_id": p.id,
                    "project_name": p.name,
                    "short_summary": summaries.get(p.id).short_summary if p.id in summaries else None,
                }
                for p in self.projects
                if p.id and not p.is_missing
            ]
        )
        self.history_page.update_projects(self.projects)
        self.settings_page.update_values(str(self.root_dir))
        self.apply_filters()

    def apply_filters(self) -> None:
        filters = self.projects_page.filters.filters()
        filtered = []
        summary_map = {}
        if filters["stack"]:
            ids = [p.id for p in self.projects if p.id]
            summary_map = self.service.get_latest_summaries(ids)
        for project in self.projects:
            if project.is_missing:
                continue
            if filters["search"] and filters["search"] not in project.name.lower():
                continue
            if filters["type"] != "Tous" and project.project_type != filters["type"]:
                continue
            if filters["health"] != "Tous" and project.health_status != filters["health"]:
                continue
            if filters["favorite"] and not project.favorite:
                continue
            if filters["venv"] and not project.has_venv:
                continue
            if filters["req"] and not project.has_requirements:
                continue
            if filters["readme"] and not project.has_readme:
                continue
            if filters["stack"]:
                summary = summary_map.get(project.id) if project.id else None
                if not summary or filters["stack"] not in (summary.detected_stack or "").lower():
                    continue
            filtered.append(project)

        sort_key = filters.get("sort", "Nom")
        if sort_key == "Dernière modification":
            filtered.sort(key=lambda p: p.last_modified_at or "", reverse=True)
        elif sort_key == "Score de santé":
            filtered.sort(key=lambda p: p.health_score, reverse=True)
        else:
            filtered.sort(key=lambda p: p.name.lower())
        self.projects_page.project_grid_panel.update_projects(filtered)
        self.projects_page.show_grid_view()
        if not filtered:
            self.projects_page.project_detail_panel.clear()
            self.projects_page.project_detail_panel.show_empty_state(self.root_dir)

    def load_project(self, project_id: int) -> None:
        project, deps, anomalies, summary, explanation = self.service.get_project_detail(project_id)
        if not project:
            return
        self.current_project = project
        self.projects_page.project_detail_panel.update_view(project, deps, anomalies, summary, explanation)
        self.projects_page.show_detail_view()

    def _open_project_from_page(self, project_id: int) -> None:
        self.load_project(project_id)
        index = self.stack.indexOf(self.projects_page)
        if index >= 0:
            self.stack.setCurrentIndex(index)
            self.sidebar.list.setCurrentRow(index)
            self.projects_page.show_detail_view()

    def start_scan(self) -> None:
        self._set_busy(True)
        self.progress_label.setText("Scan en cours...")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self._scan_before_paths = {
            p.path for p in self.service.list_projects(self.root_dir) if not p.is_missing
        }
        config = get_config()

        def task(cancelled=None):
            def progress(i: int, total: int, msg: str) -> None:
                self.worker.progress.emit(i, total, msg)
            return self.service.scan_all(
                self.root_dir,
                progress,
                max_depth=config.scan_max_depth,
                excluded_dirs=config.scan_excluded_dirs,
                cancelled=cancelled,
            )

        self.worker = WorkerThread(task)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_scan_finished)
        self.worker.failed.connect(self._on_scan_failed)
        self.worker.cancelled.connect(self._on_scan_cancelled)
        self.worker.start()
        self.cancel_btn.setEnabled(True)
        self._update_ai_status()

    def cancel_scan(self) -> None:
        if hasattr(self, "worker") and self.worker is not None:
            self.worker.cancel()
            self.progress_label.setText("Annulation en cours...")

    def handle_action(self, action: str) -> None:
        if not self.current_project:
            return
        project_path = Path(self.current_project.path)
        if action == "open_folder":
            open_in_finder(project_path)
        elif action == "open_terminal":
            open_in_terminal(project_path)
        elif action == "rescan":
            self._rescan_project(project_path)
        elif action == "regen_ai":
            self._regen_ai_summary()
        elif action == "copy_path":
            QApplication.clipboard().setText(str(project_path))
            show_info(self, "Copié", "Chemin copié dans le presse-papier")
        elif action == "show_deps":
            _, deps, _, _, _ = self.service.get_project_detail(self.current_project.id)
            if deps:
                message = "\n".join([f"- {d.dependency_name} ({d.source_file})" for d in deps])
            else:
                message = "Aucune dépendance détectée"
            show_info(self, "Dépendances", message)
        elif action == "generate_explanation":
            self._generate_explanation(force=False)
        elif action == "regen_explanation":
            self._generate_explanation(force=True)
        elif action == "toggle_favorite":
            new_value = not self.current_project.favorite
            self.toggle_favorite(new_value)
        elif action == "open_vscode":
            open_in_vscode(project_path)
        elif action == "open_pycharm":
            open_in_pycharm(project_path)

    def save_note(self, text: str) -> None:
        if not self.current_project:
            return
        self.service.update_user_fields(self.current_project.id, None, text, None)
        self.refresh_list()
        if self.current_project and self.current_project.id:
            self.load_project(self.current_project.id)

    def change_status(self, status: str) -> None:
        if not self.current_project:
            return
        self.service.update_user_fields(self.current_project.id, status, None, None)
        self.refresh_list()
        if self.current_project and self.current_project.id:
            self.load_project(self.current_project.id)

    def toggle_favorite(self, is_fav: bool) -> None:
        if not self.current_project:
            return
        self.service.update_user_fields(self.current_project.id, None, None, is_fav)
        self.refresh_list()
        if self.current_project and self.current_project.id:
            self.load_project(self.current_project.id)

    def _rescan_project(self, project_path: Path) -> None:
        self._set_busy(True)
        self.progress_label.setText("Analyse en cours...")
        self.progress_bar.setRange(0, 0)

        def task():
            return self.service.rescan_project(project_path, self.root_dir)

        self.worker = WorkerThread(task)
        self.worker.finished.connect(self._on_project_rescanned)
        self.worker.failed.connect(self._on_scan_failed)
        self.worker.start()

    def _regen_ai_summary(self) -> None:
        if not self.current_project:
            return
        self._set_busy(True)
        self.progress_label.setText("Génération IA en cours...")
        self.progress_bar.setRange(0, 0)

        def task():
            return self.service.regenerate_ai_summary(self.current_project.id)

        self.worker = WorkerThread(task)
        self.worker.finished.connect(self._on_ai_regen_done)
        self.worker.failed.connect(self._on_scan_failed)
        self.worker.start()

    def _generate_explanation(self, force: bool) -> None:
        if not self.current_project:
            return
        self._set_busy(True)
        self.projects_page.project_detail_panel.set_explanation_loading(True, "Génération en cours...")
        self.progress_label.setText("Génération explication en cours...")
        self.progress_bar.setRange(0, 0)

        def task():
            return self.service.generate_explanation(self.current_project.id, force=force)

        self.worker = WorkerThread(task)
        self.worker.finished.connect(self._on_explanation_done)
        self.worker.failed.connect(self._on_explanation_failed)
        self.worker.start()

    def _on_progress(self, current: int, total: int, message: str) -> None:
        if total <= 0:
            return
        if message.startswith("Analyzing "):
            message = message.replace("Analyzing ", "Analyse ", 1)
        elif message == "Scan complete":
            message = "Scan terminé"
        self.progress_label.setText(f"{current}/{total} • {message}")
        self.progress_bar.setValue(int((current / total) * 100))

    def _on_scan_finished(self, result) -> None:
        self._set_busy(False)
        self.refresh_list()
        count = len(result) if isinstance(result, list) else 0
        new_count = 0
        updated_count = 0
        if isinstance(result, list):
            new_count = len([p for p in result if p.path not in self._scan_before_paths])
            updated_count = max(0, count - new_count)
        missing_count = len([p for p in self.projects if p.is_missing])
        parts = [f"Scan terminé • {count} analysés"]
        if new_count:
            parts.append(f"+{new_count} nouveaux")
        if updated_count:
            parts.append(f"{updated_count} mis à jour")
        if missing_count:
            parts.append(f"{missing_count} manquants")
        self.progress_label.setText(" • ".join(parts))
        self.progress_bar.setValue(100)
        self.cancel_btn.setEnabled(False)

    def _on_scan_cancelled(self) -> None:
        self._set_busy(False)
        self.progress_label.setText("Scan annulé")
        self.progress_bar.setValue(0)
        self.refresh_list()
        self.cancel_btn.setEnabled(False)

    def _on_project_rescanned(self, project: Project) -> None:
        self._set_busy(False)
        self.progress_label.setText("Analyse terminée")
        self.refresh_list()
        if project and project.id:
            self.load_project(project.id)

    def _on_ai_regen_done(self, summary) -> None:
        self._set_busy(False)
        self.progress_label.setText("Résumé IA mis à jour")
        if self.current_project and self.current_project.id:
            self.load_project(self.current_project.id)

    def _on_explanation_done(self, explanation) -> None:
        self._set_busy(False)
        self.projects_page.project_detail_panel.set_explanation_loading(False, "Explication mise à jour")
        self.progress_label.setText("Explication mise à jour")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100)
        if self.current_project and self.current_project.id:
            self.load_project(self.current_project.id)

    def _on_explanation_failed(self, message: str) -> None:
        self._set_busy(False)
        self.projects_page.project_detail_panel.set_explanation_loading(
            False, "Erreur lors de la génération"
        )
        show_error(self, "Erreur", message)

    def _on_scan_failed(self, message: str) -> None:
        self._set_busy(False)
        show_error(self, "Erreur", message)
        self.cancel_btn.setEnabled(False)

    def _set_busy(self, busy: bool) -> None:
        self.scan_btn.setEnabled(not busy)
        self.refresh_btn.setEnabled(not busy)
        if not busy:
            self.progress_bar.setRange(0, 100)
            self.progress_bar.setValue(0)
