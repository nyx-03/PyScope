from __future__ import annotations

from typing import List, Dict

from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
)

from pyscope.utils.file_utils import truncate_text


class AIPage(QWidget):
    project_selected = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        header = QHBoxLayout()
        header.addWidget(QLabel("Résumés IA"))
        header.addStretch(1)
        layout.addLayout(header)

        self.list = QListWidget()
        self.list.setSpacing(4)
        layout.addWidget(self.list)

        self.list.itemClicked.connect(self._on_item_clicked)

    def update_summaries(self, rows: List[Dict[str, str]]) -> None:
        self.list.clear()
        if not rows:
            self.list.addItem("Aucun résumé IA disponible")
            return
        for row in rows:
            item = QListWidgetItem()
            widget = AISummaryItem(row["project_name"], row.get("short_summary") or "-")
            item.setSizeHint(widget.sizeHint())
            item.setData(Qt.UserRole, row.get("project_id"))
            self.list.addItem(item)
            self.list.setItemWidget(item, widget)

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        project_id = item.data(Qt.UserRole)
        if project_id:
            self.project_selected.emit(int(project_id))


class AISummaryItem(QWidget):
    def __init__(self, project_name: str, summary: str) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)
        title = QLabel(project_name)
        title.setStyleSheet("font-weight: 600; font-size: 13px;")
        body = QLabel(truncate_text(summary, 220))
        body.setWordWrap(True)
        body.setStyleSheet("color: #b7c0cc; font-size: 12px;")
        layout.addWidget(title)
        layout.addWidget(body)

    def sizeHint(self) -> QSize:
        return QSize(280, 68)
