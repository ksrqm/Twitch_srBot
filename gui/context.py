from collections.abc import Callable
from dataclasses import dataclass, field

from gui.core.bot_runner import BotRunner
from gui.core.console_stream import LogEmitter


@dataclass
class AppContext:
    runner: BotRunner
    log_emitter: LogEmitter
    go_back: Callable[[], None] = field(default=lambda: None)   # set by MainWindow
