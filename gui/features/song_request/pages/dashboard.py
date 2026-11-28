from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from gui.context import AppContext
from gui.features.song_request import controls
from gui.theme.utils import set_props
from gui.widgets.bot_status import BotToggleButton, StatusBadge

REFRESH_MS = 500        # how often the page re-reads volume / pause / next song
NEXT_MAX_CHARS = 42


class DashboardPage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        self._online = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        layout.addWidget(self._build_bot_card(ctx))
        layout.addWidget(self._build_playback_card())
        layout.addStretch()

        # chat commands (!skip, !volume, ...) change things too, so poll instead of
        # relying on only this page's own buttons
        ctx.runner.status.connect(self._on_status)   # bound method: runs on the GUI thread
        self._timer = QTimer(self)
        self._timer.setInterval(REFRESH_MS)
        self._timer.timeout.connect(self._refresh)
        self._timer.start()
        self._on_status("offline")

    # ---------- building ----------
    def _build_bot_card(self, ctx: AppContext) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        heading = QLabel("Song Request Bot")
        heading.setObjectName("CardTitle")
        hint = QLabel("Connects to Twitch chat and starts the music player.")
        hint.setObjectName("Muted")

        button = BotToggleButton(ctx.runner)
        button.setMinimumWidth(160)

        layout.addWidget(heading)
        layout.addWidget(StatusBadge(ctx.runner))
        layout.addWidget(hint)
        layout.addWidget(button, alignment=Qt.AlignLeft)
        return card

    def _build_playback_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        heading = QLabel("Playback")
        heading.setObjectName("CardTitle")
        layout.addWidget(heading)

        # Pause | Skip (with the "next:" text underneath)
        self.pause_button = QPushButton("Pause")
        self.pause_button.setMinimumWidth(110)
        set_props(self.pause_button, role="secondary")
        self.pause_button.clicked.connect(self._on_pause)

        self.skip_button = QPushButton("Skip")
        self.skip_button.setMinimumWidth(110)
        self.skip_button.clicked.connect(self._on_skip)

        self.next_label = QLabel()
        self.next_label.setObjectName("Small")

        skip_column = QVBoxLayout()
        skip_column.setSpacing(4)
        skip_column.addWidget(self.skip_button, alignment=Qt.AlignLeft)
        skip_column.addWidget(self.next_label)

        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        buttons.addWidget(self.pause_button, alignment=Qt.AlignTop)
        buttons.addLayout(skip_column)
        buttons.addStretch()
        layout.addLayout(buttons)

        # Volume
        volume_label = QLabel("Volume")
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(controls.volume())
        self.volume_slider.valueChanged.connect(self._on_volume_changed)
        self.volume_slider.sliderReleased.connect(self._on_volume_released)
        self.volume_value = QLabel(f"{controls.volume()}%")
        self.volume_value.setMinimumWidth(40)

        volume_row = QHBoxLayout()
        volume_row.setSpacing(12)
        volume_row.addWidget(volume_label)
        volume_row.addWidget(self.volume_slider, stretch=1)
        volume_row.addWidget(self.volume_value)
        layout.addLayout(volume_row)
        return card

    # ---------- user actions ----------
    def _on_skip(self):
        controls.skip()

    def _on_pause(self):
        controls.toggle_pause()
        self._refresh()

    def _on_volume_changed(self, value: int):
        self.volume_value.setText(f"{value}%")
        controls.set_volume(value)
        if not self.volume_slider.isSliderDown():   # keyboard / click on the bar
            controls.log_volume(value)

    def _on_volume_released(self):                  # end of a drag: log once
        controls.log_volume(self.volume_slider.value())

    # ---------- state ----------
    def _on_status(self, status: str):
        self._online = status == "online"
        for widget in (self.pause_button, self.skip_button, self.volume_slider):
            widget.setEnabled(self._online)
        self._refresh()

    def _refresh(self):
        if not self.volume_slider.isSliderDown():
            volume = controls.volume()
            if volume != self.volume_slider.value():
                self.volume_slider.blockSignals(True)   # don't send it back to VLC
                self.volume_slider.setValue(volume)
                self.volume_slider.blockSignals(False)
            self.volume_value.setText(f"{volume}%")

        self.pause_button.setText("Resume" if controls.is_paused() else "Pause")
        self.next_label.setText(self._next_text())

    def _next_text(self) -> str:
        title = controls.next_up() if self._online else None
        if not title:
            return "next: -"
        if len(title) > NEXT_MAX_CHARS:
            title = title[: NEXT_MAX_CHARS - 3] + "..."
        return f"next: {title}"
