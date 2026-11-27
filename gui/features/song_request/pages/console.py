from PySide6.QtWidgets import QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget

from gui.context import AppContext


class ConsolePage(QWidget):
    def __init__(self, ctx: AppContext):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Console")
        title.setObjectName("PageTitle")
        clear_button = QPushButton("Clear")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(clear_button)
        layout.addLayout(header)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumBlockCount(2000)
        self.output.setMinimumHeight(300)
        layout.addWidget(self.output, stretch=1)

        ctx.log_emitter.message.connect(self.output.appendPlainText)
        clear_button.clicked.connect(self.output.clear)
