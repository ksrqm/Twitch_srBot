from PySide6.QtWidgets import QWidget


def set_props(widget: QWidget, **props) -> None:
    """Set dynamic properties and re-apply the style sheet so [prop="x"] selectors update."""
    for name, value in props.items():
        widget.setProperty(name, value)
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)
