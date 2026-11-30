DEFAULT_DARK = {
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


MIDNIGHT = {
    **DEFAULT_DARK,
    "bg": "#0F1115",
    "surface": "#14171C",
    "surface_dark": "#0B0D10",
    "hover": "#1B1F26",
    "selected": "#242934",
    "border": "#07080A",
    "accent": "#7C5CFF",
    "accent_hover": "#6A49E8",
    "secondary_hover": "#2E3440",
}

GRAPHITE = {
    **DEFAULT_DARK,
    "bg": "#2B2B2D",
    "surface": "#242426",
    "surface_dark": "#1B1B1D",
    "hover": "#303033",
    "selected": "#3A3A3E",
    "border": "#161617",
    "accent": "#14A3A3",
    "accent_hover": "#0F8383",
    "secondary_hover": "#46464B",
}

SAKURA = {
    **DEFAULT_DARK,
    "bg": "#1A1418",
    "surface": "#231A20",
    "surface_dark": "#140F12",
    "hover": "#2C2028",
    "selected": "#382833",
    "border": "#100B0E",
    "accent": "#F472B6",
    "accent_hover": "#DB529B",
    "text": "#FDF2F8",
    "text_muted": "#B89BA9",
    "secondary_hover": "#44323E",
}

SAKURA_PINK = {
    **DEFAULT_DARK,
    "bg": "#FFF5F9",
    "surface": "#FFE8F1",
    "surface_dark": "#FAD8E6",
    "hover": "#FFD6E7",
    "selected": "#FFC2DA",
    "accent": "#E84A96",
    "accent_hover": "#CC357E",
    "text": "#361827",
    "text_muted": "#7D4E65",
    "border": "#F2BFD4",
    "online": "#1F9D55",
    "offline": "#9E788B",
    "danger": "#D62839",
    "danger_hover": "#AD1D2B",
    "online_hover": "#177E43",
    "warning": "#D98A1C",
    "secondary_hover": "#F5B5CF",
}

DEFAULT_PRESET = "Midnight"

PRESETS = {
    "Midnight": MIDNIGHT,
    "Sakura": SAKURA,
    "Sakura Pink": SAKURA_PINK,
    "Graphite": GRAPHITE,
    "Discord Dark": DEFAULT_DARK,
}