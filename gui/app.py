import sys

from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QMainWindow,
    QScrollArea,
    QStackedWidget,
    QWidget,
)

from gui.bridge import BotRunner
from gui.console_stream import LogEmitter, StreamToSignal
from gui.context import AppContext
from gui.registry import FEATURES
from gui.sidebar import Sidebar


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("srBot")
        self.resize(1000, 650)

        log_emitter = LogEmitter()
        self._orig_stdout = sys.stdout
        self._orig_stderr = sys.stderr
        sys.stdout = StreamToSignal(log_emitter, self._orig_stdout)
        sys.stderr = StreamToSignal(log_emitter, self._orig_stderr)

        self.ctx = AppContext(
            runner=BotRunner(),
            log_emitter=log_emitter,
        )

        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.sidebar = Sidebar(FEATURES)
        self.stack = QStackedWidget()
        self._page_indices: dict[str, int] = {}

        first_key = None
        for feature in FEATURES:
            for page in feature.pages:
                scroll = QScrollArea()
                scroll.setWidgetResizable(True)
                scroll.setFrameShape(QFrame.NoFrame)
                scroll.setWidget(page.factory(self.ctx))

                self._page_indices[page.key] = self.stack.addWidget(scroll)
                if first_key is None:
                    first_key = page.key

        self.sidebar.page_selected.connect(self._on_page_selected)
        if first_key is not None:
            self.sidebar.select_page(first_key)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(self.stack, stretch=1)

    def _on_page_selected(self, key: str):
        self.stack.setCurrentIndex(self._page_indices[key])

    def closeEvent(self, event):
        self.ctx.runner.stop()
        sys.stdout = self._orig_stdout
        sys.stderr = self._orig_stderr
        super().closeEvent(event)