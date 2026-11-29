from pathlib import Path
from typing import Any

from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QWidget,
)

from gui.features.song_request.schema import OptionFieldSpec


class SchemaFormBuilder(QWidget):
    def __init__(
        self,
        fields: tuple[OptionFieldSpec, ...] | list[OptionFieldSpec],
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self._fields = list(fields)
        self._getters: dict[str, Any] = {}
        self._setters: dict[str, Any] = {}
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QFormLayout(self)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        for spec in self._fields:
            widget, getter, setter = self._create_field_control(spec)
            self._getters[spec.key] = getter
            self._setters[spec.key] = setter
            layout.addRow(spec.label, widget)

    def _create_field_control(self, spec: OptionFieldSpec):
        if spec.field_type == "bool":
            cb = QCheckBox(self)
            return cb, cb.isChecked, lambda v, w=cb: w.setChecked(bool(v))

        if spec.field_type == "int":
            sb = QSpinBox(self)
            lo = spec.min_val if spec.min_val is not None else -1_000_000_000
            hi = spec.max_val if spec.max_val is not None else 1_000_000_000
            sb.setRange(lo, hi)
            return (
                sb,
                sb.value,
                lambda v, w=sb, lo=lo, hi=hi: w.setValue(max(lo, min(hi, int(v)))),
            )

        if spec.field_type == "secret":
            row = QWidget(self)
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 0, 0, 0)
            edit = QLineEdit(row)
            edit.setEchoMode(QLineEdit.EchoMode.Password)
            toggle_btn = QPushButton("Show", row)
            toggle_btn.setCheckable(True)

            def _toggle(checked: bool, e=edit, b=toggle_btn) -> None:
                e.setEchoMode(QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password)
                b.setText("Hide" if checked else "Show")

            toggle_btn.toggled.connect(_toggle)
            h.addWidget(edit)
            h.addWidget(toggle_btn)

            def _get_secret(e=edit) -> str:
                val = e.text().strip()
                if val.lower().startswith("oauth:"):
                    val = val[6:].strip()
                return val

            return row, _get_secret, lambda v, e=edit: e.setText(str(v or ""))

        if spec.field_type == "path":
            row = QWidget(self)
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 0, 0, 0)
            edit = QLineEdit(row)
            browse_btn = QPushButton("Browse…", row)

            def _browse(e=edit) -> None:
                start_dir = e.text().strip() or str(Path.home())
                chosen = QFileDialog.getExistingDirectory(self, f"Select folder — {spec.label}", start_dir)
                if chosen:
                    e.setText(str(Path(chosen)))

            browse_btn.clicked.connect(_browse)
            h.addWidget(edit)
            h.addWidget(browse_btn)

            def _get_path(e=edit) -> str:
                raw = e.text().strip()
                if not raw:
                    return ""
                return str(Path(raw))

            return row, _get_path, lambda v, e=edit: e.setText(str(v or ""))

        if spec.field_type == "list":
            edit = QLineEdit(self)
            edit.setPlaceholderText("Comma-separated values")

            def _get_list(e=edit, key=spec.key) -> list[str]:
                parts = [item.strip() for item in e.text().split(",")]
                cleaned: list[str] = []
                for item in parts:
                    if not item:
                        continue
                    if key == "USERS_WITH_PERMS":
                        item = item.lstrip("@").lower()
                    elif key == "BANNED_WORDS":
                        item = item.lower()
                    if item and item not in cleaned:
                        cleaned.append(item)
                return cleaned

            def _set_list(v, e=edit) -> None:
                if isinstance(v, (list, tuple)):
                    e.setText(", ".join(str(x).strip() for x in v if str(x).strip()))
                else:
                    e.setText(str(v or ""))

            return edit, _get_list, _set_list

        # Default: "str" (e.g. TWITCH_CHANNEL)
        edit = QLineEdit(self)

        def _get_str(e=edit, key=spec.key) -> str:
            val = e.text().strip()
            if key == "TWITCH_CHANNEL":
                val = val.lstrip("#@").lower()
            return val

        return edit, _get_str, lambda v, e=edit: e.setText(str(v or ""))

    def load(self, values: dict[str, Any]) -> None:
        for spec in self._fields:
            val = values.get(spec.key, spec.default)
            setter = self._setters.get(spec.key)
            if setter:
                setter(val)

    def collect(self) -> dict[str, Any]:
        return {spec.key: self._getters[spec.key]() for spec in self._fields}