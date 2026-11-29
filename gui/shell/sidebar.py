from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from gui.core.feature import Feature
from gui.widgets.hover_button import HoverButton
from gui.widgets.smooth_scroll import SmoothScrollArea

QWIDGETSIZE_MAX = 16777215   # Qt's "no maximum"


class CollapsibleSection(QWidget):
    def __init__(self, title: str, expanded: bool = True, parent=None):
        super().__init__(parent)
        self._title = title
        self._expanded = expanded

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 4)
        layout.setSpacing(2)

        self._header = QPushButton()
        self._header.setObjectName("SidebarHeader")
        self._header.setCursor(Qt.PointingHandCursor)
        self._header.clicked.connect(self.toggle)
        layout.addWidget(self._header)

        self._content = QWidget()
        self._content_layout = QVBoxLayout(self._content)
        self._content_layout.setContentsMargins(10, 2, 0, 2)
        self._content_layout.setSpacing(2)
        layout.addWidget(self._content)

        self._anim = QPropertyAnimation(self._content, b"maximumHeight", self)
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._anim.finished.connect(self._on_anim_finished)

        if not expanded:
            self._content.setMaximumHeight(0)

        self._update_header_text()

    def add_button(self, btn: QPushButton):
        self._content_layout.addWidget(btn)

    def toggle(self):
        self._expanded = not self._expanded
        self._update_header_text()

        # measure now, when the stylesheet is applied; a sizeHint taken while the
        # widget is being built is too small
        self._anim.stop()
        self._anim.setStartValue(self._content.height())
        self._anim.setEndValue(self._content_layout.sizeHint().height() if self._expanded else 0)
        self._anim.start()

    def _on_anim_finished(self):
        if self._expanded:
            self._content.setMaximumHeight(QWIDGETSIZE_MAX)   # let it follow its layout again

    def _update_header_text(self):
        arrow = "▾" if self._expanded else "▸"
        self._header.setText(f"{arrow}  {self._title.upper()}")


class Sidebar(QFrame):
    page_selected = Signal(str)

    def __init__(
            self,
            features: list[Feature],
            pinned: list[Feature] | None = None,
            header: QWidget | None = None,
            footer: QWidget | None = None,
            parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(220)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = SmoothScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        container.setObjectName("SidebarContainer")
        self._list_layout = QVBoxLayout(container)
        self._list_layout.setContentsMargins(8, 10, 8, 10)
        self._list_layout.setSpacing(4)

        self._btn_group = QButtonGroup(self)
        self._btn_group.setExclusive(True)
        self._buttons: dict[str, QPushButton] = {}

        for feature in features:
            self._list_layout.addWidget(self._make_section(feature))

        self._list_layout.addStretch()
        scroll.setWidget(container)

        if header is not None:
            outer.addWidget(header)

        outer.addWidget(scroll, stretch=1)

        if pinned:
            box = QFrame()
            box.setObjectName("SidebarPinned")
            box_layout = QVBoxLayout(box)
            box_layout.setContentsMargins(8, 6, 8, 8)
            box_layout.setSpacing(4)
            for feature in pinned:
                box_layout.addWidget(self._make_section(feature))
            outer.addWidget(box)

        if footer is not None:
            outer.addWidget(footer)

    def _make_section(self, feature: Feature) -> CollapsibleSection:
        section = CollapsibleSection(feature.title, expanded=True)
        for page in feature.pages:
            btn = HoverButton(page.title)
            btn.setObjectName("SidebarItem")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _checked, k=page.key: self.page_selected.emit(k))

            self._btn_group.addButton(btn)
            self._buttons[page.key] = btn
            section.add_button(btn)
        return section

    def select_page(self, key: str):
        btn = self._buttons.get(key)
        if btn is not None:
            btn.setChecked(True)
            self.page_selected.emit(key)