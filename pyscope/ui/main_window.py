from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from PySide6.QtCore import Qt, QSettings
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QWidget,
    QSplitter,
    QProgressBar,
    QFileDialog,
)

from pyscope.core.models import Project
from pyscope.core.services import ProjectService
from pyscope.ui.filters_bar import FiltersBar
from pyscope.ui.project_list_panel import ProjectListPanel
from pyscope.ui.project_detail_panel import ProjectDetailPanel
from pyscope.ui.dialogs import show_error, show_info
from pyscope.ui.workers import WorkerThread
from pyscope.utils.process_utils import (
    open_in_finder,
    open_in_terminal,
    open_in_vscode,
    open_in_pycharm,
)


class MainWindow(QMainWindow):
    def __init__(self, service: ProjectService, root_dir: Path) -> None:
        super().__init__()
        self.service = service
        self.settings = QSettings("PyScope", "PyScope")
        self.root_dir = self._load_root_dir(root_dir)
        self.projects: List[Project] = []
        self.current_project: Optional[Project] = None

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
        self.settings_btn.setEnabled(True)

        top_bar.addWidget(title)
        top_bar.addSpacing(12)
        top_bar.addWidget(self.root_label)
        top_bar.addStretch(1)
        top_bar.addWidget(self.scan_btn)
        top_bar.addWidget(self.refresh_btn)
        top_bar.addWidget(self.settings_btn)

        self.filters = FiltersBar()

        splitter = QSplitter(Qt.Horizontal)
        self.project_list_panel = ProjectListPanel()
        self.project_detail_panel = ProjectDetailPanel()
        splitter.addWidget(self.project_list_panel)
        splitter.addWidget(self.project_detail_panel)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 5)

        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_label = QLabel("Prêt")

        status_bar = QHBoxLayout()
        status_bar.addWidget(self.progress_label)
        status_bar.addStretch(1)
        status_bar.addWidget(self.progress_bar)

        layout.addLayout(top_bar)
        layout.addWidget(self.filters)
        layout.addWidget(splitter)
        layout.addLayout(status_bar)

        self.setCentralWidget(container)

        self.scan_btn.clicked.connect(self.start_scan)
        self.refresh_btn.clicked.connect(self.refresh_list)
        self.settings_btn.clicked.connect(self.choose_root_dir)
        self.filters.filters_changed.connect(self.apply_filters)
        self.project_list_panel.project_selected.connect(self.load_project)
        self.project_detail_panel.action_requested.connect(self.handle_action)
        self.project_detail_panel.note_saved.connect(self.save_note)
        self.project_detail_panel.status_changed.connect(self.change_status)
        self.project_detail_panel.favorite_toggled.connect(self.toggle_favorite)

        self._update_root_label()
        self.refresh_list()

    def _load_root_dir(self, fallback: Path) -> Path:
        stored = self.settings.value("root_projects_dir", type=str)
        if stored:
            path = Path(stored).expanduser()
            if path.exists() and path.is_dir():
                return path
        return fallback

    def _update_root_label(self) -> None:
        self.root_label.setText(str(self.root_dir))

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

    def refresh_list(self) -> None:
        self.projects = self.service.list_projects()
        self.filters.update_types([p.project_type for p in self.projects if p.project_type])
        self.apply_filters()

    def apply_filters(self) -> None:
        filters = self.filters.filters()
        filtered = []
        for project in self.projects:
            if filters["search"] and filters["search"] not in project.name.lower():
                continue
            if filters["type"] != "All" and project.project_type != filters["type"]:
                continue
            if filters["venv"] and not project.has_venv:
                continue
            if filters["req"] and not project.has_requirements:
                continue
            if filters["readme"] and not project.has_readme:
                continue
            if filters["stack"]:
                summary = self.service.summary_repo.get_latest_summary(project.id) if project.id else None
                if not summary or filters["stack"] not in (summary.detected_stack or "").lower():
                    continue
            filtered.append(project)

        sort_key = filters.get("sort", "Name")
        if sort_key == "Last Modified":
            filtered.sort(key=lambda p: p.last_modified_at or "", reverse=True)
        elif sort_key == "Health Score":
            filtered.sort(key=lambda p: p.health_score, reverse=True)
        else:
            filtered.sort(key=lambda p: p.name.lower())
        self.project_list_panel.update_projects(filtered)
        if not filtered:
            self.project_detail_panel.clear()

    def load_project(self, project_id: int) -> None:
        project, deps, anomalies, summary = self.service.get_project_detail(project_id)
        if not project:
            return
        self.current_project = project
        self.project_detail_panel.update_view(project, deps, anomalies, summary)

    def start_scan(self) -> None:
        self._set_busy(True)
        self.progress_label.setText("Scan en cours...")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        def task():
            def progress(i: int, total: int, msg: str) -> None:
                self.worker.progress.emit(i, total, msg)
            return self.service.scan_all(self.root_dir, progress)

        self.worker = WorkerThread(task)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_scan_finished)
        self.worker.failed.connect(self._on_scan_failed)
        self.worker.start()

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
            _, deps, _, _ = self.service.get_project_detail(self.current_project.id)
            if deps:
                message = "\n".join([f"- {d.dependency_name} ({d.source_file})" for d in deps])
            else:
                message = "Aucune dépendance détectée"
            show_info(self, "Dépendances", message)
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

    def change_status(self, status: str) -> None:
        if not self.current_project:
            return
        self.service.update_user_fields(self.current_project.id, status, None, None)
        self.refresh_list()

    def toggle_favorite(self, is_fav: bool) -> None:
        if not self.current_project:
            return
        self.service.update_user_fields(self.current_project.id, None, None, is_fav)
        self.refresh_list()

    def _rescan_project(self, project_path: Path) -> None:
        self._set_busy(True)
        self.progress_label.setText("Analyse en cours...")
        self.progress_bar.setRange(0, 0)

        def task():
            return self.service.rescan_project(project_path)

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

    def _on_progress(self, current: int, total: int, message: str) -> None:
        if total <= 0:
            return
        self.progress_label.setText(message)
        self.progress_bar.setValue(int((current / total) * 100))

    def _on_scan_finished(self, _) -> None:
        self._set_busy(False)
        self.progress_label.setText("Scan terminé")
        self.progress_bar.setValue(100)
        self.refresh_list()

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

    def _on_scan_failed(self, message: str) -> None:
        self._set_busy(False)
        show_error(self, "Erreur", message)

    def _set_busy(self, busy: bool) -> None:
        self.scan_btn.setEnabled(not busy)
        self.refresh_btn.setEnabled(not busy)
        if not busy:
            self.progress_bar.setRange(0, 100)
            self.progress_bar.setValue(0)
