"""Polished Fluent-inspired light theme for the desktop application."""

APP_STYLE = """
QWidget {
    color: #202938;
    font-family: "Segoe UI Variable", "Segoe UI", sans-serif;
    font-size: 10pt;
}
QMainWindow, QWidget#root, QWidget#content {
    background: #f4f6fa;
}
QFrame#sidebar {
    background: #fbfcfe;
    border-right: 1px solid #e4e9f1;
}
QLabel#brand {
    font-size: 17pt;
    font-weight: 700;
    color: #172235;
    padding-bottom: 1px;
}
QLabel#pageTitle {
    font-size: 25pt;
    font-weight: 700;
    color: #172235;
}
QLabel#muted {
    color: #748094;
}
QFrame#card {
    background: #ffffff;
    border: 1px solid #e5eaf2;
    border-radius: 15px;
}
QFrame#card:hover {
    border-color: #d4dfed;
}
QPushButton {
    background: #ffffff;
    color: #344054;
    border: 1px solid #dce3ed;
    border-radius: 9px;
    padding: 9px 15px;
    min-height: 19px;
    font-weight: 550;
}
QPushButton:hover {
    background: #f4f8fd;
    border-color: #b9cce4;
}
QPushButton:pressed {
    background: #eaf2fc;
}
QPushButton:disabled {
    color: #aab3c0;
    background: #f5f6f8;
    border-color: #e8ebf0;
}
QPushButton#primary {
    color: #ffffff;
    background: #1769c2;
    border: 1px solid #1769c2;
    font-weight: 650;
}
QPushButton#primary:hover {
    background: #0e5cad;
    border-color: #0e5cad;
}
QPushButton#primary:pressed {
    background: #0a4f98;
}
QPushButton#nav {
    text-align: left;
    border: 1px solid transparent;
    background: transparent;
    padding: 12px 14px;
    color: #566174;
    font-weight: 550;
}
QPushButton#nav:hover {
    background: #f0f4f9;
    border-color: #edf1f6;
}
QPushButton#nav:checked {
    color: #145fae;
    background: #eaf3ff;
    border-color: #dceaff;
    font-weight: 650;
}
QLineEdit {
    background: #ffffff;
    color: #202938;
    border: 1px solid #dce3ed;
    border-radius: 9px;
    padding: 9px 11px;
    selection-background-color: #cfe3fb;
}
QLineEdit:focus {
    border: 1px solid #4b91dc;
    background: #ffffff;
}
QCheckBox {
    spacing: 9px;
    color: #3d4859;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
}
QTableWidget, QListWidget {
    background: #ffffff;
    alternate-background-color: #fafbfd;
    color: #273346;
    border: 1px solid #e5eaf2;
    border-radius: 12px;
    gridline-color: #eef1f5;
    selection-background-color: #eaf3ff;
    selection-color: #174f8e;
    outline: 0;
}
QTableWidget::item, QListWidget::item {
    padding: 9px 7px;
    border: 0;
}
QTableWidget::item:selected, QListWidget::item:selected {
    background: #eaf3ff;
    color: #174f8e;
}
QHeaderView::section {
    background: #f8fafd;
    color: #697589;
    border: 0;
    border-bottom: 1px solid #e7ecf3;
    padding: 11px 9px;
    font-weight: 650;
}
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 3px 1px 3px 1px;
}
QScrollBar::handle:vertical {
    background: #cbd3df;
    border-radius: 5px;
    min-height: 28px;
}
QScrollBar::handle:vertical:hover {
    background: #aebaca;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: transparent;
    border: 0;
}
QToolTip {
    background: #202938;
    color: #ffffff;
    border: 1px solid #344054;
    padding: 6px 8px;
    border-radius: 6px;
}
QMessageBox {
    background: #f8fafd;
}
"""