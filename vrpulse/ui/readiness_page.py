"""PCVR Readiness & Quest Streaming Preset Advisor page."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from vrpulse.core.readiness import ReadinessReport, evaluate_pcvr_readiness
from vrpulse.core.telemetry import collect_snapshot
from vrpulse.localization.catalog import TranslationCatalog


class ReadinessPage(QWidget):
    def __init__(self, catalog: TranslationCatalog, language: str) -> None:
        super().__init__()
        self.catalog = catalog
        self.language = language
        self.report: ReadinessReport | None = None
        self._build()
        self.run_evaluation()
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

        score_card = QFrame(objectName="HeroCard")
        score_layout = QVBoxLayout(score_card)
        score_layout.setContentsMargins(24, 20, 24, 20)
        score_layout.setSpacing(8)
        self.score_label = QLabel(objectName="MetricValue")
        self.tier_label = QLabel(objectName="CardTitle")
        self.preset_title = QLabel(objectName="Eyebrow")
        self.preset_body = QLabel(objectName="CardCopy")
        self.preset_body.setWordWrap(True)
        self.runtimes_label = QLabel(objectName="Muted")
        self.runtimes_label.setWordWrap(True)
        score_layout.addWidget(self.score_label)
        score_layout.addWidget(self.tier_label)
        score_layout.addSpacing(4)
        score_layout.addWidget(self.preset_title)
        score_layout.addWidget(self.preset_body)
        score_layout.addWidget(self.runtimes_label)
        layout.addWidget(score_card)

        self.checks_box = QVBoxLayout()
        self.checks_box.setSpacing(9)
        layout.addLayout(self.checks_box)

        btns = QHBoxLayout()
        self.run_btn = QPushButton(objectName="PrimaryButton")
        self.run_btn.clicked.connect(self.run_evaluation)
        self.copy_btn = QPushButton()
        self.copy_btn.clicked.connect(self._copy_report)
        self.feedback_label = QLabel(objectName="Muted")
        btns.addWidget(self.run_btn)
        btns.addWidget(self.copy_btn)
        btns.addWidget(self.feedback_label)
        btns.addStretch(1)
        layout.addLayout(btns)
        layout.addStretch(1)

    def run_evaluation(self) -> None:
        snap = collect_snapshot(include_gpu=True)
        self.report = evaluate_pcvr_readiness(snap)
        self.feedback_label.clear()
        self._render_report()

    def _render_report(self) -> None:
        if self.report is None:
            return
        r = self.report
        self.score_label.setText(self.t("ready.score_label", score=r.score))
        self.tier_label.setText(self.t(r.tier_key))
        self.preset_title.setText(self.t("ready.preset_title"))
        self.preset_body.setText(
            self.t(
                "ready.preset_body",
                res=r.preset_resolution_pct,
                hz=r.preset_hz,
                bitrate=r.preset_bitrate_mbps,
            )
        )
        if r.installed_runtimes:
            self.runtimes_label.setText(
                self.t("ready.runtimes_found", list=", ".join(r.installed_runtimes))
            )
        else:
            self.runtimes_label.setText(self.t("ready.runtimes_none"))

        while self.checks_box.count():
            item = self.checks_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for check in r.checks:
            card = QFrame(objectName="Card")
            row = QHBoxLayout(card)
            row.setContentsMargins(18, 12, 18, 12)
            name = QLabel(self.t(check.title_key), objectName="CardTitle")
            detail = QLabel(check.detail_text, objectName="CardCopy")
            badge_name = "BadgePass" if check.passed else ("BadgeWarn" if check.warning else "BadgeFail")
            badge_text = "OK" if check.passed else ("WARN" if check.warning else "LOW")
            badge = QLabel(badge_text, objectName=badge_name)
            row.addWidget(name, 1)
            row.addWidget(detail, 1)
            row.addWidget(badge, 0)
            self.checks_box.addWidget(card)

    def _copy_report(self) -> None:
        if self.report is None:
            return
        r = self.report
        lines = [
            f"VRPulse — {self.t('ready.score_label', score=r.score)}",
            self.t(r.tier_key),
            self.t(
                "ready.preset_body",
                res=r.preset_resolution_pct,
                hz=r.preset_hz,
                bitrate=r.preset_bitrate_mbps,
            ),
        ]
        for check in r.checks:
            lines.append(f"- {self.t(check.title_key)}: {check.detail_text}")
        QApplication.clipboard().setText("\n".join(lines))
        self.feedback_label.setText(self.t("ready.copied"))

    def set_language(self, language: str) -> None:
        self.language = language
        self.kicker.setText(self.t("ready.kicker"))
        self.title.setText(self.t("ready.title"))
        self.subtitle.setText(self.t("ready.subtitle"))
        self.run_btn.setText(self.t("ready.run_btn"))
        self.copy_btn.setText(self.t("ready.copy_btn"))
        self._render_report()
