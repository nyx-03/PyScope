from __future__ import annotations

from typing import List

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QGroupBox,
    QListWidget,
    QListWidgetItem,
    QHBoxLayout,
)

from pyscope.core.models import Project
from pyscope.ui.dashboard_widget import DashboardWidget
from pyscope.utils.datetime_utils import pretty_datetime


class DashboardPage(QWidget):
    project_selected = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.dashboard = DashboardWidget()
        layout.addWidget(self.dashboard)

        row = QHBoxLayout()
        self.critical_group = QGroupBox("Projets critiques")
        self.critical_list = QListWidget()
        self.critical_group.setLayout(QVBoxLayout())
        self.critical_group.layout().addWidget(self.critical_list)

        self.recent_group = QGroupBox("Derniers projets modifiés")
        self.recent_list = QListWidget()
        self.recent_group.setLayout(QVBoxLayout())
        self.recent_group.layout().addWidget(self.recent_list)

        row.addWidget(self.critical_group)
        row.addWidget(self.recent_group)
        layout.addLayout(row)

        self.critical_list.itemClicked.connect(self._on_item_clicked)
        self.recent_list.itemClicked.connect(self._on_item_clicked)

    def update_projects(self, projects: List[Project]) -> None:
        visible = [p for p in projects if not p.is_missing]
        self.dashboard.update_stats(visible)
        self._update_critical(visible)
        self._update_recent(visible)

    def _update_critical(self, projects: List[Project]) -> None:
        self.critical_list.clear()
        critical = [p for p in projects if p.health_status in {"Faible", "À revoir"}]
        critical.sort(key=lambda p: p.health_score)
        if not critical:
            self.critical_list.addItem("Aucun projet critique")
            return
        for project in critical[:12]:
            text = f"{project.name} • {project.health_score} • {project.health_status}"
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, project.id)
            self.critical_list.addItem(item)

    def _update_recent(self, projects: List[Project]) -> None:
        self.recent_list.clear()
        recent = [p for p in projects if p.last_modified_at]
        recent.sort(key=lambda p: p.last_modified_at or "", reverse=True)
        if not recent:
            self.recent_list.addItem("Aucun projet récent")
            return
        for project in recent[:12]:
            text = f"{project.name} • {pretty_datetime(project.last_modified_at)}"
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, project.id)
            self.recent_list.addItem(item)

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        project_id = item.data(Qt.UserRole)
        if project_id:
            self.project_selected.emit(int(project_id))
