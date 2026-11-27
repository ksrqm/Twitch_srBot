from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable

from PySide6.QtWidgets import QWidget

if TYPE_CHECKING:
    from gui.context import AppContext


@dataclass
class Page:
    key: str
    title: str
    factory: Callable[["AppContext"], QWidget]


@dataclass
class Feature:
    key: str
    title: str
    pages: list[Page]
