from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from bot_files.paths import app_dir, resource_path


class LogoPanel(QFrame):
    """App logo shown at the top of the sidebar."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("LogoPanel")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 10)
        layout.setSpacing(10)

        icon_label = QLabel()
        icon_label.setFixedSize(44, 44)
        icon_label.setAlignment(Qt.AlignCenter)

        project_root = Path(__file__).resolve().parents[2]
        icon_path = resource_path("resources", "Icons", "PNG", "SRBOT ICON 128x128.png")
        pixmap = QPixmap(str(icon_path))

        if pixmap.isNull():
            icon_label.setText("SR")
        else:
            scaled = pixmap.scaled(
                44,
                44,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            icon_label.setPixmap(scaled)

        text_col = QVBoxLayout()
        text_col.setContentsMargins(0, 0, 0, 0)
        text_col.setSpacing(1)

        title_label = QLabel("Wabbitio")
        title_label.setObjectName("LogoTitle")

        subtitle_label = QLabel("Multi Function\nTwitch Bot")
        subtitle_label.setObjectName("Muted")

        text_col.addWidget(title_label)
        text_col.addWidget(subtitle_label)

        layout.addWidget(icon_label)
        layout.addLayout(text_col, stretch=1)