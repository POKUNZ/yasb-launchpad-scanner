"""Catppuccin Mocha theme for the desktop application."""

APP_STYLE = """
QWidget {
    color: #cdd6f4;
    font-family: "Segoe UI Variable", "Segoe UI", sans-serif;
    font-size: 10pt;
}
QMainWindow, QWidget#root, QWidget#content {
    background: #1e1e2e;
}
QFrame#sidebar {
    background: #181825;
    border-right: 1px solid #313244;
}
QLabel#brand {
    font-size: 17pt;
    font-weight: 700;
    color: #cdd6f4;
    padding-bottom: 1px;
}
QLabel#pageTitle {
    font-size: 25pt;
    font-weight: 700;
    color: #cdd6f4;
}
QLabel#muted {
    color: #a6adc8;
}
QFrame#card {
    background: #242436;
    border: 1px solid #313244;
    border-radius: 15px;
}
QFrame#card:hover {
    border-color: #45475a;
}
QPushButton {
    background: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 9px;
    padding: 9px 15px;
    min-height: 19px;
    font-weight: 550;
}
QPushButton:hover {
    background: #3b3d50;
    border-color: #6c7086;
}
QPushButton:pressed {
    background: #45475a;
}
QPushButton:disabled {
    color: #6c7086;
    background: #242436;
    border-color: #313244;
}
QPushButton#primary {
    color: #1e1e2e;
    background: #89b4fa;
    border: 1px solid #89b4fa;
    font-weight: 700;
}
QPushButton#primary:hover {
    background: #b4d0ff;
    border-color: #b4d0ff;
}
QPushButton#primary:pressed {
    background: #74a8f5;
}
QPushButton#nav {
    text-align: left;
    border: 1px solid transparent;
    background: transparent;
    padding: 12px 14px;
    color: #a6adc8;
    font-weight: 550;
}
QPushButton#nav:hover {
    background: #242436;
    border-color: #313244;
}
QPushButton#nav:checked {
    color: #89b4fa;
    background: #242e43;
    border-color: #313f59;
    font-weight: 650;
}
QLineEdit {
    background: #181825;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 9px;
    padding: 9px 11px;
    selection-background-color: #45475a;
}
QLineEdit:focus {
    border: 1px solid #89b4fa;
    background: #181825;
}
QCheckBox {
    spacing: 9px;
    color: #cdd6f4;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
}
QCheckBox::indicator:unchecked {
    background: #313244;
    border: 1px solid #6c7086;
    border-radius: 4px;
}
QCheckBox::indicator:checked {
    background: #89b4fa;
    border: 1px solid #89b4fa;
    border-radius: 4px;
}
QTableWidget, QListWidget {
    background: #181825;
    alternate-background-color: #1b1b2b;
    color: #cdd6f4;
    border: 1px solid #313244;
    border-radius: 12px;
    gridline-color: #313244;
    selection-background-color: #29364e;
    selection-color: #cdd6f4;
    outline: 0;
}
QTableWidget::item, QListWidget::item {
    padding: 9px 7px;
    border: 0;
}
QTableWidget::item:selected, QListWidget::item:selected {
    background: #29364e;
    color: #cdd6f4;
}
QHeaderView::section {
    background: #242436;
    color: #a6adc8;
    border: 0;
    border-bottom: 1px solid #313244;
    padding: 11px 9px;
    font-weight: 650;
}
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 3px 1px 3px 1px;
}
QScrollBar::handle:vertical {
    background: #45475a;
    border-radius: 5px;
    min-height: 28px;
}
QScrollBar::handle:vertical:hover {
    background: #585b70;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: transparent;
    border: 0;
}
QToolTip {
    background: #11111b;
    color: #cdd6f4;
    border: 1px solid #45475a;
    padding: 6px 8px;
    border-radius: 6px;
}
QMessageBox {
    background: #1e1e2e;
}
"""
# Catppuccin Latte is the light counterpart to the default Mocha palette.
_LATTE_COLORS = {
    "#cdd6f4": "#4c4f69",
    "#1e1e2e": "#eff1f5",
    "#181825": "#e6e9ef",
    "#313244": "#ccd0da",
    "#a6adc8": "#6c6f85",
    "#242436": "#e6e9ef",
    "#45475a": "#bcc0cc",
    "#3b3d50": "#dce0e8",
    "#6c7086": "#8c8fa1",
    "#242e43": "#dce0e8",
    "#313f59": "#bcc0cc",
    "#b4d0ff": "#7287fd",
    "#74a8f5": "#1e66f5",
    "#29364e": "#dce0e8",
    "#1b1b2b": "#e6e9ef",
    "#585b70": "#8c8fa1",
    "#11111b": "#dce0e8",
    "#89b4fa": "#1e66f5",
}
LATTE_STYLE = APP_STYLE
for _dark, _light in _LATTE_COLORS.items():
    LATTE_STYLE = LATTE_STYLE.replace(_dark, _light)


def stylesheet_for(mode: str, system_is_dark: bool = True) -> str:
    """Return the Catppuccin stylesheet for Dark, Light, or System mode."""
    if mode == "Light":
        return LATTE_STYLE
    if mode == "System" and not system_is_dark:
        return LATTE_STYLE
    return APP_STYLE
