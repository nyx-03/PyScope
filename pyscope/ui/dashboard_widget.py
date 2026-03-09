from __future__ import annotations

from typing import List

from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QWidget

from pyscope.core.models import Project
from pyscope.utils.datetime_utils import pretty_datetime


class StatCard(QFrame):
    def __init__(self, title: str, value: str = "-") -> None:
        super().__init__()
        self.setObjectName("StatCard")
        layout = QGridLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setHorizontalSpacing(6)
        layout.setVerticalSpacing(2)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("StatTitle")
        self.value_label = QLabel(value)
        self.value_label.setObjectName("StatValue")

        layout.addWidget(self.title_label, 0, 0)
        layout.addWidget(self.value_label, 1, 0)

    def set_value(self, value: str) -> None:
        self.value_label.setText(value)


class DashboardWidget(QWidget):
    def __init__(self) -> None:
        super().__init__()
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(10)

        self.cards = {
            "total": StatCard("Total"),
            "excellent": StatCard("Excellent"),
            "bon": StatCard("Bon"),
            "moyen": StatCard("Moyen"),
            "faible": StatCard("Faible"),
            "a_revoir": StatCard("À revoir"),
            "readme": StatCard("README"),
            "venv": StatCard("VENV"),
            "last_scan": StatCard("Dernier scan"),
        }

        order = [
            "total",
            "excellent",
            "bon",
            "moyen",
            "faible",
            "a_revoir",
            "readme",
            "venv",
            "last_scan",
        ]

        cols = 3
        for idx, key in enumerate(order):
            row = idx // cols
            col = idx % cols
            grid.addWidget(self.cards[key], row, col)

    def update_stats(self, projects: List[Project]) -> None:
        total = len(projects)
        status_counts = {
            "Excellent": 0,
            "Bon": 0,
            "Moyen": 0,
            "Faible": 0,
            "À revoir": 0,
        }
        for project in projects:
            status = project.health_status or "À revoir"
            if status in status_counts:
                status_counts[status] += 1

        readme_count = sum(1 for p in projects if p.has_readme)
        venv_count = sum(1 for p in projects if p.has_venv)
        last_scan = "-"
        scans = [p.last_scanned_at for p in projects if p.last_scanned_at]
        if scans:
            last_scan = pretty_datetime(max(scans))

        self.cards["total"].set_value(str(total))
        self.cards["excellent"].set_value(str(status_counts["Excellent"]))
        self.cards["bon"].set_value(str(status_counts["Bon"]))
        self.cards["moyen"].set_value(str(status_counts["Moyen"]))
        self.cards["faible"].set_value(str(status_counts["Faible"]))
        self.cards["a_revoir"].set_value(str(status_counts["À revoir"]))
        self.cards["readme"].set_value(str(readme_count))
        self.cards["venv"].set_value(str(venv_count))
        self.cards["last_scan"].set_value(last_scan)
