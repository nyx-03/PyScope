from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QSplitter

from pyscope.ui.filters_bar import FiltersBar
from pyscope.ui.project_list_panel import ProjectListPanel
from pyscope.ui.project_detail_panel import ProjectDetailPanel


class ProjectsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.filters = FiltersBar()
        splitter = QSplitter(Qt.Horizontal)
        self.project_list_panel = ProjectListPanel()
        self.project_detail_panel = ProjectDetailPanel()
        splitter.addWidget(self.project_list_panel)
        splitter.addWidget(self.project_detail_panel)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 5)

        layout.addWidget(self.filters)
        layout.addWidget(splitter)
