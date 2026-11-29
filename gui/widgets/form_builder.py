from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QFrame,
    QLabel,
    QVBoxLayout,
    QCheckBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QWidget,
)

from gui.core.options_schema import OptionFieldSpec
from gui.theme.utils import set_props


class _NoWheelSpinBox(QSpinBox):
    """Scrolling the page must not change the value."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)   # no up/down arrows
        self.setMinimumWidth(110)
        self.setMaximumWidth(160)

    def wheelEvent(self, event):
        event.ignore()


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
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(16)

        forms: dict[str, QFormLayout] = {}   # one card per group, in order of appearance
        for spec in self._fields:
            if spec.group not in forms:
                forms[spec.group] = self._add_card(root, spec.group)
            widget, getter, setter = self._create_field_control(spec)
            self._getters[spec.key] = getter
            self._setters[spec.key] = setter
            forms[spec.group].addRow(spec.label, widget)

    def _add_card(self, root: QVBoxLayout, title: str) -> QFormLayout:
        card = QFrame(self)
        card.setObjectName("Card")
        outer = QVBoxLayout(card)
        outer.setContentsMargins(20, 16, 20, 16)
        outer.setSpacing(12)
        if title:
            heading = QLabel(title, card)
            heading.setObjectName("CardTitle")
            outer.addWidget(heading)
        form = QFormLayout()
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        form.setHorizontalSpacing(20)
        form.setVerticalSpacing(12)
        outer.addLayout(form)
        root.addWidget(card)
        return form

    def _create_field_control(self, spec: OptionFieldSpec):
        if spec.field_type == "bool":
            cb = QCheckBox(self)
            return cb, cb.isChecked, lambda v, w=cb: w.setChecked(bool(v))

        if spec.field_type == "int":
            sb = _NoWheelSpinBox(self)
            lo = spec.min_val if spec.min_val is not None else -1_000_000_000
            hi = spec.max_val if spec.max_val is not None else 1_000_000_000
            sb.setRange(lo, hi)
            def _set_int(v, w=sb, lo=lo, hi=hi, default=spec.default) -> None:
                try:
                    number = int(v)
                except (TypeError, ValueError):
                    number = int(default or 0)   # wrong type in the JSON file
                w.setValue(max(lo, min(hi, number)))

            return sb, sb.value, _set_int

        if spec.field_type == "secret":
            row = QWidget(self)
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 0, 0, 0)
            edit = QLineEdit(row)
            edit.setEchoMode(QLineEdit.EchoMode.Password)
            toggle_btn = QPushButton("Show", row)
            toggle_btn.setCheckable(True)
            set_props(toggle_btn, role="secondary")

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
            set_props(browse_btn, role="secondary")

            def _browse(_checked=False, e=edit) -> None:   # clicked() passes a bool first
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

            def _get_list(e=edit, norm=spec.normalize) -> list[str]:
                parts = [item.strip() for item in e.text().split(",")]
                cleaned: list[str] = []
                for item in parts:
                    if not item:
                        continue
                    if norm:
                        item = norm(item)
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

        def _get_str(e=edit, norm=spec.normalize) -> str:
            val = e.text().strip()
            return norm(val) if norm else val

        return edit, _get_str, lambda v, e=edit: e.setText(str(v or ""))

    def load(self, values: dict[str, Any]) -> None:
        for spec in self._fields:
            val = values.get(spec.key, spec.default)
            setter = self._setters.get(spec.key)
            if setter:
                setter(val)

    def set_value(self, key: str, value: Any) -> None:
        setter = self._setters.get(key)
        if setter:
            setter(value)

    def collect(self) -> dict[str, Any]:
        return {spec.key: self._getters[spec.key]() for spec in self._fields}