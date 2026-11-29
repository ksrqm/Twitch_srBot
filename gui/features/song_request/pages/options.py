from collections.abc import Callable
from typing import Any

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from bot_files.SongRequest.options.options_handling import DEFAULT_SR_OPTIONS, sr_options
from bot_files.SongRequest.player import player_setup
from gui.features.song_request.schema import SR_FIELDS, validate_sr
from gui.theme.animations import fade_in
from gui.theme.utils import set_props
from gui.widgets.form_builder import SchemaFormBuilder


class OptionsPage(QWidget):
    def __init__(
        self,
        ctx: Any = None,
        parent: QWidget | None = None,
        on_options_saved: Callable[[dict[str, Any]], None] | None = None,
    ):
        super().__init__(parent)
        self.ctx = ctx
        self._on_options_saved = on_options_saved
        self._build_ui()
        self.reload_from_store()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Options", self)
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        hint = QLabel(
            "Cooldowns and limits apply on subsequent requests. Restart the bot if stream/player hooks require a clean reload.",
            self,
        )
        hint.setObjectName("Muted")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.form = SchemaFormBuilder(SR_FIELDS, parent=self)
        layout.addWidget(self.form)

        buttons = QHBoxLayout()
        self.save_btn = QPushButton("Save", self)
        self.reset_btn = QPushButton("Reset to defaults", self)

        self.save_btn.clicked.connect(self._on_save_clicked)
        self.reset_btn.clicked.connect(self._on_reset_clicked)
        set_props(self.reset_btn, role="secondary")

        buttons.addWidget(self.save_btn)
        buttons.addWidget(self.reset_btn)
        buttons.addStretch()
        layout.addLayout(buttons)

        self.status_label = QLabel("", self)
        self.status_label.setObjectName("Muted")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        layout.addStretch()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        # volume can change on the Dashboard / via chat; don't save a stale value
        self.form.set_value("VOLUME", player_setup.player.volume)

    def _set_status(self, text: str) -> None:
        self.status_label.setText(text)
        if text:
            fade_in(self.status_label)

    def reload_from_store(self) -> None:
        sr_options.load()
        self.form.load(sr_options.as_dict())
        self._set_status("Loaded options.")

    def _on_reset_clicked(self) -> None:
        self.form.load(DEFAULT_SR_OPTIONS)
        self._set_status("Loaded default values into form. Click Save to persist.")

    def _on_save_clicked(self) -> None:
        values = self.form.collect()
        error = validate_sr(values)
        if error:
            self._set_status(f"Not saved: {error}")
            return

        before = sr_options.as_dict()
        try:
            sr_options.update(values)
        except OSError as exc:
            self._set_status(f"Failed to save options: {exc}")
            return

        player_setup.player.set_volume(values["VOLUME"], persist=False)   # already saved above
        restart = [f.label for f in SR_FIELDS if f.requires_restart and before[f.key] != values[f.key]]
        msg = "Saved Song Request options."
        if restart:
            msg += " Restart the bot to apply: " + ", ".join(restart)
        self._set_status(msg)
        if self._on_options_saved is not None:
            self._on_options_saved(values)