from gui.core.feature import Feature, Page
from gui.features.song_request.pages.console import ConsolePage
from gui.features.song_request.pages.dashboard import DashboardPage
from gui.features.song_request.pages.options import OptionsPage
from gui.features.song_request.pages.queue import QueuePage

FEATURE = Feature(
    "song_request",
    "Song Request",
    [
        Page("sr_dashboard", "Dashboard", DashboardPage),
        Page("sr_queue", "Queue", QueuePage),
        Page("sr_console", "Console", ConsolePage),
        Page("sr_options", "Options", OptionsPage),
    ],
)
