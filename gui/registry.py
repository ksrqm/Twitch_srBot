from dataclasses import dataclass
from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from gui.context import AppContext


@dataclass
class Page:
    key: str
    title: str
    factory: Callable[[AppContext], QWidget]


@dataclass
class Feature:
    key: str
    title: str
    pages: list[Page]


def _placeholder(title: str) -> Callable[[AppContext], QWidget]:
    def factory(_ctx: AppContext) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        label = QLabel(title)
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 20px; font-weight: 600;")
        layout.addWidget(label)
        return page

    return factory


FEATURES: list[Feature] = [
    Feature(
        "song_request",
        "Song Request",
        [
            Page("sr_dashboard", "Dashboard", _placeholder("Dashboard")),
            Page("sr_console", "Console", _placeholder("Console")),
            Page("sr_options", "Options", _placeholder("Options")),
        ],
    ),
]