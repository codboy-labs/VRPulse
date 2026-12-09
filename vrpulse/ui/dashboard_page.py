"""Live Telemetry Dashboard page."""

from __future__ import annotations

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from vrpulse.core.telemetry import GIB, SystemSnapshot, collect_snapshot
from vrpulse.localization.catalog import TranslationCatalog


class DashboardPage(QWidget):
    navigate = Signal(str)

    def __init__(self, catalog: TranslationCatalog, language: str) -> None:
        super().__init__()
        self.catalog = catalog
        self.language = language
        self.snapshot: SystemSnapshot | None = None
        self._tick_count = 0
        self._build()
        self.timer = QTimer(self)
        self.timer.setInterval(1500)
        self.timer.timeout.connect(self.refresh_metrics)
        self.refresh_metrics(force_gpu=True)
        self.timer.start()

    def t(self, key: str, **kwargs: object) -> str:
        return self.catalog.text(self.language, key, **kwargs)

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 8, 20)
        layout.setSpacing(18)

        hero = QFrame(objectName="HeroCard")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(24, 22, 24, 22)
        hero_layout.setSpacing(10)
        self.kicker = QLabel(objectName="Eyebrow")
        self.title = QLabel(objectName="HeroTitle")
        self.subtitle = QLabel(objectName="HeroCopy")
        self.subtitle.setWordWrap(True)
        hero_layout.addWidget(self.kicker)
        hero_layout.addWidget(self.title)
        hero_layout.addWidget(self.subtitle)

        quick_row = QHBoxLayout()
        quick_row.setSpacing(10)
        self.quick_boost = QPushButton(objectName="PrimaryButton")
        self.quick_boost.clicked.connect(lambda: self.navigate.emit("booster"))
        self.quick_clean = QPushButton()
        self.quick_clean.clicked.connect(lambda: self.navigate.emit("cleaner"))
        self.quick_check = QPushButton()
        self.quick_check.clicked.connect(lambda: self.navigate.emit("readiness"))
        quick_row.addWidget(self.quick_boost)
        quick_row.addWidget(self.quick_clean)
        quick_row.addWidget(self.quick_check)
        quick_row.addStretch(1)
        hero_layout.addSpacing(4)
        hero_layout.addLayout(quick_row)
        layout.addWidget(hero)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        self.cpu_card, self.cpu_title, self.cpu_value, self.cpu_bar, self.cpu_detail = self._metric_card()
        self.ram_card, self.ram_title, self.ram_value, self.ram_bar, self.ram_detail = self._metric_card()
        self.gpu_card, self.gpu_title, self.gpu_value, self.gpu_bar, self.gpu_detail = self._metric_card()
        self.disk_card, self.disk_title, self.disk_value, self.disk_bar, self.disk_detail = self._metric_card()

        grid.addWidget(self.cpu_card, 0, 0)
        grid.addWidget(self.ram_card, 0, 1)
        grid.addWidget(self.gpu_card, 1, 0)
        grid.addWidget(self.disk_card, 1, 1)
        layout.addLayout(grid)
        layout.addStretch(1)
        self.set_language(self.language)

    def _metric_card(self):
        card = QFrame(objectName="Card")
        box = QVBoxLayout(card)
        box.setContentsMargins(20, 18, 20, 18)
        box.setSpacing(9)
        title = QLabel(objectName="CardTitle")
        value = QLabel("0%", objectName="MetricValue")
        bar = QProgressBar()
        bar.setRange(0, 100)
        detail = QLabel(objectName="CardCopy")
        detail.setWordWrap(True)
        box.addWidget(title)
        box.addWidget(value)
        box.addWidget(bar)
        box.addWidget(detail)
        return card, title, value, bar, detail

    def refresh_metrics(self, force_gpu: bool = False) -> None:
        self._tick_count += 1
        # Poll GPU every 2nd tick (~3s) to keep subprocess overhead negligible
        include_gpu = force_gpu or (self._tick_count % 2 == 0) or self.snapshot is None
        prev_gpu = self.snapshot.gpu if self.snapshot else None
        snap = collect_snapshot(include_gpu=include_gpu)
        if not include_gpu and prev_gpu is not None:
            snap = SystemSnapshot(
                cpu_percent=snap.cpu_percent,
                cpu_cores_logical=snap.cpu_cores_logical,
                cpu_cores_physical=snap.cpu_cores_physical,
                cpu_freq_mhz=snap.cpu_freq_mhz,
                ram_used_bytes=snap.ram_used_bytes,
                ram_total_bytes=snap.ram_total_bytes,
                ram_available_bytes=snap.ram_available_bytes,
                ram_percent=snap.ram_percent,
                disk_free_bytes=snap.disk_free_bytes,
                disk_total_bytes=snap.disk_total_bytes,
                disk_percent=snap.disk_percent,
                gpu=prev_gpu,
            )
        self.snapshot = snap
        self._render_snapshot()

    def _render_snapshot(self) -> None:
        if self.snapshot is None:
            return
        s = self.snapshot
        self.cpu_value.setText(f"{s.cpu_percent:.0f}%")
        self.cpu_bar.setValue(int(round(s.cpu_percent)))
        freq = f" • {s.cpu_freq_mhz} MHz" if s.cpu_freq_mhz else ""
        self.cpu_detail.setText(
            self.t("dash.cpu_detail", physical=s.cpu_cores_physical, logical=s.cpu_cores_logical, freq=freq)
        )

        self.ram_value.setText(f"{s.ram_percent:.0f}%")
        self.ram_bar.setValue(int(round(s.ram_percent)))
        self.ram_detail.setText(
            self.t(
                "dash.ram_detail",
                used=f"{s.ram_used_bytes / GIB:.1f}",
                total=f"{s.ram_total_bytes / GIB:.1f}",
                free=f"{s.ram_available_bytes / GIB:.1f}",
            )
        )

        if s.gpu.available:
            load = s.gpu.load_percent or 0
            self.gpu_value.setText(f"{load}%")
            self.gpu_bar.setValue(load)
            self.gpu_detail.setText(
                self.t(
                    "dash.gpu_detail",
                    name=s.gpu.name,
                    used=s.gpu.vram_used_mib or 0,
                    total=s.gpu.vram_total_mib or 0,
                    temp=s.gpu.temperature_c if s.gpu.temperature_c is not None else "—",
                )
            )
        else:
            self.gpu_value.setText("—")
            self.gpu_bar.setValue(0)
            self.gpu_detail.setText(self.t("dash.gpu_unavailable"))

        self.disk_value.setText(f"{s.disk_percent:.0f}%")
        self.disk_bar.setValue(int(round(s.disk_percent)))
        self.disk_detail.setText(
            self.t(
                "dash.disk_detail",
                free=f"{s.disk_free_bytes / GIB:.1f}",
                total=f"{s.disk_total_bytes / GIB:.1f}",
            )
        )

    def set_language(self, language: str) -> None:
        self.language = language
        self.kicker.setText(self.t("dash.kicker"))
        self.title.setText(self.t("dash.title"))
        self.subtitle.setText(self.t("dash.subtitle"))
        self.quick_boost.setText(self.t("dash.quick_boost"))
        self.quick_clean.setText(self.t("dash.quick_clean"))
        self.quick_check.setText(self.t("dash.quick_check"))
        self.cpu_title.setText(self.t("dash.cpu_card"))
        self.ram_title.setText(self.t("dash.ram_card"))
        self.gpu_title.setText(self.t("dash.gpu_card"))
        self.disk_title.setText(self.t("dash.disk_card"))
        self._render_snapshot()
