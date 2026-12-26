import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

from launchpad_scanner.gui.main_window import MainWindow


def test_gui_main_window_constructs():
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    assert window.stack.count() == 4
    assert len(window.nav_buttons) == 4
    assert window.windowTitle() == "YASB Launchpad Scanner"
    window.close()
    app.processEvents()
