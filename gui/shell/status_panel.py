from PySide6.QtWidgets import QFrame, QVBoxLayout

from gui.context import AppContext
from gui.widgets.bot_status import BotToggleButton, StatusBadge


class StatusPanel(QFrame):
    """Always-visible bot status and Start/Stop, shown under the sidebar items."""

    def __init__(self, ctx: AppContext, parent=None):
        super().__init__(parent)
        self.setObjectName("StatusPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(8)
        layout.addWidget(StatusBadge(ctx.runner))
        layout.addWidget(BotToggleButton(ctx.runner))
