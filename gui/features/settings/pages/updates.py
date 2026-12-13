from PySide6.QtWidgets import QMessageBox, QCheckBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from bot_files import app_update, ytdlp_loader
from bot_files.version import APP_NAME
from gui.context import AppContext
from gui.core.gui_options import gui_options
from gui.core.update_service import get_service
from gui.theme.utils import set_props

HEADERS = ("Component", "Installed", "Latest", "Status")
STATUS_TEXT = {"ok": "Up to date", "update": "Update available", "staged": "Restart to apply",
               "major": "New major version", "managed": "Updated with the app", "unknown": ""}


class UpdatesPage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        self.service = get_service()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Updates")
        title.setObjectName("PageTitle")
        hint = QLabel("yt-dlp is updated on its own because YouTube changes often. "
                      "Everything else is tested together and arrives with a new app version.")
        hint.setObjectName("Muted")
        hint.setWordWrap(True)

        self.card = QFrame()
        self.card.setObjectName("Card")
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(20, 16, 20, 16)
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(24)
        self.grid.setVerticalSpacing(10)
        card_layout.addLayout(self.grid)

        buttons = QHBoxLayout()
        self.check_btn = QPushButton("Check for updates")
        self.install_btn = QPushButton("Install yt-dlp update")
        self.app_btn = QPushButton("Update the app")
        set_props(self.install_btn, role="secondary")
        set_props(self.app_btn, role="secondary")
        self.check_btn.clicked.connect(lambda _checked=False: self.service.check())
        self.install_btn.clicked.connect(lambda _checked=False: self.service.install_ytdlp())
        buttons.addWidget(self.check_btn)
        self.app_btn.clicked.connect(lambda _checked=False: self._confirm_app_update())
        buttons.addWidget(self.install_btn)
        buttons.addWidget(self.app_btn)
        buttons.addStretch()

        self.auto = QCheckBox("Install yt-dlp updates automatically (installed app only)")
        self.auto.setChecked(gui_options.get_bool("AUTO_UPDATE_YTDLP"))
        self.auto.toggled.connect(lambda on: gui_options.set("AUTO_UPDATE_YTDLP", bool(on)))

        self.status = QLabel("")
        self.status.setObjectName("Muted")
        self.status.setWordWrap(True)

        layout.addWidget(title)
        layout.addWidget(hint)
        layout.addWidget(self.card)
        layout.addLayout(buttons)
        layout.addWidget(self.auto)
        layout.addWidget(self.status)
        layout.addStretch()

        self.service.changed.connect(self._render)   # bound method: runs on the GUI thread
        self._render()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._render()
        if not self.service.rows and not self.service.busy:
            self.service.check()

    def _confirm_app_update(self) -> None:
        answer = QMessageBox.question(
            self, "Update the app",
            "The app will close, install the update and start again.\n"
            "The bot goes offline for a moment (chat commands stop). Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.service.install_app()

    def _render(self) -> None:
        while self.grid.count():
            widget = self.grid.takeAt(0).widget()
            if widget is not None:
                widget.deleteLater()

        for col, text in enumerate(HEADERS):
            head = QLabel(text)
            head.setObjectName("Small")
            self.grid.addWidget(head, 0, col)

        ytdlp_update = False
        app_update_ready = False
        for row, comp in enumerate(self.service.rows, start=1):
            status = comp.note or STATUS_TEXT.get(comp.state, "")
            for col, text in enumerate((comp.name, comp.installed, comp.latest, status)):
                label = QLabel(text)
                if col == 3 and comp.state in ("update", "major"):
                    label.setObjectName("ErrorText" if comp.state == "major" else "")
                self.grid.addWidget(label, row, col)
            ytdlp_update |= comp.name == "yt-dlp" and comp.state == "update"
            app_update_ready |= comp.name == APP_NAME and comp.state == "update"

        busy = self.service.busy
        self.check_btn.setEnabled(not busy)
        self.install_btn.setEnabled(not busy and ytdlp_update)
        self.app_btn.setEnabled(not busy and app_update_ready and app_update.can_self_update())
        text = self.service.message
        if self.service.rows and not busy:
            text += f"  (yt-dlp loaded from: {ytdlp_loader.source()})"
        self.status.setText(text)
