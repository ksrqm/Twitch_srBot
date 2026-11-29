from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsBlurEffect,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from bot_files.SongRequest.options import global_options
from gui.context import AppContext
from gui.features.settings.schema import GLOBAL_FIELDS
from gui.theme.animations import fade_in
from gui.theme.utils import set_props
from gui.widgets.form_builder import SchemaFormBuilder

BLUR_RADIUS = 18


class SecretsPage(QWidget):
    """Token & co. The page is blurred and empty until the user confirms; it locks
    again every time the page is left, so secrets never sit in the widgets."""

    def __init__(self, ctx: AppContext):
        super().__init__()
        self.ctx = ctx
        self._unlocked = False

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)

        self.content = QWidget(self)
        layout = QVBoxLayout(self.content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        title = QLabel("Secrets")
        title.setObjectName("PageTitle")
        hint = QLabel("Stored in global_options.json. Values set in a .env file override these.")
        hint.setObjectName("Muted")
        hint.setWordWrap(True)

        self.form = SchemaFormBuilder(GLOBAL_FIELDS)

        buttons = QHBoxLayout()
        save_btn = QPushButton("Save")
        lock_btn = QPushButton("Lock")
        set_props(lock_btn, role="secondary")
        save_btn.clicked.connect(self._on_save)
        lock_btn.clicked.connect(lambda _checked=False: self._lock())
        buttons.addWidget(save_btn)
        buttons.addWidget(lock_btn)
        buttons.addStretch()

        self.status = QLabel("")
        self.status.setObjectName("Muted")
        self.status.setWordWrap(True)

        layout.addWidget(title)
        layout.addWidget(hint)
        layout.addWidget(self.form)
        layout.addLayout(buttons)
        layout.addWidget(self.status)
        layout.addStretch()
        root.addWidget(self.content)

        self.blur = QGraphicsBlurEffect(self.content)
        self.blur.setBlurRadius(BLUR_RADIUS)
        self.content.setGraphicsEffect(self.blur)
        self._blur_anim = QPropertyAnimation(self.blur, b"blurRadius", self)
        self._blur_anim.setDuration(240)
        self._blur_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._blur_anim.finished.connect(self._on_blur_finished)

        self.overlay = self._build_overlay()
        self._lock()

    # ---------- lock / unlock ----------
    def _build_overlay(self) -> QWidget:
        overlay = QWidget(self)
        overlay.setObjectName("LockOverlay")
        layout = QVBoxLayout(overlay)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("Card")
        card.setFixedWidth(340)
        inner = QVBoxLayout(card)
        inner.setContentsMargins(24, 22, 24, 22)
        inner.setSpacing(12)

        heading = QLabel("Show secret settings?")
        heading.setObjectName("CardTitle")
        text = QLabel("This page contains your Twitch token. Make sure nobody is watching your screen.")
        text.setObjectName("Muted")
        text.setWordWrap(True)

        row = QHBoxLayout()
        show_btn = QPushButton("Show")
        back_btn = QPushButton("Back")
        set_props(back_btn, role="secondary")
        show_btn.clicked.connect(lambda _checked=False: self._unlock())
        back_btn.clicked.connect(lambda _checked=False: self.ctx.go_back())
        row.addWidget(show_btn)
        row.addWidget(back_btn)

        inner.addWidget(heading)
        inner.addWidget(text)
        inner.addLayout(row)
        layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)
        return overlay

    def _lock(self) -> None:
        self._unlocked = False
        self._blur_anim.stop()
        self.form.load({})                 # drop the secrets from the widgets
        self.status.setText("")
        self.content.setEnabled(False)
        self.blur.setBlurRadius(BLUR_RADIUS)
        self.blur.setEnabled(True)
        self.overlay.setGeometry(self.rect())
        self.overlay.show()
        self.overlay.raise_()

    def _unlock(self) -> None:
        self._unlocked = True
        self.form.load(global_options.options.as_dict())
        self.overlay.hide()
        self.content.setEnabled(True)
        self._blur_anim.stop()
        self._blur_anim.setStartValue(BLUR_RADIUS)
        self._blur_anim.setEndValue(0)
        self._blur_anim.start()

    def _on_blur_finished(self) -> None:
        if self._unlocked:
            self.blur.setEnabled(False)    # no effect left on the widget once it is readable

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._lock()                       # ask again every time the tab is opened
        fade_in(self.overlay)

    def hideEvent(self, event) -> None:
        super().hideEvent(event)
        self._lock()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.overlay.setGeometry(self.rect())

    # ---------- saving ----------
    def _on_save(self) -> None:
        values = self.form.collect()
        before = global_options.options.as_dict()
        try:
            global_options.options.update(values)
        except OSError as exc:
            self.status.setText(f"Failed to save: {exc}")
            return

        restart = [f.label for f in GLOBAL_FIELDS if f.requires_restart and before[f.key] != values[f.key]]
        msg = "Saved."
        if restart:
            msg += " Restart the bot to apply: " + ", ".join(restart)
        self.status.setText(msg)
        fade_in(self.status)
