import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QMainWindow,
    QScrollArea,
    QStackedWidget,
    QWidget,
)

from gui.theme.animations import fade_in
from gui.core.bot_runner import BotRunner
from gui.core.console_stream import LogEmitter, StreamToSignal
from gui.core.update_service import get_service
from gui.context import AppContext
from gui.registry import FEATURES, SETTINGS
from gui.widgets.smooth_scroll import SmoothScrollArea
from gui.shell.sidebar import Sidebar
from gui.shell.logo_panel import LogoPanel
from bot_files.paths import resource_path


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(" ")
        self.setWindowIcon(QIcon(str(resource_path("resources", "Icons", "PNG", "SRBOT ICON 128x128.png"))))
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

        self.sidebar = Sidebar(FEATURES, pinned=SETTINGS, header=LogoPanel())
        self.stack = QStackedWidget()
        self._page_indices: dict[str, int] = {}
        self._current_key: str | None = None
        self._previous_key: str | None = None

        first_key = None
        for feature in (*FEATURES, *SETTINGS):
            for page in feature.pages:
                widget = page.factory(self.ctx)
                widget.setObjectName("Page")
                widget.setAttribute(Qt.WA_StyledBackground, True)

                scroll = SmoothScrollArea()
                scroll.setWidgetResizable(True)
                scroll.setFrameShape(QFrame.NoFrame)
                scroll.setWidget(widget)

                self._page_indices[page.key] = self.stack.addWidget(scroll)
                if first_key is None:
                    first_key = page.key

        self.ctx.go_back = self._go_back
        get_service().quit_requested.connect(self._on_quit_requested)
        self.sidebar.page_selected.connect(self._on_page_selected)
        if first_key is not None:
            self.sidebar.select_page(first_key)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(self.stack, stretch=1)

    def _go_back(self) -> None:
        if self._previous_key is not None:
            self.sidebar.select_page(self._previous_key)

    def _on_page_selected(self, key: str):
        if key != self._current_key:
            self._previous_key, self._current_key = self._current_key, key
        self.stack.setCurrentIndex(self._page_indices[key])
        fade_in(self.stack.currentWidget(), 160)

    def _on_quit_requested(self):
        self.close()   # closeEvent stops the bot cleanly

    def closeEvent(self, event):
        sys.stdout = self._orig_stdout
        sys.stderr = self._orig_stderr
        self.ctx.runner.shutdown(timeout=5.0)
        super().closeEvent(event)