from gui.app import MainWindow
from gui.theme.manager import apply_theme

import sys

from PySide6.QtWidgets import QApplication

if __name__ == '__main__':
    app = QApplication(sys.argv)
    apply_theme()
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
