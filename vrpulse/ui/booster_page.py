"""Game & PCVR Session Booster UI page."""

from __future__ import annotations

import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from vrpulse.core.booster import (
    BALANCED_GUID,
    HIGH_PERFORMANCE_GUID,
    HogGroup,
    close_hog_groups,
    get_active_power_plan,
    scan_background_hogs,
    set_active_power_plan,
)
from vrpulse.core.settings import SettingsStore
from vrpulse.localization.catalog import TranslationCatalog


class BoosterPage(QWidget):
    def __init__(self, catalog: TranslationCatalog, language: str, settings: SettingsStore) -> None:
        super().__init__()
        self.catalog = catalog
        self.language = language
        self.settings = settings
        self.groups: list[HogGroup] = []
        self._build()
        self.refresh_hogs()
        self.refresh_power_plan()
        self.set_language(language)

    def t(self, key: str, **kwargs: object) -> str:
        return self.catalog.text(self.language, key, **kwargs)

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 8, 20)
        layout.setSpacing(16)

        self.kicker = QLabel(objectName="Eyebrow")
        self.title = QLabel(objectName="HeroTitle")
        self.subtitle = QLabel(objectName="HeroCopy")
        self.subtitle.setWordWrap(True)
        layout.addWidget(self.kicker)
        layout.addWidget(self.title)
        layout.addWidget(self.subtitle)

        card = QFrame(objectName="Card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(10)
        self.summary_label = QLabel(objectName="CardCopy")
        self.summary_label.setWordWrap(True)
        self.hog_list = QListWidget()
        self.hog_list.setMinimumHeight(180)
        self.hog_list.itemChanged.connect(self._sync_buttons)

        btn_row = QHBoxLayout()
        self.scan_btn = QPushButton()
        self.scan_btn.clicked.connect(self.refresh_hogs)
        self.boost_btn = QPushButton(objectName="PrimaryButton")
        self.boost_btn.clicked.connect(self._boost_selected)
        btn_row.addWidget(self.scan_btn)
        btn_row.addWidget(self.boost_btn)
        btn_row.addStretch(1)

        card_layout.addWidget(self.summary_label)
        card_layout.addWidget(self.hog_list)
        card_layout.addLayout(btn_row)
        layout.addWidget(card)

        power_card = QFrame(objectName="HeroCard")
        power_layout = QVBoxLayout(power_card)
        power_layout.setContentsMargins(20, 18, 20, 18)
        power_layout.setSpacing(9)
        self.power_title = QLabel(objectName="CardTitle")
        self.power_desc = QLabel(objectName="CardCopy")
        self.power_desc.setWordWrap(True)
        self.power_status = QLabel(objectName="Muted")
        power_btns = QHBoxLayout()
        self.power_high_btn = QPushButton()
        self.power_high_btn.clicked.connect(lambda: self._switch_power(HIGH_PERFORMANCE_GUID))
        self.power_balanced_btn = QPushButton()
        self.power_balanced_btn.clicked.connect(lambda: self._switch_power(BALANCED_GUID))
        power_btns.addWidget(self.power_high_btn)
        power_btns.addWidget(self.power_balanced_btn)
        power_btns.addStretch(1)
        power_layout.addWidget(self.power_title)
        power_layout.addWidget(self.power_desc)
        power_layout.addWidget(self.power_status)
        power_layout.addLayout(power_btns)
        layout.addWidget(power_card)
        layout.addStretch(1)

    def refresh_hogs(self) -> None:
        extra = self.settings.load().get("custom_hogs", [])
        self.groups = scan_background_hogs(extra if isinstance(extra, list) else None)
        self.hog_list.blockSignals(True)
        self.hog_list.clear()
        for group in self.groups:
            mb = group.rss_bytes / (1024 * 1024)
            item = QListWidgetItem(
                f"{group.display_name} ({group.exe_name})  —  {len(group.pids)} proc · {mb:.0f} MB RAM"
            )
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
            self.hog_list.addItem(item)
        self.hog_list.blockSignals(False)
        self._update_summary()
        self._sync_buttons()

    def _selected_groups(self) -> list[HogGroup]:
        chosen: list[HogGroup] = []
        for idx in range(self.hog_list.count()):
            item = self.hog_list.item(idx)
            if item and item.checkState() == Qt.CheckState.Checked and idx < len(self.groups):
                chosen.append(self.groups[idx])
        return chosen

    def _sync_buttons(self) -> None:
        self.boost_btn.setEnabled(bool(self._selected_groups()))
        is_win = os.name == "nt"
        self.power_high_btn.setEnabled(is_win)
        self.power_balanced_btn.setEnabled(is_win)

    def _update_summary(self) -> None:
        if not self.groups:
            self.summary_label.setText(self.t("boost.empty"))
            return
        total_mb = sum(g.rss_bytes for g in self.groups) / (1024 * 1024)
        self.summary_label.setText(
            self.t("boost.found_summary", count=len(self.groups), mb=f"{total_mb:.0f}")
        )

    def _boost_selected(self) -> None:
        chosen = self._selected_groups()
        if not chosen:
            return
        total_mb = sum(g.rss_bytes for g in chosen) / (1024 * 1024)
        dialog = QMessageBox(self)
        dialog.setIcon(QMessageBox.Icon.Question)
        dialog.setWindowTitle(self.t("boost.confirm_title"))
        dialog.setText(self.t("boost.confirm_body", count=len(chosen), mb=f"{total_mb:.0f}"))
        dialog.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        dialog.setButtonText(QMessageBox.StandardButton.Yes, self.t("common.yes"))
        dialog.setButtonText(QMessageBox.StandardButton.No, self.t("common.no"))
        if dialog.exec() != QMessageBox.StandardButton.Yes:
            return
        result = close_hog_groups(chosen)
        freed_mb = result.estimated_freed_bytes / (1024 * 1024)
        self.refresh_hogs()
        self.summary_label.setText(
            self.t(
                "boost.done_summary",
                groups=result.closed_groups,
                procs=result.closed_processes,
                mb=f"{freed_mb:.0f}",
            )
        )

    def refresh_power_plan(self) -> None:
        active = get_active_power_plan()
        if active is None:
            self.power_status.setText(self.t("boost.power_unavailable"))
        else:
            _guid, name = active
            self.power_status.setText(self.t("boost.power_current", name=name))
        self._sync_buttons()

    def _switch_power(self, guid: str) -> None:
        if set_active_power_plan(guid):
            self.refresh_power_plan()
            self.power_status.setText(
                f"{self.power_status.text()} • {self.t('boost.power_switched')}"
            )
        else:
            self.power_status.setText(self.t("boost.power_failed"))

    def set_language(self, language: str) -> None:
        self.language = language
        self.kicker.setText(self.t("boost.kicker"))
        self.title.setText(self.t("boost.title"))
        self.subtitle.setText(self.t("boost.subtitle"))
        self.scan_btn.setText(self.t("boost.scan_btn"))
        self.boost_btn.setText(self.t("boost.boost_btn"))
        self.power_title.setText(self.t("boost.power_title"))
        self.power_desc.setText(self.t("boost.power_desc"))
        self.power_high_btn.setText(self.t("boost.power_high_btn"))
        self.power_balanced_btn.setText(self.t("boost.power_balanced_btn"))
        self._update_summary()
        self.refresh_power_plan()
