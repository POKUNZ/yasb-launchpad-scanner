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
# Neutral palettes: conventional light and dark, separate from Catppuccin.
_NEUTRAL_DARK = {
    "#cdd6f4": "#e5e7eb", "#1e1e2e": "#202124", "#181825": "#17181a",
    "#313244": "#34363a", "#a6adc8": "#a1a1aa", "#242436": "#292b2f",
    "#45475a": "#4b4e54", "#3b3d50": "#35383e", "#6c7086": "#858992",
    "#242e43": "#30343b", "#313f59": "#454b55", "#b4d0ff": "#dbeafe",
    "#74a8f5": "#7db2ff", "#29364e": "#303a48", "#1b1b2b": "#24262a",
    "#585b70": "#a1a1aa", "#11111b": "#111214", "#89b4fa": "#8ab4f8",
}
_NEUTRAL_LIGHT = {
    "#cdd6f4": "#202124", "#1e1e2e": "#f5f6f8", "#181825": "#ffffff",
    "#313244": "#e1e3e8", "#a6adc8": "#626873", "#242436": "#ffffff",
    "#45475a": "#c8ccd3", "#3b3d50": "#eceef2", "#6c7086": "#737984",
    "#242e43": "#e8f0fe", "#313f59": "#c6d8f5", "#b4d0ff": "#d6e5ff",
    "#74a8f5": "#4f8fe8", "#29364e": "#dce8f8", "#1b1b2b": "#f0f2f5",
    "#585b70": "#858b96", "#11111b": "#f8f9fb", "#89b4fa": "#2563eb",
}


def _palette(colors: dict[str, str]) -> str:
    result = APP_STYLE
    for source, target in colors.items():
        result = result.replace(source, target)
    return result


NEUTRAL_DARK_STYLE = _palette(_NEUTRAL_DARK)
NEUTRAL_LIGHT_STYLE = _palette(_NEUTRAL_LIGHT)


def _with_control_polish(style: str, *, light: bool) -> str:
    """Improve card separation and native combo-box popup contrast."""
    if light:
        overrides = """
QFrame#card {
    background: #ffffff;
    border: 1px solid #c8ccd3;
    border-radius: 15px;
}
QFrame#card:hover {
    border-color: #aeb5c0;
}
QComboBox {
    background: #ffffff;
    color: #202124;
    border: 1px solid #b8bec8;
    border-radius: 8px;
    padding: 7px 30px 7px 10px;
    min-height: 20px;
}
QComboBox:hover, QComboBox:focus {
    border-color: #4f8fe8;
}
QComboBox QAbstractItemView {
    background: #ffffff;
    color: #202124;
    border: 1px solid #b8bec8;
    selection-background-color: #dce8f8;
    selection-color: #202124;
    outline: 0;
    padding: 4px;
}
QComboBox QAbstractItemView::item {
    min-height: 28px;
    padding: 5px 8px;
}
"""
    else:
        overrides = """
QFrame#card {
    border: 1px solid #45475a;
}
QFrame#card:hover {
    border-color: #6c7086;
}
QComboBox {
    background: #181825;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 7px 30px 7px 10px;
    min-height: 20px;
}
QComboBox:hover, QComboBox:focus {
    border-color: #89b4fa;
}
QComboBox QAbstractItemView {
    background: #242436;
    color: #cdd6f4;
    border: 1px solid #45475a;
    selection-background-color: #29364e;
    selection-color: #cdd6f4;
    outline: 0;
    padding: 4px;
}
QComboBox QAbstractItemView::item {
    min-height: 28px;
    padding: 5px 8px;
}
"""
    return style + overrides


NEUTRAL_LIGHT_STYLE = _with_control_polish(NEUTRAL_LIGHT_STYLE, light=True)
NEUTRAL_DARK_STYLE = _with_control_polish(NEUTRAL_DARK_STYLE, light=False)
APP_STYLE = _with_control_polish(APP_STYLE, light=False)

_THEME_SELECTOR_STYLES = {
    "light": """
QPushButton#themeOption {
    background: #ffffff; color: #404550;
    border: 1px solid #c8ccd3; border-radius: 8px;
    padding: 8px 14px; font-weight: 600;
}
QPushButton#themeOption:hover { background: #eef2f8; }
QPushButton#themeOption:checked {
    background: #dce8f8; color: #1e66f5;
    border: 1px solid #8aaee8;
}
""",
    "dark": """
QPushButton#themeOption {
    background: #292b2f; color: #d1d5db;
    border: 1px solid #4b4e54; border-radius: 8px;
    padding: 8px 14px; font-weight: 600;
}
QPushButton#themeOption:hover { background: #35383e; }
QPushButton#themeOption:checked {
    background: #454b55; color: #ffffff;
    border: 1px solid #7db2ff;
}
""",
    "catppuccin": """
QPushButton#themeOption {
    background: #242436; color: #a6adc8;
    border: 1px solid #45475a; border-radius: 8px;
    padding: 8px 14px; font-weight: 600;
}
QPushButton#themeOption:hover { background: #29364e; }
QPushButton#themeOption:checked {
    background: #313f59; color: #b4d0ff;
    border: 1px solid #89b4fa;
}
""",
}
NEUTRAL_LIGHT_STYLE += _THEME_SELECTOR_STYLES["light"]
NEUTRAL_DARK_STYLE += _THEME_SELECTOR_STYLES["dark"]
APP_STYLE += _THEME_SELECTOR_STYLES["catppuccin"]


def stylesheet_for(mode: str) -> str:
    """Return Light, neutral Dark, or Catppuccin Mocha styling."""
    if mode == "Light":
        return NEUTRAL_LIGHT_STYLE
    if mode == "Dark":
        return NEUTRAL_DARK_STYLE
    return APP_STYLE  # Catppuccin Mocha
