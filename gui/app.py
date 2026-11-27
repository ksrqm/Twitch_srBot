import sys
import threading
import time

from gui.console_stream import LogEmitter, StreamToSignal

from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QPlainTextEdit, QPushButton, QWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("srBot")
        self.resize(800, 600)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.console = QPlainTextEdit()
        self.console.setReadOnly(True)
        self.console.setMaximumBlockCount(2000)

        self.log_emitter = LogEmitter()
        self.log_emitter.message.connect(self.console.appendPlainText)

        self._orig_stdout = sys.stdout
        self._orig_stderr = sys.stderr
        sys.stdout = StreamToSignal(self.log_emitter, self._orig_stdout)
        sys.stderr = StreamToSignal(self.log_emitter, self._orig_stderr)

        self.testButton = QPushButton("Test")
        self.testButton.clicked.connect(self.on_test_clicked)

        layout.addWidget(self.console)
        layout.addWidget(self.testButton)


    def on_test_clicked(self):
        def worker():
            for i in range(5):
                print(f"line {i}")
                time.sleep(0.5)

        threading.Thread(target=worker, daemon=True).start()

    def closeEvent(self, event):
        sys.stdout = self._orig_stdout
        sys.stderr = self._orig_stderr
        super().closeEvent(event)

