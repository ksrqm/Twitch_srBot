from bot_files.SongRequest.options.global_options import DEFAULT_GLOBAL_OPTIONS as G
from gui.core.options_schema import OptionFieldSpec


def _login(text: str) -> str:
    return text.lstrip("#@").lower()


def _g(key, label, ftype, **kw):
    return OptionFieldSpec(key, label, ftype, "global", default=G[key], **kw)


GLOBAL_FIELDS: tuple[OptionFieldSpec, ...] = (
    _g("TWITCH_TOKEN", "Twitch Token", "secret", requires_restart=True, group="Twitch"),
    _g("TWITCH_CHANNEL", "Twitch Channel", "str", requires_restart=True, normalize=_login, group="Twitch"),
    _g("USERS_WITH_PERMS", "Users with permissions", "list", normalize=_login, group="Permissions"),
)
