from __future__ import annotations

from typing import List

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QGridLayout, QLabel, QLineEdit, QComboBox, QCheckBox, QWidget


class FiltersBar(QWidget):
    filters_changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("FiltersBar")
        layout = QGridLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(6)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher un projet...")
        self.search_input.setMinimumWidth(220)

        self.type_combo = QComboBox()
        self.type_combo.addItem("Tous")

        self.stack_input = QLineEdit()
        self.stack_input.setPlaceholderText("Stack contient...")
        self.stack_input.setMinimumWidth(180)

        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Nom", "Dernière modification", "Score de santé"])

        self.health_combo = QComboBox()
        self.health_combo.addItems(["Tous", "Excellent", "Bon", "Moyen", "Faible", "À revoir"])

        self.fav_check = QCheckBox("Favoris")
        self.venv_check = QCheckBox("VENV")
        self.req_check = QCheckBox("REQ")
        self.readme_check = QCheckBox("README")

        input_height = 28
        for widget in (
            self.search_input,
            self.stack_input,
            self.type_combo,
            self.sort_combo,
            self.health_combo,
        ):
            widget.setMinimumHeight(input_height)
        for widget in (self.fav_check, self.venv_check, self.req_check, self.readme_check):
            widget.setMinimumHeight(input_height)

        def label(text: str) -> QLabel:
            lbl = QLabel(text)
            lbl.setObjectName("FilterLabel")
            lbl.setAlignment(Qt.AlignVCenter)
            return lbl

        layout.addWidget(label("Recherche"), 0, 0, alignment=Qt.AlignVCenter)
        layout.addWidget(self.search_input, 0, 1, alignment=Qt.AlignVCenter)
        layout.addWidget(label("Type"), 0, 2, alignment=Qt.AlignVCenter)
        layout.addWidget(self.type_combo, 0, 3, alignment=Qt.AlignVCenter)
        layout.addWidget(label("Stack"), 0, 4, alignment=Qt.AlignVCenter)
        layout.addWidget(self.stack_input, 0, 5, alignment=Qt.AlignVCenter)
        layout.addWidget(label("Tri"), 0, 6, alignment=Qt.AlignVCenter)
        layout.addWidget(self.sort_combo, 0, 7, alignment=Qt.AlignVCenter)

        layout.addWidget(label("Santé"), 1, 0, alignment=Qt.AlignVCenter)
        layout.addWidget(self.health_combo, 1, 1, alignment=Qt.AlignVCenter)
        layout.addWidget(self.fav_check, 1, 2, alignment=Qt.AlignVCenter)
        layout.addWidget(self.venv_check, 1, 3, alignment=Qt.AlignVCenter)
        layout.addWidget(self.req_check, 1, 4, alignment=Qt.AlignVCenter)
        layout.addWidget(self.readme_check, 1, 5, alignment=Qt.AlignVCenter)

        layout.setColumnStretch(1, 2)
        layout.setColumnStretch(5, 2)
        layout.setColumnStretch(7, 1)

        self.search_input.textChanged.connect(self.filters_changed.emit)
        self.type_combo.currentIndexChanged.connect(self.filters_changed.emit)
        self.stack_input.textChanged.connect(self.filters_changed.emit)
        self.sort_combo.currentIndexChanged.connect(self.filters_changed.emit)
        self.health_combo.currentIndexChanged.connect(self.filters_changed.emit)
        self.fav_check.stateChanged.connect(self.filters_changed.emit)
        self.venv_check.stateChanged.connect(self.filters_changed.emit)
        self.req_check.stateChanged.connect(self.filters_changed.emit)
        self.readme_check.stateChanged.connect(self.filters_changed.emit)

    def update_types(self, types: List[str]) -> None:
        current = self.type_combo.currentText()
        self.type_combo.blockSignals(True)
        self.type_combo.clear()
        self.type_combo.addItem("Tous")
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
            "health": self.health_combo.currentText(),
            "favorite": self.fav_check.isChecked(),
            "venv": self.venv_check.isChecked(),
            "req": self.req_check.isChecked(),
            "readme": self.readme_check.isChecked(),
        }
