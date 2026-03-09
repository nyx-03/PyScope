from __future__ import annotations

from typing import List, Dict

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
)


class DependenciesPage(QWidget):
    project_selected = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        filters = QHBoxLayout()
        filters.addWidget(QLabel("Recherche"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filtrer par projet ou dépendance...")
        filters.addWidget(self.search_input)
        filters.addStretch(1)
        layout.addLayout(filters)

        self.list = QListWidget()
        layout.addWidget(self.list)

        self._rows: List[Dict[str, str]] = []
        self.search_input.textChanged.connect(self._apply_filters)
        self.list.itemClicked.connect(self._on_item_clicked)

    def update_dependencies(self, rows: List[Dict[str, str]]) -> None:
        self._rows = rows
        self._apply_filters()

    def _apply_filters(self) -> None:
        text = self.search_input.text().strip().lower()
        self.list.clear()
        rows = self._rows
        if text:
            rows = [
                r
                for r in rows
                if text in r.get("project_name", "").lower()
                or text in r.get("dependency_name", "").lower()
            ]
        if not rows:
            self.list.addItem("Aucune dépendance à afficher")
            return
        for row in rows:
            display = (
                f"{row.get('project_name')} — {row.get('dependency_name')} "
                f"({row.get('source_file')})"
            )
            item = QListWidgetItem(display)
            item.setData(Qt.UserRole, row.get("project_id"))
            self.list.addItem(item)

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        project_id = item.data(Qt.UserRole)
        if project_id:
            self.project_selected.emit(int(project_id))
