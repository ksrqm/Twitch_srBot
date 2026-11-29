from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from gui.context import AppContext
from gui.theme.manager import apply_theme, current_name
from gui.theme.palettes import PRESETS

SWATCH_KEYS = ("bg", "surface", "accent", "text")


class AppearancePage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Appearance")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        card = QFrame()
        card.setObjectName("Card")
        inner = QVBoxLayout(card)
        inner.setContentsMargins(20, 16, 20, 16)
        inner.setSpacing(12)

        heading = QLabel("Theme")
        heading.setObjectName("CardTitle")
        hint = QLabel("Applied immediately and remembered for the next start.")
        hint.setObjectName("Muted")

        self.combo = QComboBox()
        self.combo.addItems(list(PRESETS))
        self.combo.setCurrentText(current_name())

        self._swatches: list[QLabel] = []
        swatch_row = QHBoxLayout()
        swatch_row.setSpacing(8)
        for _ in SWATCH_KEYS:
            swatch = QLabel()
            swatch.setFixedSize(36, 24)
            self._swatches.append(swatch)
            swatch_row.addWidget(swatch)
        swatch_row.addStretch()

        inner.addWidget(heading)
        inner.addWidget(hint)
        inner.addWidget(self.combo)
        inner.addLayout(swatch_row)
        layout.addWidget(card)
        layout.addStretch()

        self.combo.currentTextChanged.connect(self._on_changed)
        self._update_swatches(self.combo.currentText())

    def _on_changed(self, name: str) -> None:
        apply_theme(name, save=True)
        self._update_swatches(name)

    def _update_swatches(self, name: str) -> None:
        palette = PRESETS[name]
        for swatch, key in zip(self._swatches, SWATCH_KEYS):
            swatch.setStyleSheet(
                f"background-color: {palette[key]}; border: 1px solid {palette['border']}; border-radius: 4px;"
            )
