from __future__ import annotations

from typing import List, Optional

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QGroupBox,
    QLabel,
    QHBoxLayout,
    QScrollArea,
    QListWidget,
    QTextEdit,
    QPushButton,
    QComboBox,
    QCheckBox,
    QSizePolicy,
)

from pyscope.core.models import Project, Dependency, Anomaly, AISummary
from pyscope.utils.datetime_utils import pretty_datetime
from pyscope.utils.size_utils import format_size


class ProjectDetailPanel(QWidget):
    action_requested = Signal(str)
    note_saved = Signal(str)
    status_changed = Signal(str)
    favorite_toggled = Signal(bool)

    def __init__(self) -> None:
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.container = QWidget()
        self.layout = QVBoxLayout(self.container)
        self.layout.setContentsMargins(6, 6, 6, 6)
        self.scroll.setWidget(self.container)

        outer.addWidget(self.scroll)

        self.info_group = QGroupBox("Informations générales")
        self.info_layout = QVBoxLayout(self.info_group)
        self.info_labels = {}
        for key in [
            "Name",
            "Path",
            "Type",
            "Health",
            "Entrypoint",
            "Git Branch",
            "Last Modified",
            "Last Scanned",
            "Files",
            "Python Files",
            "Size",
        ]:
            label = QLabel("-")
            label.setWordWrap(True)
            label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            self.info_labels[key] = label
            row = QHBoxLayout()
            row.addWidget(QLabel(f"{key}:"))
            row.addWidget(label)
            row.addStretch(1)
            self.info_layout.addLayout(row)

        self.ai_group = QGroupBox("Résumé IA")
        self.ai_layout = QVBoxLayout(self.ai_group)
        self.ai_text = QTextEdit()
        self.ai_text.setReadOnly(True)
        self.ai_text.setLineWrapMode(QTextEdit.WidgetWidth)
        self.ai_layout.addWidget(self.ai_text)

        self.dep_group = QGroupBox("Dépendances")
        self.dep_layout = QVBoxLayout(self.dep_group)
        self.dep_list = QListWidget()
        self.dep_layout.addWidget(self.dep_list)

        self.anomaly_group = QGroupBox("Anomalies")
        self.anomaly_layout = QVBoxLayout(self.anomaly_group)
        self.anomaly_list = QListWidget()
        self.anomaly_layout.addWidget(self.anomaly_list)

        self.notes_group = QGroupBox("Notes")
        self.notes_layout = QVBoxLayout(self.notes_group)
        self.status_combo = QComboBox()
        self.status_combo.addItems(["", "en cours", "à reprendre", "terminé", "archivé", "favori"])
        self.favorite_check = QCheckBox("Favori")
        status_row = QHBoxLayout()
        status_row.addWidget(QLabel("Statut"))
        status_row.addWidget(self.status_combo)
        status_row.addWidget(self.favorite_check)
        status_row.addStretch(1)
        self.notes_layout.addLayout(status_row)
        self.notes_text = QTextEdit()
        self.notes_text.setLineWrapMode(QTextEdit.WidgetWidth)
        self.notes_layout.addWidget(self.notes_text)
        self.save_note_btn = QPushButton("Enregistrer")
        self.notes_layout.addWidget(self.save_note_btn)

        self.actions_group = QGroupBox("Actions rapides")
        self.actions_layout = QHBoxLayout(self.actions_group)
        self.btn_open = QPushButton("Ouvrir dossier")
        self.btn_terminal = QPushButton("Ouvrir terminal")
        self.btn_rescan = QPushButton("Relancer analyse")
        self.btn_ai = QPushButton("Régénérer IA")
        self.btn_copy = QPushButton("Copier chemin")
        self.btn_deps = QPushButton("Afficher dépendances")
        self.btn_favorite = QPushButton("Marquer favori")
        self.btn_vscode = QPushButton("Ouvrir VS Code")
        self.btn_pycharm = QPushButton("Ouvrir PyCharm")

        for btn in [
            self.btn_open,
            self.btn_terminal,
            self.btn_rescan,
            self.btn_ai,
            self.btn_copy,
            self.btn_deps,
            self.btn_favorite,
            self.btn_vscode,
            self.btn_pycharm,
        ]:
            self.actions_layout.addWidget(btn)

        self.layout.addWidget(self.info_group)
        self.layout.addWidget(self.ai_group)
        self.layout.addWidget(self.dep_group)
        self.layout.addWidget(self.anomaly_group)
        self.layout.addWidget(self.notes_group)
        self.layout.addWidget(self.actions_group)
        self.layout.addStretch(1)

        self.btn_open.clicked.connect(lambda: self.action_requested.emit("open_folder"))
        self.btn_terminal.clicked.connect(lambda: self.action_requested.emit("open_terminal"))
        self.btn_rescan.clicked.connect(lambda: self.action_requested.emit("rescan"))
        self.btn_ai.clicked.connect(lambda: self.action_requested.emit("regen_ai"))
        self.btn_copy.clicked.connect(lambda: self.action_requested.emit("copy_path"))
        self.btn_deps.clicked.connect(lambda: self.action_requested.emit("show_deps"))
        self.btn_favorite.clicked.connect(lambda: self.action_requested.emit("toggle_favorite"))
        self.btn_vscode.clicked.connect(lambda: self.action_requested.emit("open_vscode"))
        self.btn_pycharm.clicked.connect(lambda: self.action_requested.emit("open_pycharm"))
        self.save_note_btn.clicked.connect(self._on_save_note)
        self.status_combo.currentTextChanged.connect(self.status_changed.emit)
        self.favorite_check.toggled.connect(self.favorite_toggled.emit)

        self.current_project: Optional[Project] = None

    def update_view(
        self,
        project: Project,
        dependencies: List[Dependency],
        anomalies: List[Anomaly],
        summary: Optional[AISummary],
    ) -> None:
        self.current_project = project
        self.info_labels["Name"].setText(project.name)
        self.info_labels["Path"].setText(project.path)
        self.info_labels["Type"].setText(project.project_type or "-")
        self.info_labels["Health"].setText(f"{project.health_score} • {project.health_status}")
        self.info_labels["Entrypoint"].setText(project.probable_entrypoint or "-")
        self.info_labels["Git Branch"].setText(project.git_branch or "-")
        self.info_labels["Last Modified"].setText(pretty_datetime(project.last_modified_at))
        self.info_labels["Last Scanned"].setText(pretty_datetime(project.last_scanned_at))
        self.info_labels["Files"].setText(str(project.file_count))
        self.info_labels["Python Files"].setText(str(project.python_file_count))
        self.info_labels["Size"].setText(format_size(project.total_size_bytes))

        self.dep_list.clear()
        for dep in dependencies:
            self.dep_list.addItem(f"{dep.dependency_name} ({dep.source_file})")

        self.anomaly_list.clear()
        for anomaly in anomalies:
            self.anomaly_list.addItem(f"[{anomaly.severity}] {anomaly.message}")

        self.notes_text.setPlainText(project.user_note or "")
        self.status_combo.setCurrentText(project.user_status or "")
        self.favorite_check.setChecked(project.favorite)

        if summary:
            self.ai_text.setPlainText(_format_summary(summary))
        else:
            self.ai_text.setPlainText("Résumé IA non disponible.")

    def clear(self) -> None:
        self.current_project = None
        for label in self.info_labels.values():
            label.setText("-")
        self.dep_list.clear()
        self.anomaly_list.clear()
        self.ai_text.clear()
        self.notes_text.clear()
        self.status_combo.setCurrentIndex(0)
        self.favorite_check.setChecked(False)

    def _on_save_note(self) -> None:
        self.note_saved.emit(self.notes_text.toPlainText())


def _format_summary(summary: AISummary) -> str:
    lines = []
    if summary.short_summary:
        lines.append("Short Summary:\n" + summary.short_summary)
    if summary.technical_summary:
        lines.append("Technical Summary:\n" + summary.technical_summary)
    if summary.probable_purpose:
        lines.append("Probable Purpose:\n" + summary.probable_purpose)
    if summary.detected_stack:
        lines.append("Detected Stack:\n" + summary.detected_stack)
    if summary.maturity_level:
        lines.append("Maturity Level:\n" + summary.maturity_level)
    if summary.warnings:
        lines.append("Warnings:\n- " + "\n- ".join(summary.warnings))
    if summary.suggested_next_steps:
        lines.append("Suggested Next Steps:\n- " + "\n- ".join(summary.suggested_next_steps))
    return "\n\n".join(lines) if lines else "Résumé IA non disponible."
