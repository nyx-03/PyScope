from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QGroupBox,
    QLabel,
    QHBoxLayout,
    QPushButton,
)

from pyscope.config import get_config


class SettingsPage(QWidget):
    choose_root_requested = Signal()
    ai_check_requested = Signal()

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.root_group = QGroupBox("Workspace")
        root_layout = QVBoxLayout(self.root_group)
        row = QHBoxLayout()
        self.root_label = QLabel("-")
        self.root_label.setWordWrap(True)
        self.change_btn = QPushButton("Changer le dossier")
        row.addWidget(self.root_label)
        row.addStretch(1)
        row.addWidget(self.change_btn)
        root_layout.addLayout(row)

        self.config_group = QGroupBox("Configuration")
        config_layout = QVBoxLayout(self.config_group)
        self.ai_label = QLabel("-")
        self.model_label = QLabel("-")
        self.scan_label = QLabel("-")
        config_layout.addWidget(self.ai_label)
        config_layout.addWidget(self.model_label)
        config_layout.addWidget(self.scan_label)
        self.check_ai_btn = QPushButton("Vérifier l'IA")
        config_layout.addWidget(self.check_ai_btn)

        layout.addWidget(self.root_group)
        layout.addWidget(self.config_group)
        layout.addStretch(1)

        self.change_btn.clicked.connect(self.choose_root_requested.emit)
        self.check_ai_btn.clicked.connect(self.ai_check_requested.emit)

    def update_values(self, root_dir: str) -> None:
        config = get_config()
        self.root_label.setText(root_dir)
        self.ai_label.setText(f"IA activée : {'oui' if config.ai_enabled else 'non'}")
        self.model_label.setText(f"Modèle : {config.ollama_model}")
        self.scan_label.setText(
            f"Profondeur scan : {config.scan_max_depth} • Exclusions : {', '.join(config.scan_excluded_dirs)}"
        )
