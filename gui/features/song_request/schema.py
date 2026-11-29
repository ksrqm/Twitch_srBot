from dataclasses import dataclass
from typing import Any, Literal

from bot_files.SongRequest.options.options_handling import DEFAULT_SR_OPTIONS
from bot_files.SongRequest.options.global_options import DEFAULT_GLOBAL_OPTIONS

FieldType = Literal["bool", "int", "str", "path", "list", "secret"]
StoreKind = Literal["global", "sr"]


@dataclass(frozen=True)
class OptionFieldSpec:
    key: str
    label: str
    field_type: FieldType
    store: StoreKind
    min_val: int | None = None
    max_val: int | None = None
    requires_restart: bool = False

    @property
    def default(self) -> Any:
        source = DEFAULT_GLOBAL_OPTIONS if self.store == "global" else DEFAULT_SR_OPTIONS
        return source[self.key]


GLOBAL_FIELDS: tuple[OptionFieldSpec, ...] = (
    OptionFieldSpec(
        key="TWITCH_TOKEN",
        label="Twitch Token",
        field_type="secret",
        store="global",
        requires_restart=True,
    ),
    OptionFieldSpec(
        key="TWITCH_CHANNEL",
        label="Twitch Channel",
        field_type="str",
        store="global",
        requires_restart=True,
    ),
    OptionFieldSpec(
        key="USERS_WITH_PERMS",
        label="Users with permissions",
        field_type="list",
        store="global",
        requires_restart=False,
    ),
)

SR_FIELDS: tuple[OptionFieldSpec, ...] = (
    OptionFieldSpec(
        key="AUTO_PLAYLIST",
        label="Auto playlist",
        field_type="bool",
        store="sr",
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="OSU_STATE",
        label="osu! integration",
        field_type="bool",
        store="sr",
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="OSU_SONGS_PATH",
        label="osu! Songs folder",
        field_type="path",
        store="sr",
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="LOCAL_PLAYLIST_PATH",
        label="Local playlist folder",
        field_type="path",
        store="sr",
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="VOLUME",
        label="Volume",
        field_type="int",
        store="sr",
        min_val=0,
        max_val=100,
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="MAX_SONG_LENGTH",
        label="Max song length (s)",
        field_type="int",
        store="sr",
        min_val=1,
        max_val=36000,
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="BANNED_WORDS",
        label="Banned words",
        field_type="list",
        store="sr",
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="SONG_USER_COOLDOWN",
        label="User cooldown (s)",
        field_type="int",
        store="sr",
        min_val=0,
        max_val=86400,
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="SONG_GLOBAL_COOLDOWN",
        label="Global cooldown (s)",
        field_type="int",
        store="sr",
        min_val=0,
        max_val=86400,
        requires_restart=False,
    ),
    OptionFieldSpec(
        key="RASCAL_REPLY_COOLDOWN",
        label="Rascal reply cooldown (s)",
        field_type="int",
        store="sr",
        min_val=0,
        max_val=86400,
        requires_restart=False,
    ),
)