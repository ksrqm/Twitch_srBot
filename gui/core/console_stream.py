from PySide6.QtCore import QObject, Signal


class LogEmitter(QObject):
    message = Signal(str)

class StreamToSignal():
    def __init__(self, emitter: LogEmitter, original_stream=None):
        self.emitter = emitter
        self.original_stream = original_stream

    def write(self, text: str):
        if self.original_stream:
            self.original_stream.write(text)

        clean = text.rstrip("\r\n")
        if clean:
            self.emitter.message.emit(clean)

    def flush(self):
        if self.original_stream:
            self.original_stream.flush()
        else:
            pass