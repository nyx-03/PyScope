from __future__ import annotations

from typing import List, Optional
from pathlib import Path

from PySide6.QtCore import Signal, Qt, QSignalBlocker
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

from pyscope.core.models import Project, Dependency, Anomaly, AISummary, ProjectExplanation
from pyscope.utils.datetime_utils import pretty_datetime
from pyscope.utils.size_utils import format_size
from pyscope.ui.widgets.health_indicator import HealthIndicator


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
        self.info_layout.setSpacing(6)
        self.info_labels = {}
        label_map = {
            "Name": "Nom",
            "Path": "Chemin",
            "Type": "Type",
            "Health": "Santé",
            "Entrypoint": "Point d'entrée",
            "Git Branch": "Branche Git",
            "Last Modified": "Dernière modif",
            "Last Scanned": "Dernier scan",
            "Files": "Fichiers",
            "Python Files": "Fichiers Python",
            "Size": "Taille",
        }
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
            if key == "Health":
                self.health_indicator = HealthIndicator()
                row = QHBoxLayout()
                key_label = QLabel(f"{label_map.get(key, key)} :")
                key_label.setObjectName("InfoKey")
                key_label.setMinimumWidth(130)
                row.addWidget(key_label)
                row.addWidget(self.health_indicator)
                row.addStretch(1)
                self.info_layout.addLayout(row)
                continue
            label = QLabel("-")
            label.setWordWrap(True)
            label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            label.setObjectName("InfoValue")
            self.info_labels[key] = label
            row = QHBoxLayout()
            key_label = QLabel(f"{label_map.get(key, key)} :")
            key_label.setObjectName("InfoKey")
            key_label.setMinimumWidth(130)
            row.addWidget(key_label)
            row.addWidget(label)
            row.addStretch(1)
            self.info_layout.addLayout(row)

        self.ai_group = QGroupBox("Résumé IA")
        self.ai_layout = QVBoxLayout(self.ai_group)
        self.ai_layout.setSpacing(8)

        self.ai_short = QTextEdit()
        self.ai_short.setReadOnly(True)
        self.ai_short.setLineWrapMode(QTextEdit.WidgetWidth)
        self.ai_short.setObjectName("AiBlock")

        self.ai_tech = QTextEdit()
        self.ai_tech.setReadOnly(True)
        self.ai_tech.setLineWrapMode(QTextEdit.WidgetWidth)
        self.ai_tech.setObjectName("AiBlock")

        self.ai_purpose = QTextEdit()
        self.ai_purpose.setReadOnly(True)
        self.ai_purpose.setLineWrapMode(QTextEdit.WidgetWidth)
        self.ai_purpose.setObjectName("AiBlock")

        self.ai_stack = QTextEdit()
        self.ai_stack.setReadOnly(True)
        self.ai_stack.setLineWrapMode(QTextEdit.WidgetWidth)
        self.ai_stack.setObjectName("AiBlock")

        self.ai_maturity = QTextEdit()
        self.ai_maturity.setReadOnly(True)
        self.ai_maturity.setLineWrapMode(QTextEdit.WidgetWidth)
        self.ai_maturity.setObjectName("AiBlock")

        self.ai_warnings = QTextEdit()
        self.ai_warnings.setReadOnly(True)
        self.ai_warnings.setLineWrapMode(QTextEdit.WidgetWidth)
        self.ai_warnings.setObjectName("AiBlockList")

        self.ai_next = QTextEdit()
        self.ai_next.setReadOnly(True)
        self.ai_next.setLineWrapMode(QTextEdit.WidgetWidth)
        self.ai_next.setObjectName("AiBlockList")

        self.ai_layout.addWidget(_ai_section("Résumé court", self.ai_short))
        self.ai_layout.addWidget(_ai_section("Résumé technique", self.ai_tech))
        self.ai_layout.addWidget(_ai_section("Finalité probable", self.ai_purpose))
        self.ai_layout.addWidget(_ai_section("Stack détectée", self.ai_stack))
        self.ai_layout.addWidget(_ai_section("Niveau de maturité", self.ai_maturity))
        self.ai_layout.addWidget(_ai_section("Avertissements", self.ai_warnings))
        self.ai_layout.addWidget(_ai_section("Recommandations", self.ai_next))

        self.explain_group = QGroupBox("Explication du projet")
        self.explain_layout = QVBoxLayout(self.explain_group)
        self.explain_layout.setSpacing(6)
        self.explain_status = QLabel("Aucune explication disponible.")
        self.explain_status.setObjectName("InfoKey")
        self.explain_text = QTextEdit()
        self.explain_text.setReadOnly(True)
        self.explain_text.setLineWrapMode(QTextEdit.WidgetWidth)
        self.explain_text.setObjectName("AiBlock")
        actions_row = QHBoxLayout()
        self.btn_explain = QPushButton("Générer l'explication")
        self.btn_explain_regen = QPushButton("Régénérer")
        actions_row.addWidget(self.btn_explain)
        actions_row.addWidget(self.btn_explain_regen)
        actions_row.addStretch(1)
        self.explain_layout.addWidget(self.explain_status)
        self.explain_layout.addWidget(self.explain_text)
        self.explain_layout.addLayout(actions_row)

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
        self.notes_text.setPlaceholderText("Ajoutez une note sur ce projet...")
        self.notes_layout.addWidget(self.notes_text)
        self.save_note_btn = QPushButton("Enregistrer")
        self.notes_layout.addWidget(self.save_note_btn)

        self.actions_group = QGroupBox("Actions rapides")
        self.actions_layout = QVBoxLayout(self.actions_group)
        self.actions_primary = QHBoxLayout()
        self.actions_secondary = QHBoxLayout()
        self.btn_open = QPushButton("Ouvrir dossier")
        self.btn_open.setObjectName("PrimaryAction")
        self.btn_terminal = QPushButton("Ouvrir terminal")
        self.btn_terminal.setObjectName("PrimaryAction")
        self.btn_rescan = QPushButton("Relancer analyse")
        self.btn_rescan.setObjectName("PrimaryAction")
        self.btn_ai = QPushButton("Régénérer IA")
        self.btn_ai.setObjectName("PrimaryAction")
        self.btn_copy = QPushButton("Copier chemin")
        self.btn_copy.setObjectName("SecondaryAction")
        self.btn_deps = QPushButton("Afficher dépendances")
        self.btn_deps.setObjectName("SecondaryAction")
        self.btn_favorite = QPushButton("Marquer favori")
        self.btn_favorite.setObjectName("SecondaryAction")
        self.btn_vscode = QPushButton("Ouvrir VS Code")
        self.btn_vscode.setObjectName("SecondaryAction")
        self.btn_pycharm = QPushButton("Ouvrir PyCharm")
        self.btn_pycharm.setObjectName("SecondaryAction")

        for btn in [self.btn_open, self.btn_terminal, self.btn_rescan, self.btn_ai]:
            self.actions_primary.addWidget(btn)
        self.actions_primary.addStretch(1)
        for btn in [self.btn_copy, self.btn_deps, self.btn_favorite, self.btn_vscode, self.btn_pycharm]:
            self.actions_secondary.addWidget(btn)
        self.actions_secondary.addStretch(1)
        self.actions_layout.addLayout(self.actions_primary)
        self.actions_layout.addLayout(self.actions_secondary)

        self.layout.addWidget(self.info_group)
        self.layout.addWidget(self.ai_group)
        self.layout.addWidget(self.explain_group)
        self.layout.addWidget(self.dep_group)
        self.layout.addWidget(self.anomaly_group)
        self.layout.addWidget(self.notes_group)
        self.layout.addWidget(self.actions_group)
        self.layout.addStretch(1)

        self.btn_open.clicked.connect(lambda: self.action_requested.emit("open_folder"))
        self.btn_terminal.clicked.connect(lambda: self.action_requested.emit("open_terminal"))
        self.btn_rescan.clicked.connect(lambda: self.action_requested.emit("rescan"))
        self.btn_ai.clicked.connect(lambda: self.action_requested.emit("regen_ai"))
        self.btn_explain.clicked.connect(lambda: self.action_requested.emit("generate_explanation"))
        self.btn_explain_regen.clicked.connect(lambda: self.action_requested.emit("regen_explanation"))
        self.btn_copy.clicked.connect(lambda: self.action_requested.emit("copy_path"))
        self.btn_deps.clicked.connect(lambda: self.action_requested.emit("show_deps"))
        self.btn_favorite.clicked.connect(lambda: self.action_requested.emit("toggle_favorite"))
        self.btn_vscode.clicked.connect(lambda: self.action_requested.emit("open_vscode"))
        self.btn_pycharm.clicked.connect(lambda: self.action_requested.emit("open_pycharm"))
        self.save_note_btn.clicked.connect(self._on_save_note)
        self.status_combo.currentTextChanged.connect(self.status_changed.emit)
        self.favorite_check.toggled.connect(self.favorite_toggled.emit)

        self.current_project: Optional[Project] = None
        self._empty_label = QLabel("")
        self._empty_label.setStyleSheet("color: #9fb3c8; font-size: 13px;")
        self._empty_label.setWordWrap(True)
        self.layout.addWidget(self._empty_label)

    def update_view(
        self,
        project: Project,
        dependencies: List[Dependency],
        anomalies: List[Anomaly],
        summary: Optional[AISummary],
        explanation: Optional[ProjectExplanation],
    ) -> None:
        self.current_project = project
        self.info_labels["Name"].setText(project.name)
        self.info_labels["Path"].setText(project.path)
        self.info_labels["Type"].setText(project.project_type or "-")
        self.health_indicator.set_health(project.health_score, project.health_status or "-")
        self.info_labels["Entrypoint"].setText(project.probable_entrypoint or "-")
        self.info_labels["Git Branch"].setText(project.git_branch or "-")
        self.info_labels["Last Modified"].setText(pretty_datetime(project.last_modified_at))
        self.info_labels["Last Scanned"].setText(pretty_datetime(project.last_scanned_at))
        self.info_labels["Files"].setText(str(project.file_count))
        self.info_labels["Python Files"].setText(str(project.python_file_count))
        self.info_labels["Size"].setText(format_size(project.total_size_bytes))

        self.dep_list.clear()
        if dependencies:
            for dep in dependencies:
                self.dep_list.addItem(f"{dep.dependency_name} ({dep.source_file})")
        else:
            self.dep_list.addItem("Aucune dépendance détectée")

        self.anomaly_list.clear()
        if anomalies:
            for anomaly in anomalies:
                self.anomaly_list.addItem(f"[{anomaly.severity}] {anomaly.message}")
        else:
            self.anomaly_list.addItem("Aucune anomalie détectée")

        self.notes_text.setPlainText(project.user_note or "")
        with QSignalBlocker(self.status_combo):
            self.status_combo.setCurrentText(project.user_status or "")
        with QSignalBlocker(self.favorite_check):
            self.favorite_check.setChecked(project.favorite)

        if summary:
            self.ai_short.setPlainText(summary.short_summary or "-")
            self.ai_tech.setPlainText(summary.technical_summary or "-")
            self.ai_purpose.setPlainText(summary.probable_purpose or "-")
            self.ai_stack.setPlainText(summary.detected_stack or "-")
            self.ai_maturity.setPlainText(summary.maturity_level or "-")
            self.ai_warnings.setPlainText(_format_list(summary.warnings))
            self.ai_next.setPlainText(_format_list(summary.suggested_next_steps))
        else:
            self.ai_short.setPlainText("Résumé IA non disponible.")
            self.ai_tech.setPlainText("-")
            self.ai_purpose.setPlainText("-")
            self.ai_stack.setPlainText("-")
            self.ai_maturity.setPlainText("-")
            self.ai_warnings.setPlainText("-")
            self.ai_next.setPlainText("-")

        if explanation and explanation.status == "success":
            self.explain_status.setText("Explication générée")
            self.explain_text.setPlainText(_format_explanation(explanation))
        elif explanation and explanation.status == "error":
            self.explain_status.setText(explanation.error_message or "Erreur de génération")
            self.explain_text.setPlainText("Aucune explication disponible.")
        else:
            self.explain_status.setText("Aucune explication disponible.")
            self.explain_text.setPlainText("")

    def clear(self) -> None:
        self.current_project = None
        for label in self.info_labels.values():
            label.setText("-")
        self.health_indicator.set_health(0, "-")
        self.dep_list.clear()
        self.anomaly_list.clear()
        self.ai_short.clear()
        self.ai_tech.clear()
        self.ai_purpose.clear()
        self.ai_stack.clear()
        self.ai_maturity.clear()
        self.ai_warnings.clear()
        self.ai_next.clear()
        self.explain_text.clear()
        self.explain_status.setText("")
        self.notes_text.clear()
        self.status_combo.setCurrentIndex(0)
        self.favorite_check.setChecked(False)
        self._empty_label.setText("")

    def show_empty_state(self, root_dir: Path) -> None:
        self._empty_label.setText(
            f"Aucun projet à afficher pour : {root_dir}\\n"
            "Lancez un scan ou changez le dossier."
        )

    def _on_save_note(self) -> None:
        self.note_saved.emit(self.notes_text.toPlainText())

    def set_explanation_loading(self, loading: bool, message: str) -> None:
        self.explain_status.setText(message)
        self.btn_explain.setEnabled(not loading)
        self.btn_explain_regen.setEnabled(not loading)


