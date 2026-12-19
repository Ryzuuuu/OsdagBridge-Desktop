"""
Expert settings popup for the optimizer (Optimization > Optimizer Settings).

Fields come from OPTIMIZER_EXPERT_SETTINGS_SCHEMA and are built with UIBuilder,
so edits flow through AdditionalInputs._on_field_edited like any other input.
Cancel restores the values the dialog was opened with.

Usage:
    OptimizerExpertDialog(dialog=additional_inputs, parent=additional_inputs).exec()
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLineEdit, QPushButton, QVBoxLayout, QWidget

from osdagbridge_core.bridge_types.plate_girder.ui_fields_additional_input import (
    OPTIMIZER_EXPERT_SETTINGS_SCHEMA,
)
from osdagbridge_core.utils.common import TYPE_TEXTBOX
from osdagbridge_desktop.ui.utils.custom_titlebar import CustomTitleBar
from osdagbridge_desktop.ui.utils.custom_cursors import pointing_hand_cursor


def _schema_textbox_ids(schema: dict) -> list[str]:
    return [
        f["id"]
        for section in schema.get("sections", [])
        for row in section.get("rows", [])
        for f in row.get("fields", [])
        if isinstance(f, dict) and f.get("type") == TYPE_TEXTBOX
    ]


class OptimizerExpertDialog(QDialog):
    def __init__(self, dialog, parent=None):
        super().__init__(parent)
        from osdagbridge_desktop.ui.dialogs.additional_input.ui_builder.common_ui_builder import UIBuilder

        self._dialog = dialog
        self._keys = _schema_textbox_ids(OPTIMIZER_EXPERT_SETTINGS_SCHEMA)
        self._initial = {k: dialog.working_input_dict.get(k) for k in self._keys}

        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowSystemMenuHint)
        self.setWindowModality(Qt.ApplicationModal)
        self.setMinimumWidth(460)
        self.setStyleSheet("QDialog { background: #ffffff; border: 1px solid #90AF13; }")

        root = QVBoxLayout(self)
        root.setContentsMargins(1, 1, 1, 1)
        root.setSpacing(0)

        title_bar = CustomTitleBar(parent=self)
        title_bar.setTitle("Optimizer Expert Settings")
        root.addWidget(title_bar)

        body = UIBuilder(
            owner=dialog,
            schema=OPTIMIZER_EXPERT_SETTINGS_SCHEMA,
            card_title="",
            main_widget_object_name=OPTIMIZER_EXPERT_SETTINGS_SCHEMA["id"],
            additional_input_instance=dialog,
            with_scroll=False,
            filler_column_index=None,
        )
        root.addWidget(body)

        # Fill from working_input_dict (these widgets are not under the main dialog)
        for key in self._keys:
            w = body.findChild(QLineEdit, key)
            if w is not None:
                w.blockSignals(True)
                w.setText(str(self._initial.get(key) or ""))
                w.blockSignals(False)

        buttons = QWidget(self)
        row = QHBoxLayout(buttons)
        row.setContentsMargins(12, 8, 12, 12)
        row.addStretch()
        cancel_btn = QPushButton("Cancel")
        ok_btn = QPushButton("OK")
        for btn in (cancel_btn, ok_btn):
            btn.setCursor(pointing_hand_cursor())
            btn.setFixedWidth(110)
            btn.setStyleSheet(
                "QPushButton { background: #ffffff; border: 1px solid #000; border-radius: 6px;"
                " padding: 5px; font-size: 11px; font-weight: bold; }"
                "QPushButton:hover { background: #f0f0f0; }"
            )
            row.addWidget(btn)
        root.addWidget(buttons)

        cancel_btn.clicked.connect(self.reject)
        ok_btn.clicked.connect(self._accept)

    def _accept(self):
        # Commit any field still being edited (editingFinished may not have fired)
        focus = self.focusWidget()
        if isinstance(focus, QLineEdit):
            focus.editingFinished.emit()
        self.accept()

    def reject(self):
        for key, value in self._initial.items():
            self._dialog.working_input_dict[key] = value
        super().reject()
