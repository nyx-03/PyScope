from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QStackedWidget,
    QPushButton,
    QHBoxLayout,
)

from pyscope.ui.filters_bar import FiltersBar
from pyscope.ui.project_detail_panel import ProjectDetailPanel
from pyscope.ui.project_grid_panel import ProjectGridPanel


class ProjectsPage(QWidget):
    project_selected = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.filters = FiltersBar()
        self.stack = QStackedWidget()

        self.grid_page = QWidget()
        grid_layout = QVBoxLayout(self.grid_page)
        grid_layout.setContentsMargins(0, 0, 0, 0)
        self.project_grid_panel = ProjectGridPanel()
        grid_layout.addWidget(self.project_grid_panel)

        self.detail_page = QWidget()
        detail_layout = QVBoxLayout(self.detail_page)
        detail_layout.setContentsMargins(0, 0, 0, 0)
        detail_layout.setSpacing(8)
        back_row = QHBoxLayout()
        self.back_button = QPushButton("← Retour aux projets")
        self.back_button.setObjectName("SecondaryAction")
        back_row.addWidget(self.back_button)
        back_row.addStretch(1)
        self.project_detail_panel = ProjectDetailPanel()
        detail_layout.addLayout(back_row)
        detail_layout.addWidget(self.project_detail_panel)

        self.stack.addWidget(self.grid_page)
        self.stack.addWidget(self.detail_page)

        layout.addWidget(self.filters)
        layout.addWidget(self.stack)

        self.project_grid_panel.project_selected.connect(self._on_project_selected)
        self.back_button.clicked.connect(self.show_grid_view)

    def _on_project_selected(self, project_id: int) -> None:
        self.show_detail_view()
        self.project_selected.emit(project_id)

    def show_detail_view(self) -> None:
        self.filters.setVisible(False)
        self.stack.setCurrentWidget(self.detail_page)

    def show_grid_view(self) -> None:
        self.filters.setVisible(True)
        self.stack.setCurrentWidget(self.grid_page)
