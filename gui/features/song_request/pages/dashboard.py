from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from gui.theme.animations import fade_in
from gui.context import AppContext
from gui.features.song_request import controls
from gui.theme.utils import set_props
from gui.widgets.bot_status import BotErrorLabel, BotToggleButton, StatusBadge

REFRESH_MS = 500        # how often the page re-reads volume / pause / next song
NEXT_MAX_CHARS = 42


class CoverCard(QFrame):
    RADIUS = 12   # match border-radius of QFrame#Card in gui/theme/stylesheet.py

    def __init__(self):
        super().__init__()
        self.setObjectName("Card")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self._bg = None

    def set_cover(self, pixmap: QPixmap | None) -> None:
        if pixmap is None or pixmap.isNull():
            self._bg = None
        else:
            if max(pixmap.width(), pixmap.height()) > 640:
                self._bg = pixmap.scaled(
                    640,
                    640,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            else:
                self._bg = pixmap
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)           # normal QSS card background first
        if self._bg is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        clip = QPainterPath()
        clip.addRoundedRect(self.rect(), self.RADIUS, self.RADIUS)
        p.setClipPath(clip)
        scaled = self._bg.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )
        p.drawPixmap(
            (self.width() - scaled.width()) // 2,
            (self.height() - scaled.height()) // 2,
            scaled,
        )
        p.fillRect(self.rect(), QColor(0, 0, 0, 170))   # dim so text stays readable


