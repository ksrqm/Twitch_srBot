from PySide6.QtCore import QEasingCurve, QPropertyAnimation
from PySide6.QtWidgets import QGraphicsOpacityEffect, QWidget


def fade_in(widget: QWidget, duration: int = 180) -> None:
    """Fade a widget from transparent to opaque. The effect is removed at the end,
    because a graphics effect left on a widget slows down repainting."""
    old = getattr(widget, "_fade_anim", None)
    if old is not None:
        old.stop()

    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)

    anim = QPropertyAnimation(effect, b"opacity", widget)
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    anim.finished.connect(lambda w=widget: w.setGraphicsEffect(None))
    widget._fade_anim = anim
    anim.start()
