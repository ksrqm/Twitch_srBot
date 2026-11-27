from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from gui.context import AppContext


class OptionsPage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("Options")
        title.setObjectName("PageTitle")
        hint = QLabel("Settings will be generated here from the schema (Milestone 3).")
        hint.setObjectName("Muted")

        layout.addWidget(title)
        layout.addWidget(hint)
        layout.addStretch()