def _ai_section(title: str, widget: QTextEdit) -> QWidget:
    container = QWidget()
    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(4)
    label = QLabel(title)
    label.setObjectName("AiTitle")
    layout.addWidget(label)
    layout.addWidget(widget)
    return container


def _format_list(items: List[str]) -> str:
    if not items:
        return "-"
    cleaned = []
    for item in items:
        text = (item or "").strip()
        if not text:
            continue
        if text.startswith(("•", "-")):
            text = text.lstrip("•- ").strip()
        cleaned.append(text)
    if not cleaned:
        return "-"
    return "\n".join([f"• {item}" for item in cleaned])


def _format_explanation(expl: ProjectExplanation) -> str:
    lines = []
    if expl.overview:
        lines.append("Vue d’ensemble :\n" + expl.overview)
    if expl.probable_purpose:
        lines.append("Objectif probable :\n" + expl.probable_purpose)
    if expl.detected_stack:
        lines.append("Stack technique :\n" + expl.detected_stack)
    if expl.project_structure:
        lines.append("Structure du projet :\n" + expl.project_structure)
    if expl.key_files:
        lines.append("Fichiers / dossiers clés :\n- " + "\n- ".join(expl.key_files))
    if expl.entrypoint:
        lines.append("Point d’entrée probable :\n" + expl.entrypoint)
    if expl.local_run:
        lines.append("Exécution locale probable :\n" + expl.local_run)
    if expl.watchouts:
        lines.append("Points de vigilance :\n- " + "\n- ".join(expl.watchouts))
    if expl.next_steps:
        lines.append("Recommandations :\n- " + "\n- ".join(expl.next_steps))
    return "\n\n".join(lines) if lines else "Aucune explication disponible."
