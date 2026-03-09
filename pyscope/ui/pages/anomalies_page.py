from __future__ import annotations

from typing import List, Dict

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QListWidget,
    QListWidgetItem,
)


class AnomaliesPage(QWidget):
    project_selected = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        filters = QHBoxLayout()
        filters.addWidget(QLabel("Recherche"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filtrer par projet ou message...")
        filters.addWidget(self.search_input)
        filters.addWidget(QLabel("Sévérité"))
        self.severity_combo = QComboBox()
        self.severity_combo.addItems(["Toutes", "high", "medium", "low"])
        filters.addWidget(self.severity_combo)
        filters.addStretch(1)
        layout.addLayout(filters)

        self.list = QListWidget()
        layout.addWidget(self.list)

        self._rows: List[Dict[str, str]] = []
        self.search_input.textChanged.connect(self._apply_filters)
        self.severity_combo.currentTextChanged.connect(self._apply_filters)
        self.list.itemClicked.connect(self._on_item_clicked)

    def update_anomalies(self, rows: List[Dict[str, str]]) -> None:
        self._rows = rows
        self._apply_filters()

    def _apply_filters(self) -> None:
        text = self.search_input.text().strip().lower()
        severity = self.severity_combo.currentText()
        self.list.clear()
        rows = self._rows
        if severity != "Toutes":
            rows = [r for r in rows if r.get("severity") == severity]
        if text:
            rows = [
                r
                for r in rows
                if text in r.get("project_name", "").lower()
                or text in r.get("message", "").lower()
            ]
        if not rows:
            self.list.addItem("Aucune anomalie à afficher")
            return
        for row in rows:
            display = f"[{row.get('severity')}] {row.get('project_name')} — {row.get('message')}"
            item = QListWidgetItem(display)
            item.setData(Qt.UserRole, row.get("project_id"))
            self.list.addItem(item)

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        project_id = item.data(Qt.UserRole)
        if project_id:
            self.project_selected.emit(int(project_id))
