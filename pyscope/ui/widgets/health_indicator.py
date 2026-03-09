from __future__ import annotations

from PySide6.QtWidgets import QWidget, QHBoxLayout, QProgressBar


class HealthIndicator(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.bar = QProgressBar()
        self.bar.setObjectName("HealthBar")
        self.bar.setRange(0, 100)
        self.bar.setTextVisible(True)
        self.bar.setMinimumWidth(140)
        self.bar.setMaximumHeight(16)
        self.bar.setFormat("0 • -")

        layout.addWidget(self.bar)

    def set_health(self, score: int, status: str) -> None:
        value = max(0, min(100, score))
        self.bar.setValue(value)
        self.bar.setFormat(f"{value} • {status}")
        self.bar.setProperty("healthLevel", status)
        self.bar.style().polish(self.bar)
