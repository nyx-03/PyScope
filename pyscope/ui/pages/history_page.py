from __future__ import annotations

from typing import List

from PySide6.QtWidgets import QWidget, QVBoxLayout, QListWidget

from pyscope.core.models import Project
from pyscope.utils.datetime_utils import pretty_datetime


class HistoryPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.list = QListWidget()
        layout.addWidget(self.list)

    def update_projects(self, projects: List[Project]) -> None:
        self.list.clear()
        rows = [p for p in projects if p.last_scanned_at and not p.is_missing]
        rows.sort(key=lambda p: p.last_scanned_at or "", reverse=True)
        if not rows:
            self.list.addItem("Aucun scan récent")
            return
        for project in rows[:50]:
            text = f"{project.name} • {pretty_datetime(project.last_scanned_at)}"
            self.list.addItem(text)
