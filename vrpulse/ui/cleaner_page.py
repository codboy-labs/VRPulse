"""Shader & VR Log Cleaner UI page."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from vrpulse.core.cleaner import CacheTarget, clean_selected_targets, scan_caches
from vrpulse.localization.catalog import TranslationCatalog


class CleanerPage(QWidget):
    def __init__(self, catalog: TranslationCatalog, language: str) -> None:
        super().__init__()
        self.catalog = catalog
        self.language = language
        self.targets: list[CacheTarget] = []
        self.row_widgets: list[tuple[QCheckBox, QLabel, QLabel]] = []
        self._build()
        self.rescan()
        self.set_language(language)

    def t(self, key: str, **kwargs: object) -> str:
        return self.catalog.text(self.language, key, **kwargs)

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 8, 20)
        layout.setSpacing(15)

        self.kicker = QLabel(objectName="Eyebrow")
        self.title = QLabel(objectName="HeroTitle")
        self.subtitle = QLabel(objectName="HeroCopy")
        self.subtitle.setWordWrap(True)
        layout.addWidget(self.kicker)
        layout.addWidget(self.title)
        layout.addWidget(self.subtitle)

        self.summary_label = QLabel(objectName="CardCopy")
        layout.addWidget(self.summary_label)

        self.cards_box = QVBoxLayout()
        self.cards_box.setSpacing(10)
        layout.addLayout(self.cards_box)

        btns = QHBoxLayout()
        self.scan_btn = QPushButton()
        self.scan_btn.clicked.connect(self.rescan)
        self.clean_btn = QPushButton(objectName="PrimaryButton")
        self.clean_btn.clicked.connect(self._clean_checked)
        btns.addWidget(self.scan_btn)
        btns.addWidget(self.clean_btn)
        btns.addStretch(1)
        layout.addLayout(btns)
        layout.addStretch(1)

    def rescan(self) -> None:
        self.targets = scan_caches()
        while self.cards_box.count():
            item = self.cards_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.row_widgets.clear()

        for target in self.targets:
            card = QFrame(objectName="Card")
            row = QHBoxLayout(card)
            row.setContentsMargins(18, 14, 18, 14)
            left = QVBoxLayout()
            checkbox = QCheckBox(self.t(target.title_key))
            checkbox.setChecked(target.file_count > 0)
            checkbox.setEnabled(target.file_count > 0)
            checkbox.toggled.connect(self._sync_clean_btn)
            desc = QLabel(self.t(target.description_key), objectName="CardCopy")
            desc.setWordWrap(True)
            left.addWidget(checkbox)
            left.addWidget(desc)
            stats = QLabel(objectName="Muted")
            row.addLayout(left, 1)
            row.addWidget(stats, 0)
            self.cards_box.addWidget(card)
            self.row_widgets.append((checkbox, desc, stats))

        self._render_target_texts()
        self._sync_clean_btn()

    def _selected_targets(self) -> list[CacheTarget]:
        selected: list[CacheTarget] = []
        for idx, (checkbox, _desc, _stats) in enumerate(self.row_widgets):
            if checkbox.isChecked() and idx < len(self.targets):
                selected.append(self.targets[idx])
        return selected

    def _sync_clean_btn(self) -> None:
        self.clean_btn.setEnabled(bool(self._selected_targets()))

    def _render_target_texts(self) -> None:
        total_files = sum(t.file_count for t in self.targets)
        total_mb = sum(t.size_bytes for t in self.targets) / (1024 * 1024)
        active_cats = sum(1 for t in self.targets if t.file_count > 0)
        self.summary_label.setText(
            self.t("clean.summary", files=total_files, mb=f"{total_mb:.1f}", targets=active_cats)
        )
        for idx, (checkbox, desc, stats) in enumerate(self.row_widgets):
            target = self.targets[idx]
            checkbox.setText(self.t(target.title_key))
            desc.setText(self.t(target.description_key))
            if target.file_count > 0:
                mb = target.size_bytes / (1024 * 1024)
                stats.setText(self.t("clean.item_stats", files=target.file_count, mb=f"{mb:.1f}"))
            else:
                stats.setText(self.t("clean.item_empty"))

    def _clean_checked(self) -> None:
        chosen = self._selected_targets()
        if not chosen:
            return
        mb = sum(t.size_bytes for t in chosen) / (1024 * 1024)
        dialog = QMessageBox(self)
        dialog.setIcon(QMessageBox.Icon.Warning)
        dialog.setWindowTitle(self.t("clean.confirm_title"))
        dialog.setText(self.t("clean.confirm_body", count=len(chosen), mb=f"{mb:.1f}"))
        dialog.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        dialog.setButtonText(QMessageBox.StandardButton.Yes, self.t("common.yes"))
        dialog.setButtonText(QMessageBox.StandardButton.No, self.t("common.no"))
        if dialog.exec() != QMessageBox.StandardButton.Yes:
            return
        report = clean_selected_targets(chosen)
        self.rescan()
        freed_mb = report.freed_bytes / (1024 * 1024)
        self.summary_label.setText(
            self.t(
                "clean.done",
                files=report.deleted_files,
                mb=f"{freed_mb:.1f}",
                skipped=report.skipped_locked,
            )
        )

    def set_language(self, language: str) -> None:
        self.language = language
        self.kicker.setText(self.t("clean.kicker"))
        self.title.setText(self.t("clean.title"))
        self.subtitle.setText(self.t("clean.subtitle"))
        self.scan_btn.setText(self.t("clean.scan_btn"))
        self.clean_btn.setText(self.t("clean.clean_btn"))
        self._render_target_texts()
