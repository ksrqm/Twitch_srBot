from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from gui.context import AppContext
from gui.features.song_request import controls
from gui.theme.animations import fade_in
from gui.theme.utils import set_props

REFRESH_MS = 750
THUMB_W, THUMB_H = 96, 54     # 16:9, same as YouTube's mqdefault (320x180)
THUMB_RADIUS = 6
TITLE_MAX_CHARS = 90
NOTE_MS = 3000
PIXMAP_CACHE_MAX = 200


def format_duration(seconds) -> str:
    if not seconds or seconds <= 0:
        return "--:--"
    hours, rest = divmod(int(seconds), 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def shorten(text: str, limit: int = TITLE_MAX_CHARS) -> str:
    return text if len(text) <= limit else text[: limit - 3] + "..."


def load_thumb(path: str) -> QPixmap | None:
    """Cover cropped to THUMB_W x THUMB_H with rounded corners, no background effects."""
    src = QPixmap(path)
    if src.isNull():
        return None
    scaled = src.scaled(
        THUMB_W,
        THUMB_H,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    out = QPixmap(THUMB_W, THUMB_H)
    out.fill(Qt.GlobalColor.transparent)
    painter = QPainter(out)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    clip = QPainterPath()
    clip.addRoundedRect(0, 0, THUMB_W, THUMB_H, THUMB_RADIUS, THUMB_RADIUS)
    painter.setClipPath(clip)
    painter.drawPixmap(
        (THUMB_W - scaled.width()) // 2,
        (THUMB_H - scaled.height()) // 2,
        scaled,
    )
    painter.end()
    return out


class QueuePage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        self._ids: list | None = None        # last rendered ids: rebuild only when they change
        self._known_ids: set = set()         # fade in only rows we haven't shown before
        self._thumbs: dict[str, QPixmap] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Queue")
        title.setObjectName("PageTitle")
        self.summary = QLabel("")
        self.summary.setObjectName("Small")
        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(self.summary)
        layout.addLayout(header)

        self.empty_label = QLabel("Queue is empty")
        self.empty_label.setObjectName("Muted")
        layout.addWidget(self.empty_label)

        self.rows_layout = QVBoxLayout()
        self.rows_layout.setSpacing(8)
        layout.addLayout(self.rows_layout)

        self.note = QLabel("")
        self.note.setObjectName("Small")
        layout.addWidget(self.note)
        layout.addStretch()

        self._timer = QTimer(self)
        self._timer.setInterval(REFRESH_MS)
        self._timer.timeout.connect(self._refresh)

    # ---------- only poll while the page is visible ----------
    def showEvent(self, event):
        super().showEvent(event)
        self._refresh()
        self._timer.start()

    def hideEvent(self, event):
        self._timer.stop()
        super().hideEvent(event)

    # ---------- state ----------
    def _refresh(self) -> None:
        items = controls.queue_items()
        ids = [item["id"] for item in items]
        if ids == self._ids:
            return                      # nothing changed: no flicker, scroll position stays
        self._ids = ids
        self._rebuild(items)

    def _rebuild(self, items: list[dict]) -> None:
        while self.rows_layout.count():
            child = self.rows_layout.takeAt(0).widget()
            if child is not None:
                child.setParent(None)
                child.deleteLater()

        for index, item in enumerate(items, start=1):
            row = self._build_row(index, item)
            self.rows_layout.addWidget(row)
            if item["id"] not in self._known_ids:
                fade_in(row)
        self._known_ids = {item["id"] for item in items}

        self.empty_label.setVisible(not items)
        self.summary.setText(self._summary_text(items))

    @staticmethod
    def _summary_text(items: list[dict]) -> str:
        if not items:
            return ""
        total = sum(item["duration"] or 0 for item in items)
        noun = "song" if len(items) == 1 else "songs"
        return f"{len(items)} {noun} · {format_duration(total)}"

    def _thumb(self, path: str | None) -> QPixmap | None:
        if not path:
            return None
        pix = self._thumbs.get(path)
        if pix is None:
            pix = load_thumb(path)
            if pix is None:
                return None
            if len(self._thumbs) >= PIXMAP_CACHE_MAX:
                self._thumbs.clear()
            self._thumbs[path] = pix
        return pix

    # ---------- one row ----------
    def _build_row(self, index: int, item: dict) -> QFrame:
        row = QFrame()
        row.setObjectName("Card")
        row.setAttribute(Qt.WA_StyledBackground, True)

        layout = QHBoxLayout(row)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(12)

        number = QLabel(str(index))
        number.setObjectName("Muted")
        number.setMinimumWidth(20)
        number.setAlignment(Qt.AlignCenter)

        thumb = QLabel()
        thumb.setFixedSize(THUMB_W, THUMB_H)
        thumb.setAlignment(Qt.AlignCenter)
        pix = self._thumb(item.get("cover"))
        if pix is not None:
            thumb.setPixmap(pix)
        else:
            thumb.setText("♪")          # placeholder when the cover couldn't be downloaded
            thumb.setObjectName("Muted")

        title = QLabel(shorten(item["title"]))
        title.setObjectName("CardTitle")
        title.setWordWrap(True)
        title.setTextFormat(Qt.PlainText)        # viewer-controlled text: never HTML

        requester = QLabel(f"requested by {item['user']}")
        requester.setObjectName("Small")
        requester.setTextFormat(Qt.PlainText)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        text_col.addWidget(title)
        text_col.addWidget(requester)

        duration = QLabel(format_duration(item["duration"]))
        duration.setObjectName("Small")

        remove = QPushButton("Remove")
        set_props(remove, role="secondary")
        # clicked passes a bool first, so it has to be swallowed by _checked
        remove.clicked.connect(lambda _checked=False, i=item["id"]: self._on_remove(i))

        layout.addWidget(number)
        layout.addWidget(thumb)
        layout.addLayout(text_col, 1)
        layout.addWidget(duration)
        layout.addWidget(remove)
        return row

    # ---------- actions ----------
    def _on_remove(self, song_id) -> None:
        removed = controls.remove_from_queue(song_id)
        self._refresh()                           # immediately, don't wait for the timer
        self.note.setText("" if removed else "Already playing or removed")
        if not removed:
            QTimer.singleShot(NOTE_MS, self.note.clear)