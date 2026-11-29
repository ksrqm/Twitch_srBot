from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal

FieldType = Literal["bool", "int", "str", "path", "list", "secret"]
StoreKind = Literal["global", "sr"]


@dataclass(frozen=True)
class OptionFieldSpec:
    key: str
    label: str
    field_type: FieldType
    store: StoreKind
    group: str = ""   # fields with the same group share one card
    default: Any = None
    min_val: int | None = None
    max_val: int | None = None
    requires_restart: bool = False
    normalize: Callable[[str], str] | None = None   # applied to str / every list item
