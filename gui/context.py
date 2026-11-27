from dataclasses import dataclass

from gui.bridge import BotRunner
from gui.core.console_stream import LogEmitter


@dataclass
class AppContext:
    runner: BotRunner
    log_emitter: LogEmitter