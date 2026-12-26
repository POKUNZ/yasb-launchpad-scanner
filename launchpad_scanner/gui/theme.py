"""Fluent-inspired light theme using native Qt widgets."""
APP_STYLE = """
QWidget {
    color: #202124;
    font-family: "Segoe UI Variable", "Segoe UI", sans-serif;
    font-size: 10pt;
}
QMainWindow, QWidget#root, QWidget#content {
    background: #f5f6f8;
}
QFrame#sidebar {
    background: #ffffff;
    border-right: 1px solid #e5e7eb;
}
QLabel#brand {
    font-size: 15pt;
    font-weight: 650;
    color: #16181d;
}
QLabel#pageTitle {
    font-size: 22pt;
    font-weight: 650;
    color: #17191d;
}
QLabel#muted {
    color: #6b7280;
}
QFrame#card {
    background: #ffffff;
    border: 1px solid #e6e8ec;
    border-radius: 12px;
}
QPushButton {
    background: #ffffff;
    border: 1px solid #d9dde4;
    border-radius: 7px;
    padding: 9px 14px;
    min-height: 18px;
}
QPushButton:hover {
    background: #f0f4f9;
    border-color: #b8c8dc;
}
QPushButton:pressed {
    background: #e6edf6;
}
QPushButton#primary {
    color: #ffffff;
    background: #0866c6;
    border: 1px solid #0866c6;
    font-weight: 600;
}
QPushButton#primary:hover {
    background: #075bb0;
}
QPushButton#nav {
    text-align: left;
    border: 0;
    background: transparent;
    padding: 11px 13px;
    color: #454b55;
}
QPushButton#nav:checked {
    color: #075db5;
    background: #eaf3fd;
    font-weight: 600;
}
QLineEdit {
    background: #ffffff;
    border: 1px solid #d9dde4;
    border-radius: 7px;
    padding: 8px 10px;
    selection-background-color: #cfe4fb;
}
QCheckBox {
    spacing: 8px;
}
QTableWidget {
    background: #ffffff;
    border: 1px solid #e6e8ec;
    border-radius: 9px;
    gridline-color: #edf0f3;
    selection-background-color: #eaf3fd;
    selection-color: #202124;
}
QHeaderView::section {
    background: #f8f9fb;
    color: #606873;
    border: 0;
    border-bottom: 1px solid #e6e8ec;
    padding: 9px;
    font-weight: 600;
}
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #c8cdd5;
    border-radius: 5px;
    min-height: 28px;
}
"""
