from gui.core.feature import Feature
from gui.features import settings, song_request

# scrollable part of the sidebar: add new features here, one line each
FEATURES: list[Feature] = [
    song_request.FEATURE,
]

# pinned under the sidebar list
SETTINGS: list[Feature] = [
    settings.FEATURE,
]
