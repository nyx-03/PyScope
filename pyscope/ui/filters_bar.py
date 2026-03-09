from __future__ import annotations

from typing import List

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QComboBox, QCheckBox, QWidget


class FiltersBar(QWidget):
    filters_changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search projects...")

        self.type_combo = QComboBox()
        self.type_combo.addItem("All")

        self.stack_input = QLineEdit()
        self.stack_input.setPlaceholderText("Stack contains...")

        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Name", "Last Modified", "Health Score"])

        self.venv_check = QCheckBox("VENV")
        self.req_check = QCheckBox("REQ")
        self.readme_check = QCheckBox("README")

        layout.addWidget(QLabel("Search"))
        layout.addWidget(self.search_input)
        layout.addWidget(QLabel("Type"))
        layout.addWidget(self.type_combo)
        layout.addWidget(QLabel("Stack"))
        layout.addWidget(self.stack_input)
        layout.addWidget(QLabel("Sort"))
        layout.addWidget(self.sort_combo)
        layout.addWidget(self.venv_check)
        layout.addWidget(self.req_check)
        layout.addWidget(self.readme_check)
        layout.addStretch(1)

        self.search_input.textChanged.connect(self.filters_changed.emit)
        self.type_combo.currentIndexChanged.connect(self.filters_changed.emit)
        self.stack_input.textChanged.connect(self.filters_changed.emit)
        self.sort_combo.currentIndexChanged.connect(self.filters_changed.emit)
        self.venv_check.stateChanged.connect(self.filters_changed.emit)
        self.req_check.stateChanged.connect(self.filters_changed.emit)
        self.readme_check.stateChanged.connect(self.filters_changed.emit)

    def update_types(self, types: List[str]) -> None:
        current = self.type_combo.currentText()
        self.type_combo.blockSignals(True)
        self.type_combo.clear()
        self.type_combo.addItem("All")
        for t in sorted(set(types)):
            self.type_combo.addItem(t)
        if current in types:
            self.type_combo.setCurrentText(current)
        self.type_combo.blockSignals(False)

    def filters(self) -> dict:
        return {
            "search": self.search_input.text().strip().lower(),
            "type": self.type_combo.currentText(),
            "stack": self.stack_input.text().strip().lower(),
            "sort": self.sort_combo.currentText(),
            "venv": self.venv_check.isChecked(),
            "req": self.req_check.isChecked(),
            "readme": self.readme_check.isChecked(),
        }
