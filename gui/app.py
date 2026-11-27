import sys

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from gui.bridge import BotRunner
from gui.console_stream import LogEmitter, StreamToSignal

_BUTTON_STATES = {
    "offline": ("Start", True),
    "connecting": ("Connecting...", False),
    "online": ("Stop", True),
    "stopping": ("Stopping...", False),
}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("srBot")
        self.resize(800, 600)

        self._state = "offline"

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        controls = QHBoxLayout()
        self.toggle_btn = QPushButton("Start")
        self.toggle_btn.clicked.connect(self.on_toggle_clicked)
        self.status_label = QLabel("Status: offline")
        controls.addWidget(self.toggle_btn)
        controls.addWidget(self.status_label)
        controls.addStretch()

        self.console = QPlainTextEdit()
        self.console.setReadOnly(True)
        self.console.setMaximumBlockCount(2000)

        self.log_emitter = LogEmitter()
        self.log_emitter.message.connect(self.console.appendPlainText)

        self._orig_stdout = sys.stdout
        self._orig_stderr = sys.stderr
        sys.stdout = StreamToSignal(self.log_emitter, self._orig_stdout)
        sys.stderr = StreamToSignal(self.log_emitter, self._orig_stderr)

        self.runner = BotRunner()
        self.runner.status.connect(self.on_status_changed)

        layout.addLayout(controls)
        layout.addWidget(self.console)

    def on_toggle_clicked(self):
        if self._state == "offline":
            self.runner.start()
        elif self._state == "online":
            self.runner.stop()

    def on_status_changed(self, state: str):
        self._state = state
        self.status_label.setText(f"Status: {state}")

        text, enabled = _BUTTON_STATES.get(state, ("Start", True))
        self.toggle_btn.setText(text)
        self.toggle_btn.setEnabled(enabled)

    def closeEvent(self, event):
        self.runner.stop()
        sys.stdout = self._orig_stdout
        sys.stderr = self._orig_stderr
        super().closeEvent(event)