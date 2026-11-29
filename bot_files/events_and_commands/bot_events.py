from bot_files.SongRequest.options import global_options
from bot_files.logger import log_returns

# features add their own startup work here (see SongRequest/events_commands/srbot_events.py)
_ready_hooks = []


def add_ready_hook(hook) -> None:
    if hook not in _ready_hooks:
        _ready_hooks.append(hook)


async def event_ready():
    log_returns.log_event_ready(global_options.channel())
    for hook in list(_ready_hooks):
        try:
            await hook()
        except Exception as e:
            log_returns.log_answer(f"Startup hook failed: {e}")