class DashboardPage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        self._online = False
        self._shown_title: str | None = None   # to animate only when the song changes
        self._cover_path: str | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        layout.addWidget(self._build_bot_card(ctx))
        layout.addWidget(self._build_current_card())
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
        layout.addWidget(BotErrorLabel(ctx.runner))
        return card

    def _build_current_card(self) -> QFrame:
        card = CoverCard()
        self.cover_card = card

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        top_row = QHBoxLayout()
        top_row.setSpacing(8)

        heading = QLabel("Now Playing")
        heading.setObjectName("CardTitle")

        self.current_status = QLabel("Offline")
        self.current_status.setObjectName("Small")

        top_row.addWidget(heading)
        top_row.addStretch(1)
        top_row.addWidget(self.current_status)

        self.cover_label = QLabel()
        self.cover_label.setFixedSize(128, 120)
        self.cover_label.setAlignment(Qt.AlignCenter)

        self.current_title = QLabel("Nothing playing")
        self.current_title.setObjectName("CurrentTitle")
        self.current_title.setWordWrap(True)
        self.current_title.setTextFormat(Qt.PlainText)   # titles come from viewers: never render as HTML

        self.current_requester = QLabel("")
        self.current_requester.setObjectName("Small")
        self.current_requester.setTextFormat(Qt.PlainText)
        self.current_requester.setVisible(False)

        meta_row = QHBoxLayout()
        meta_row.setSpacing(12)

        self.current_time = QLabel("00:00 / --:--")
        self.current_time.setObjectName("Small")

        meta_row.addWidget(self.current_time)

        self.progress_slider = QSlider(Qt.Orientation.Horizontal)
        self.progress_slider.setRange(0, 1000)
        self.progress_slider.setValue(0)
        self.progress_slider.setEnabled(False)
        self.progress_slider.sliderReleased.connect(self._on_slider_released)

        seek_row = QHBoxLayout()
        seek_row.setSpacing(8)

        self.seek_back_btn = QPushButton("-10s")
        self.seek_back_btn.setEnabled(False)
        self.seek_back_btn.clicked.connect(lambda: self._on_seek_delta(-10.0))

        self.seek_forward_btn = QPushButton("+10s")
        self.seek_forward_btn.setEnabled(False)
        self.seek_forward_btn.clicked.connect(lambda: self._on_seek_delta(10.0))

        seek_row.addWidget(self.seek_back_btn)
        seek_row.addWidget(self.seek_forward_btn)
        seek_row.addStretch(1)

        text_col = QVBoxLayout()
        text_col.setSpacing(8)
        text_col.addWidget(self.current_title)
        text_col.addWidget(self.current_requester)
        text_col.addLayout(meta_row)
        text_col.addWidget(self.progress_slider)
        text_col.addLayout(seek_row)

        body = QHBoxLayout()
        body.setSpacing(16)
        body.addWidget(self.cover_label, alignment=Qt.AlignTop)
        body.addLayout(text_col, 1)

        layout.addLayout(top_row)
        layout.addLayout(body)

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

    def _on_slider_released(self) -> None:
        total = controls.duration()
        if total <= 0.0 or not controls.is_seekable():
            return
        ratio = self.progress_slider.value() / 1000.0
        controls.seek_to(ratio * total)
        self._refresh_current_card()

    def _on_seek_delta(self, delta_seconds: float) -> None:
        total = controls.duration()
        if total <= 0.0 or not controls.is_seekable():
            return
        target = controls.elapsed() + delta_seconds
        target = max(0.0, min(target, max(0.0, total - 1.5)))
        controls.seek_to(target)
        self._refresh_current_card()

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
        self._refresh_current_card()

    def _next_text(self) -> str:
        title = controls.next_up() if self._online else None
        if not title:
            return "next: -"
        if len(title) > NEXT_MAX_CHARS:
            title = title[: NEXT_MAX_CHARS - 3] + "..."
        return f"next: {title}"

    @staticmethod
    def _format_mm_ss(seconds: float) -> str:
        total = max(0, int(seconds))
        minutes, secs = divmod(total, 60)
        return f"{minutes:02d}:{secs:02d}"

    def _update_cover(self, path: str | None) -> None:
        if path == self._cover_path:     # _refresh runs every 500 ms, so only reload on change
            return
        self._cover_path = path
        pix = QPixmap(path) if path else QPixmap()
        if pix.isNull():
            self.cover_label.clear()
            self.cover_card.set_cover(None)
        else:
            self.cover_label.setPixmap(
                pix.scaled(
                    96,
                    96,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
            self.cover_card.set_cover(pix)

    def _refresh_current_card(self) -> None:
        title = controls.current() if self._online else None
        total = controls.duration() if self._online else 0.0
        elapsed = controls.elapsed() if self._online else 0.0
        seekable = controls.is_seekable() if self._online else False

        has_song = bool(self._online and title)
        if not has_song:
            self._update_cover(None)
            self._shown_title = None
            self.current_requester.setVisible(False)
            self.current_title.setText("Nothing playing")
            self.current_status.setText("Offline" if not self._online else "Idle")
            self.current_time.setText("00:00 / --:--")
            self.progress_slider.setEnabled(False)
            self.seek_back_btn.setEnabled(False)
            self.seek_forward_btn.setEnabled(False)
            if not self.progress_slider.isSliderDown():
                self.progress_slider.setValue(0)
            return

        self.current_title.setText(title)
        requester = controls.requested_by()
        self.current_requester.setText(f"requested by {requester}" if requester else "")
        self.current_requester.setVisible(bool(requester))
        self._update_cover(controls.cover())
        if title != self._shown_title:
            self._shown_title = title
            for widget in (self.current_title, self.current_requester, self.cover_label):
                fade_in(widget)
        self.current_status.setText("Paused" if controls.is_paused() else "Playing")

        shown_elapsed = min(elapsed, total) if total > 0.0 else elapsed
        total_str = self._format_mm_ss(total) if total > 0.0 else "--:--"
        self.current_time.setText(f"{self._format_mm_ss(shown_elapsed)} / {total_str}")

        can_seek = seekable and total > 0.0
        self.progress_slider.setEnabled(can_seek)
        self.seek_back_btn.setEnabled(can_seek)
        self.seek_forward_btn.setEnabled(can_seek)

        if not self.progress_slider.isSliderDown():
            if total > 0.0:
                ratio = max(0.0, min(1.0, shown_elapsed / total))
                self.progress_slider.setValue(int(ratio * 1000))
            else:
                self.progress_slider.setValue(0)