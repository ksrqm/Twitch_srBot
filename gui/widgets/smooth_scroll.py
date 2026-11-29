from PySide6.QtCore import QEasingCurve, QPropertyAnimation
from PySide6.QtWidgets import QScrollArea

PIXELS_PER_NOTCH = 90   # one mouse-wheel click


class SmoothScrollArea(QScrollArea):
    """QScrollArea that glides to the new position instead of jumping."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._target: int | None = None
        self._anim = QPropertyAnimation(self.verticalScrollBar(), b"value", self)
        self._anim.setDuration(220)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def wheelEvent(self, event) -> None:
        bar = self.verticalScrollBar()
        delta = event.angleDelta().y()
        # touchpads send pixel deltas and are already smooth; nothing to scroll -> default
        if bar.maximum() == 0 or delta == 0 or not event.pixelDelta().isNull():
            super().wheelEvent(event)
            return

        running = self._anim.state() == QPropertyAnimation.State.Running
        base = self._target if running and self._target is not None else bar.value()
        target = int(max(bar.minimum(), min(bar.maximum(), base - delta / 120 * PIXELS_PER_NOTCH)))
        self._target = target

        self._anim.stop()
        self._anim.setStartValue(bar.value())
        self._anim.setEndValue(target)
        self._anim.start()
        event.accept()
