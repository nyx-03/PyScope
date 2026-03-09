from __future__ import annotations

from typing import List

from PySide6.QtCore import Signal, QSize, Qt
from PySide6.QtGui import QFontMetrics
from PySide6.QtWidgets import (
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QLabel,
    QWidget,
    QHBoxLayout,
)

from pyscope.core.models import Project


class ProjectListPanel(QWidget):
    project_selected = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.list_widget = QListWidget()
        self.list_widget.setSpacing(4)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list_widget.itemSelectionChanged.connect(self._on_selection)
        layout.addWidget(self.list_widget)
        self._projects: List[Project] = []

    def update_projects(self, projects: List[Project]) -> None:
        self._projects = projects
        self.list_widget.clear()
        for project in projects:
            item = QListWidgetItem()
            widget = ProjectListItemWidget(project)
            item.setSizeHint(widget.sizeHint())
            item.setData(Qt.UserRole, project.id)
            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, widget)

    def _on_selection(self) -> None:
        items = self.list_widget.selectedItems()
        if not items:
            return
        project_id = items[0].data(Qt.UserRole)
        if project_id is not None:
            self.project_selected.emit(int(project_id))


class ProjectListItemWidget(QWidget):
    def __init__(self, project: Project) -> None:
        super().__init__()
        self.setStyleSheet(
            "background: #232a33; border: 1px solid #2e3641; border-radius: 8px;"
        )
        self._name_full = project.name
        self._type_full = project.project_type or "projet inconnu"
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)
        top = QHBoxLayout()
        self.name_label = QLabel(self._name_full)
        self.name_label.setStyleSheet("font-weight: 600; font-size: 14px;")
        self.name_label.setToolTip(self._name_full)
        self.score_label = QLabel(f"{project.health_score} • {project.health_status or '-'}")
        self.score_label.setStyleSheet("color: #9fb3c8; font-size: 12px;")
        top.addWidget(self.name_label)
        top.addStretch(1)
        top.addWidget(self.score_label)

        self.type_label = QLabel(self._type_full)
        self.type_label.setStyleSheet("color: #b7c0cc; font-size: 12px;")
        self.type_label.setToolTip(self._type_full)

        badges = _build_badges(project, max_badges=3)
        layout.addLayout(top)
        layout.addWidget(self.type_label)
        layout.addWidget(badges)

    def sizeHint(self) -> QSize:
        return QSize(280, 86)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._update_elide()

    def _update_elide(self) -> None:
        total_width = self.width() - 24
        score_width = self.score_label.sizeHint().width()
        available = max(80, total_width - score_width - 16)
        fm = QFontMetrics(self.name_label.font())
        self.name_label.setText(fm.elidedText(self._name_full, Qt.ElideRight, available))
        fm2 = QFontMetrics(self.type_label.font())
        self.type_label.setText(fm2.elidedText(self._type_full, Qt.ElideRight, total_width))


def _badge(text: str) -> QLabel:
    label = QLabel(text)
    label.setStyleSheet(
        "background: #2f3742; padding: 2px 6px; border-radius: 6px; color: #d0d7de;"
    )
    return label


def _build_badges(project: Project, max_badges: int = 3) -> QWidget:
    container = QWidget()
    layout = QHBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(6)

    badges = []
    if project.has_venv:
        badges.append("VENV")
    if project.has_requirements:
        badges.append("REQ")
    if project.has_pyproject:
        badges.append("PYPROJECT")
    if project.has_readme:
        badges.append("README")
    if project.has_git:
        badges.append("GIT")
    if project.has_dockerfile or project.has_docker_compose:
        badges.append("DOCKER")

    for badge in badges[:max_badges]:
        layout.addWidget(_badge(badge))
    if len(badges) > max_badges:
        layout.addWidget(_badge(f"+{len(badges) - max_badges}"))
    layout.addStretch(1)

    return container
