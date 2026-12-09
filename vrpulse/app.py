"""Bootstrap VRPulse desktop application."""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from vrpulse import __version__
from vrpulse.core.settings import SettingsStore
from vrpulse.localization.catalog import TranslationCatalog
from vrpulse.ui.main_window import MainWindow
from vrpulse.ui.theme import APP_STYLESHEET


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("VRPulse")
    app.setOrganizationName("codboy-labs")
    app.setApplicationVersion(__version__)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLESHEET)

    settings = SettingsStore()
    try:
        catalog = TranslationCatalog()
    except (OSError, ValueError) as exc:
        QMessageBox.critical(None, "VRPulse Startup Error", str(exc))
        return 1

    window = MainWindow(catalog=catalog, settings=settings)
    window.show()
    return app.exec()
