DISCORD_DARK = {
    "bg": "#313338",
    "surface": "#2B2D31",
    "surface_dark": "#232428",
    "hover": "#35373C",
    "selected": "#404249",
    "accent": "#5865F2",
    "accent_hover": "#4752C4",
    "text": "#F2F3F5",
    "text_muted": "#949BA4",
    "border": "#1E1F22",
    "online": "#23A55A",
    "offline": "#80848E",
    "danger": "#DA373C",
    "danger_hover": "#A12828",
    "online_hover": "#1E8E4C",
    "warning": "#F0B232",
    "secondary_hover": "#4E5058",
}

# every preset must define every key of DISCORD_DARK; overrides only
MIDNIGHT = {**DISCORD_DARK,
    "bg": "#0F1115", "surface": "#14171C", "surface_dark": "#0B0D10",
    "hover": "#1B1F26", "selected": "#242934", "border": "#07080A",
    "accent": "#7C5CFF", "accent_hover": "#6A49E8", "secondary_hover": "#2E3440",
}

GRAPHITE = {**DISCORD_DARK,
    "bg": "#2B2B2D", "surface": "#242426", "surface_dark": "#1B1B1D",
    "hover": "#303033", "selected": "#3A3A3E", "border": "#161617",
    "accent": "#14A3A3", "accent_hover": "#0F8383", "secondary_hover": "#46464B",
}

DEFAULT_PRESET = "Discord Dark"
PRESETS = {
    "Discord Dark": DISCORD_DARK,
    "Midnight": MIDNIGHT,
    "Graphite": GRAPHITE,
}
