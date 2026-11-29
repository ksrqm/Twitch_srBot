from PySide6.QtCore import Property, QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QPushButton


class HoverButton(QPushButton):
    """Button whose hover background fades in/out.

    QSS has no transitions, so the background is painted here. Set the colour in
    the stylesheet with `qproperty-hoverColor: #35373C;`. Text colour and the
    :checked background still come from QSS.
    """

    def __init__(self, *args, duration: int = 140, radius: int = 4, **kwargs):
        super().__init__(*args, **kwargs)
        self._progress = 0.0
        self._color = QColor(0, 0, 0, 0)
        self._radius = radius
        self._anim = QPropertyAnimation(self, b"hoverProgress", self)
        self._anim.setDuration(duration)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def _get_progress(self) -> float:
        return self._progress

    def _set_progress(self, value: float) -> None:
        self._progress = value
        self.update()

    def _get_color(self) -> QColor:
        return self._color

    def _set_color(self, color: QColor) -> None:
        self._color = QColor(color)
        self.update()

    hoverProgress = Property(float, _get_progress, _set_progress)
    hoverColor = Property(QColor, _get_color, _set_color)

    def _animate_to(self, end: float) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._progress)
        self._anim.setEndValue(end)
        self._anim.start()

    def enterEvent(self, event) -> None:
        self._animate_to(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._animate_to(0.0)
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        if self._progress > 0.0 and not self.isChecked() and self._color.alpha() > 0:
            color = QColor(self._color)
            color.setAlphaF(color.alphaF() * self._progress)
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(self.rect(), self._radius, self._radius)
            painter.end()
        super().paintEvent(event)
