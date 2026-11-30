from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget

from gui.core.bot_runner import BotRunner
from gui.theme.animations import fade_in
from gui.theme.utils import set_props

# status -> (label, dot state, button text, button role, button enabled)
STATUS_VIEW = {
    "offline":    ("Offline",       "offline",    "Start Bot",    "start", True),
    "connecting": ("Connecting...", "connecting", "Connecting...", "busy", False),
    "online":     ("Online",        "online",     "Stop Bot",     "stop",  True),
    "stopping":   ("Stopping...",   "connecting", "Stopping...",  "busy",  False),
}


class StatusBadge(QWidget):
    """Coloured dot + status text, follows BotRunner.status."""

    def __init__(self, runner: BotRunner, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self._dot = QLabel()
        self._dot.setObjectName("StatusDot")
        self._dot.setFixedSize(10, 10)
        self._text = QLabel()

        layout.addWidget(self._dot)
        layout.addWidget(self._text)
        layout.addStretch()

        runner.status.connect(self.set_status)  # bound method: runs on the GUI thread
        self.set_status("offline")

    def set_status(self, status: str):
        view = STATUS_VIEW.get(status)
        if view is None:
            return
        self._text.setText(view[0])
        set_props(self._dot, state=view[1])


class BotToggleButton(QPushButton):
    """Start / Stop button. Disabled while the bot is connecting or stopping."""

    def __init__(self, runner: BotRunner, parent=None):
        super().__init__(parent)
        self._runner = runner
        self._status = "offline"
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(self._on_clicked)

        runner.status.connect(self.set_status)  # bound method: runs on the GUI thread
        self.set_status("offline")

    def _on_clicked(self):
        if self._status == "offline":
            self._runner.start()
        elif self._status == "online":
            self._runner.stop()

    def set_status(self, status: str):
        view = STATUS_VIEW.get(status)
        if view is None:
            return
        self._status = status
        self.setText(view[2])
        self.setEnabled(view[4])
        set_props(self, role=view[3])



class BotErrorLabel(QLabel):
    """Why the bot could not start. Hidden until there is something to say."""

    def __init__(self, runner: BotRunner, parent=None):
        super().__init__(parent)
        self.setObjectName("ErrorText")
        self.setWordWrap(True)
        self.setTextFormat(Qt.PlainText)   # may contain text from exceptions
        self.setVisible(False)

        runner.error.connect(self.set_error)         # bound methods: run on the GUI thread
        runner.status.connect(self._on_status)

    def set_error(self, text: str):
        self.setText(text)
        self.setVisible(bool(text))
        if text:
            fade_in(self)

    def _on_status(self, status: str):
        if status in ("connecting", "online"):
            self.set_error("")
