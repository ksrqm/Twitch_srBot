from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from gui.context import AppContext
from gui.widgets.bot_status import BotToggleButton, StatusBadge


class DashboardPage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(12)

        heading = QLabel("Song Request Bot")
        heading.setObjectName("CardTitle")
        hint = QLabel("Connects to Twitch chat and starts the music player.")
        hint.setObjectName("Muted")

        button = BotToggleButton(ctx.runner)
        button.setMinimumWidth(160)

        card_layout.addWidget(heading)
        card_layout.addWidget(StatusBadge(ctx.runner))
        card_layout.addWidget(hint)
        card_layout.addWidget(button, alignment=Qt.AlignLeft)

        layout.addWidget(card)
        layout.addStretch()
