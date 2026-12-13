from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from bot_files.logger import log_returns
from bot_files.paths import app_dir
from gui.context import AppContext
from gui.theme.utils import set_props

NOTE_MS = 4000


class ConsolePage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Console")
        title.setObjectName("PageTitle")
        export_button = QPushButton("Export")
        set_props(export_button, role="secondary")
        clear_button = QPushButton("Clear")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(export_button)
        header.addWidget(clear_button)
        layout.addLayout(header)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumBlockCount(5000)
        self.output.setMinimumHeight(300)
        layout.addWidget(self.output, stretch=1)

        self.note = QLabel("")
        self.note.setObjectName("Small")
        layout.addWidget(self.note)

        ctx.log_emitter.message.connect(self.output.appendPlainText)
        clear_button.clicked.connect(self.output.clear)
        export_button.clicked.connect(self._export)

    def _export(self, _checked: bool = False) -> None:
        text = self.output.toPlainText()
        if not text.strip():
            self._show_note("Nothing to export")
            return

        default = app_dir() / f"wabbitio_console_{datetime.now():%Y-%m-%d_%H-%M-%S}.log"
        path, _ = QFileDialog.getSaveFileName(
            self, "Export console", str(default), "Log files (*.log *.txt);;All files (*)"
        )
        if not path:                      # dialog cancelled
            return

        try:
            Path(path).write_text(text + "\n", encoding="utf-8")
        except OSError as e:
            log_returns.log_export_failed(e)
            self._show_note(f"Export failed: {e}")
            return

        log_returns.log_export(path, text.count("\n") + 1)
        self._show_note(f"Saved: {path}")

    def _show_note(self, text: str) -> None:
        self.note.setText(text)
        QTimer.singleShot(NOTE_MS, self.note.clear)