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
"""
