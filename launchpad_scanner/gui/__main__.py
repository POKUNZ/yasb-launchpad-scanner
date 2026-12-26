"""Run the desktop application as a Python module."""
import sys

from PySide6.QtWidgets import QApplication

from .main_window import MainWindow
from .theme import APP_STYLE


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("YASB Launchpad Scanner")
    app.setOrganizationName("Community Tools")
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
