from gui.core.feature import Feature, Page
from gui.features.settings.pages.appearance import AppearancePage
from gui.features.settings.pages.secrets import SecretsPage

# add more settings tabs here (language, animations, ...): one Page each
FEATURE = Feature(
    "settings",
    "Settings",
    [
        Page("settings_secrets", "Secrets", SecretsPage),
        Page("settings_appearance", "Appearance", AppearancePage),
    ],
)
