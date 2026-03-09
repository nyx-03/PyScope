from __future__ import annotations

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QWidget, QVBoxLayout


class NavigationSidebar(QWidget):
    page_changed = Signal(int)

    def __init__(self, pages: list[str]) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.list = QListWidget()
        self.list.setObjectName("NavList")
        self.list.setSpacing(4)
        self.list.setUniformItemSizes(True)
        self.list.setMinimumWidth(180)
        for idx, name in enumerate(pages):
            item = QListWidgetItem(name)
            item.setData(Qt.UserRole, idx)
            self.list.addItem(item)
        self.list.currentRowChanged.connect(self.page_changed.emit)
        self.list.setCurrentRow(0)
        layout.addWidget(self.list)
