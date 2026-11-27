from gui.app import MainWindow
from gui.theme.palettes import DISCORD_DARK
from gui.theme.stylesheet import build_qss

import sys

from PySide6.QtWidgets import QApplication

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet(build_qss(DISCORD_DARK))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())