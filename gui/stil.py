from __future__ import annotations

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

STIL_APP = """
QWidget {
    background: #0f1217;
    color: #e9edf2;
    font-family: "DejaVu Sans", "Liberation Sans", "Segoe UI", "Arial", sans-serif;
    font-size: 13px;
}
QWidget#appRoot {
    background: #0f1217;
}
QFrame#card {
    background: #151922;
    border: 1px solid #2a303a;
    border-radius: 8px;
}
QLabel#titlu {
    font-size: 23px;
    font-weight: 800;
    color: #f4f7fb;
}
QLabel#subtitlu {
    color: #aeb8c5;
}
QLabel#eyebrow {
    color: #f2c97d;
    font-weight: 700;
    letter-spacing: 1px;
}
QLabel#meta {
    color: #7f8a98;
}
QLabel#chip {
    background: #1e242d;
    color: #dde5ef;
    border: 1px solid #2d3440;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 11px;
    font-weight: 700;
}
QLabel#panelTitle {
    color: #f0f4f8;
    font-size: 15px;
    font-weight: 800;
}
QLabel#panelHint {
    color: #8d97a5;
}
QLineEdit {
    background: #0f141b;
    border: 1px solid #313945;
    border-radius: 6px;
    padding: 10px 12px;
    color: #edf2f7;
    selection-background-color: #f2c97d;
    selection-color: #101419;
}
QLineEdit:focus {
    border: 1px solid #f2c97d;
    background: #111820;
}
QPushButton {
    border: 1px solid #38404c;
    border-radius: 6px;
    background: #171c24;
    color: #edf2f7;
    padding: 9px 14px;
    font-weight: 800;
    text-transform: uppercase;
}
QPushButton:hover {
    background: #202733;
    border-color: #566172;
}
QPushButton:disabled {
    color: #6f7783;
    border-color: #242a33;
    background: #12161c;
}
QPushButton#btnPrimar {
    background: #f2c97d;
    color: #111419;
    border: 1px solid #d6b364;
}
QPushButton#btnPrimar:hover {
    background: #f6d28f;
}
QPushButton#btnSoft {
    background: #1a2028;
    color: #d9e0ea;
    border: 1px solid #2f3742;
}
QPushButton#btnSoft:hover {
    background: #232a35;
}
QTableWidget {
    background: #11161d;
    border: 1px solid #2b323d;
    border-radius: 8px;
    gridline-color: #242b35;
    selection-background-color: #263245;
    selection-color: #f5f8fb;
    alternate-background-color: #141922;
    color: #e9edf2;
}
QTableWidget::item {
    padding: 6px 8px;
}
QHeaderView::section {
    background: #171d25;
    color: #c8d0db;
    border: none;
    border-bottom: 1px solid #2b323d;
    padding: 10px;
    font-weight: 800;
    text-transform: uppercase;
}
QTextEdit {
    background: #11161d;
    border: 1px solid #2b323d;
    border-radius: 8px;
    color: #e9edf2;
    padding: 10px;
}
QProgressBar {
    border: 1px solid #2b323d;
    border-radius: 6px;
    background: #11161d;
    text-align: center;
    color: #dfe5ec;
}
QProgressBar::chunk {
    border-radius: 6px;
    background: #f2c97d;
}
QCheckBox {
    spacing: 8px;
    font-weight: 700;
    color: #e9edf2;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
}
QCheckBox::indicator:unchecked {
    border-radius: 3px;
    border: 1px solid #465160;
    background: #11161d;
}
QCheckBox::indicator:checked {
    border-radius: 3px;
    border: 1px solid #f2c97d;
    background: #f2c97d;
}
QStatusBar {
    background: #0f1217;
    color: #8d97a5;
}
QSplitter::handle {
    background: #2b323d;
}
"""


def aplica_stil(qapp: QApplication) -> None:
    qapp.setStyle("Fusion")
    qapp.setStyleSheet(STIL_APP)
    qapp.setFont(QFont("DejaVu Sans", 10))
