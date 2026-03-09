from __future__ import annotations


APP_STYLESHEET = """
QMainWindow {
    background: #1a1f26;
    color: #e6e9ee;
    font-family: "Avenir Next", "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
}

QWidget {
    background: #1a1f26;
    color: #e6e9ee;
}

QWidget#HeaderPanel {
    background: #1c222b;
    border: 1px solid #2a313b;
    border-radius: 12px;
}

QWidget#FiltersBar {
    background: #1f252e;
    border: 1px solid #2f3742;
    border-radius: 10px;
}

QLabel#FilterLabel {
    color: #9fb3c8;
    font-size: 12px;
}

QLabel#InfoKey {
    color: #9fb3c8;
    font-size: 12px;
}

QLabel#InfoValue {
    color: #e6e9ee;
    font-size: 12px;
}

QLabel#MetaLabel {
    color: #8ea0b4;
    font-size: 11px;
}

QLabel#Badge {
    background: #2a313b;
    padding: 2px 8px;
    border-radius: 10px;
    color: #cfd6df;
    border: 1px solid #344050;
    font-size: 11px;
}

QLabel#Badge[badgeType="README"] {
    background: #283241;
    border-color: #3a4960;
    color: #d5e4f7;
}

QLabel#Badge[badgeType="REQ"] {
    background: #253446;
    border-color: #36506d;
    color: #d3e2f6;
}

QLabel#Badge[badgeType="VENV"] {
    background: #253a33;
    border-color: #335246;
    color: #d3efe0;
}

QLabel#Badge[badgeType="GIT"] {
    background: #2a2f36;
    border-color: #39414d;
    color: #d6dbe3;
}

QLabel#Badge[badgeType="DOCKER"] {
    background: #24343a;
    border-color: #32515b;
    color: #d0e7ed;
}

QLabel#Badge[badgeType="PYPROJECT"] {
    background: #30303a;
    border-color: #41415a;
    color: #e1dff6;
}

QLabel#HealthPill {
    padding: 2px 8px;
    border-radius: 10px;
    color: #e6e9ee;
    border: 1px solid #2f3742;
    font-size: 11px;
}

QLabel#HealthPill[healthLevel="Excellent"] {
    background: #2d6a4f;
}

QLabel#HealthPill[healthLevel="Bon"] {
    background: #2b5f8f;
}

QLabel#HealthPill[healthLevel="Moyen"] {
    background: #7a5f1a;
}

QLabel#HealthPill[healthLevel="Faible"] {
    background: #7a3b1a;
}

QLabel#HealthPill[healthLevel="À revoir"] {
    background: #6b2b2b;
}

QLabel {
    color: #e6e9ee;
}

QLineEdit, QTextEdit, QPlainTextEdit, QComboBox {
    background: #222831;
    border: 1px solid #313842;
    border-radius: 7px;
    padding: 6px 8px;
    color: #e6e9ee;
    selection-background-color: #315a85;
}

QTextEdit#AiBlock {
    background: #1f252e;
    border: 1px solid #2f3742;
    border-radius: 8px;
    padding: 6px 8px;
    font-size: 12px;
    min-height: 56px;
}

QTextEdit#AiBlockList {
    background: #1f252e;
    border: 1px solid #2f3742;
    border-radius: 8px;
    padding: 6px 8px;
    font-size: 11px;
    min-height: 48px;
}

QLabel#AiTitle {
    color: #9fb3c8;
    font-size: 12px;
}

QLabel#AiStatus {
    padding: 4px 8px;
    border-radius: 10px;
    font-size: 11px;
    background: #242b35;
    border: 1px solid #2f3742;
    color: #cbd3dd;
}

QLabel#AiStatus[status="ok"] {
    background: #213a2c;
    border-color: #2d6a4f;
    color: #d5efe1;
}

QLabel#AiStatus[status="offline"] {
    background: #3a2525;
    border-color: #6b2b2b;
    color: #f0d0d0;
}

QLabel#AiStatus[status="missing"] {
    background: #3a2f1f;
    border-color: #7a5f1a;
    color: #f2e0b8;
}

QLabel#AiStatus[status="disabled"] {
    background: #2a2f36;
    border-color: #39414d;
    color: #c8ced6;
}

QComboBox::drop-down {
    border: none;
}

QCheckBox {
    color: #cbd3dd;
}

QPushButton {
    background: #2a313b;
    border: 1px solid #3a424f;
    border-radius: 8px;
    padding: 6px 12px;
    color: #e6e9ee;
}

QPushButton:hover {
    background: #343d49;
}

QPushButton:pressed {
    background: #2b3644;
}

QPushButton:disabled {
    color: #8a919b;
    background: #242a33;
    border-color: #2c333d;
}

QPushButton#PrimaryAction {
    background: #2b5f8f;
    border-color: #2f6ea5;
    color: #e9f2ff;
}

QPushButton#PrimaryAction:hover {
    background: #35699a;
}

QPushButton#SecondaryAction {
    background: #27303a;
    border-color: #323a45;
}

QListWidget {
    background: #1e242c;
    border: 1px solid #2a313b;
    border-radius: 8px;
    padding: 4px;
}

QListWidget::item {
    background: transparent;
    border: none;
    margin: 4px 2px;
}

QListWidget::item:selected {
    background: #2b3441;
    border-radius: 8px;
}

QListWidget::item:hover {
    background: #252d37;
    border-radius: 8px;
}

QListWidget#NavList {
    background: #1f252e;
    border: 1px solid #2f3742;
    border-radius: 12px;
    padding: 6px;
}

QListWidget#NavList::item {
    margin: 4px 2px;
    padding: 6px 8px;
    border-radius: 8px;
}

QListWidget#NavList::item:selected {
    background: #2b3441;
    border-radius: 8px;
}

QFrame#StatCard {
    background: #202731;
    border: 1px solid #2f3742;
    border-radius: 10px;
}

QLabel#StatTitle {
    color: #9fb3c8;
    font-size: 11px;
}

QLabel#StatValue {
    color: #e6e9ee;
    font-size: 16px;
    font-weight: 600;
}

QScrollBar:vertical {
    border: none;
    background: #1f252e;
    width: 10px;
    margin: 2px 2px 2px 2px;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background: #2f3742;
    min-height: 20px;
    border-radius: 6px;
}

QScrollBar::handle:vertical:hover {
    background: #3a4452;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QGroupBox {
    background: #1f252e;
    border: 1px solid #2f3742;
    border-radius: 10px;
    margin-top: 12px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px 0 6px;
    color: #dbe2ea;
}

QScrollArea {
    border: none;
    background: #1a1f26;
}

QScrollArea QWidget#qt_scrollarea_viewport {
    background: #1a1f26;
}

QProgressBar {
    border: 1px solid #2f3742;
    border-radius: 8px;
    text-align: center;
    color: #e6e9ee;
    background: #1f252e;
}

QProgressBar::chunk {
    background: #3b6ea5;
    border-radius: 8px;
}

QProgressBar#HealthBar {
    border: 1px solid #2f3742;
    border-radius: 7px;
    text-align: center;
    color: #e6e9ee;
    background: #1f252e;
    font-size: 11px;
    padding: 0 6px;
}

QProgressBar#HealthBar::chunk {
    border-radius: 7px;
}

QProgressBar#HealthBar[healthLevel="Excellent"]::chunk {
    background: #2d6a4f;
}

QProgressBar#HealthBar[healthLevel="Bon"]::chunk {
    background: #2b5f8f;
}

QProgressBar#HealthBar[healthLevel="Moyen"]::chunk {
    background: #7a5f1a;
}

QProgressBar#HealthBar[healthLevel="Faible"]::chunk {
    background: #7a3b1a;
}

QProgressBar#HealthBar[healthLevel="À revoir"]::chunk {
    background: #6b2b2b;
}
"""
