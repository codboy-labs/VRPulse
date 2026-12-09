"""Main application shell and sidebar navigation for VRPulse."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from vrpulse import __version__
from vrpulse.core.settings import SettingsStore
from vrpulse.localization.catalog import TranslationCatalog
from vrpulse.ui.booster_page import BoosterPage
from vrpulse.ui.cleaner_page import CleanerPage
from vrpulse.ui.dashboard_page import DashboardPage
from vrpulse.ui.readiness_page import ReadinessPage


NAV_ROUTES = (
    ("dashboard", "nav.dashboard"),
    ("booster", "nav.booster"),
    ("cleaner", "nav.cleaner"),
    ("readiness", "nav.readiness"),
)


class MainWindow(QMainWindow):
    def __init__(self, catalog: TranslationCatalog, settings: SettingsStore) -> None:
        super().__init__()
        self.catalog = catalog
        self.settings = settings
        self.language = settings.load().get("language", "ru")
        self.current_route = "dashboard"
        self.nav_buttons: dict[str, QPushButton] = {}
        self.lang_buttons: dict[str, QPushButton] = {}
        self.setMinimumSize(940, 660)
        self.resize(1160, 780)
        self._build_ui()
        self._render_chrome()
        self.navigate("dashboard")

    def t(self, key: str, **kwargs: object) -> str:
        return self.catalog.text(self.language, key, **kwargs)

    def _build_ui(self) -> None:
        root = QWidget(objectName="Root")
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        self.setCentralWidget(root)

        sidebar = QWidget(objectName="Sidebar")
        sidebar.setFixedWidth(238)
        sb = QVBoxLayout(sidebar)
        sb.setContentsMargins(20, 24, 16, 20)
        sb.setSpacing(8)

        self.brand_label = QLabel("VRPULSE", objectName="BrandMark")
        self.tagline_label = QLabel(objectName="Tagline")
        self.tagline_label.setWordWrap(True)
        sb.addWidget(self.brand_label)
        sb.addWidget(self.tagline_label)
        sb.addSpacing(24)

        self.section_label = QLabel(objectName="SectionLabel")
        sb.addWidget(self.section_label)
        sb.addSpacing(4)

        for route, _key in NAV_ROUTES:
            btn = QPushButton(objectName="NavButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _checked=False, r=route: self.navigate(r))
            self.nav_buttons[route] = btn
            sb.addWidget(btn)

        sb.addStretch(1)
        accent = QFrame(objectName="AccentLine")
        accent.setFixedSize(40, 3)
        sb.addWidget(accent)
        self.version_label = QLabel(objectName="Muted")
        sb.addWidget(self.version_label)
        root_layout.addWidget(sidebar)

        content = QWidget(objectName="Content")
        cl = QVBoxLayout(content)
        cl.setContentsMargins(28, 18, 28, 0)
        cl.setSpacing(14)

        top = QHBoxLayout()
        header_col = QVBoxLayout()
        header_col.setSpacing(2)
        self.header_subtitle = QLabel(objectName="SectionLabel")
        self.page_title = QLabel(objectName="PageTitle")
        header_col.addWidget(self.header_subtitle)
        header_col.addWidget(self.page_title)
        top.addLayout(header_col)
        top.addStretch(1)

        self.lang_label = QLabel(objectName="Muted")
        top.addWidget(self.lang_label)
        for code, caption in (("ru", "RU"), ("en", "EN")):
            lbtn = QPushButton(caption, objectName="LanguageButton")
            lbtn.setCheckable(True)
            lbtn.clicked.connect(lambda _c=False, lang=code: self.set_language(lang))
            self.lang_buttons[code] = lbtn
            top.addWidget(lbtn)
        cl.addLayout(top)

        self.stack = QStackedWidget()
        self.pages: dict[str, QWidget] = {
            "dashboard": DashboardPage(self.catalog, self.language),
            "booster": BoosterPage(self.catalog, self.language, self.settings),
            "cleaner": CleanerPage(self.catalog, self.language),
            "readiness": ReadinessPage(self.catalog, self.language),
        }
        self.pages["dashboard"].navigate.connect(self.navigate)  # type: ignore[attr-defined]
        for page in self.pages.values():
            self.stack.addWidget(page)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(self.stack)
        cl.addWidget(scroll, 1)
        root_layout.addWidget(content, 1)

    def navigate(self, route: str) -> None:
        if route not in self.pages:
            return
        self.current_route = route
        self.stack.setCurrentWidget(self.pages[route])
        for key, btn in self.nav_buttons.items():
            btn.setChecked(key == route)
        nav_map = dict(NAV_ROUTES)
        self.page_title.setText(self.t(nav_map[route]))

    def set_language(self, language: str) -> None:
        if language == self.language:
            self.lang_buttons[language].setChecked(True)
            return
        self.language = language
        try:
            self.settings.save_language(language)
        except OSError:
            pass
        self._render_chrome()
        for page in self.pages.values():
            setter = getattr(page, "set_language", None)
            if callable(setter):
                setter(language)

    def _render_chrome(self) -> None:
        self.setWindowTitle(f"VRPulse {__version__} — {self.t('app.tagline')}")
        self.tagline_label.setText(self.t("app.tagline"))
        self.section_label.setText(self.t("nav.section"))
        self.header_subtitle.setText(self.t("header.subtitle"))
        self.lang_label.setText(self.t("lang.label"))
        self.version_label.setText(self.t("app.version", version=__version__))
        for route, key in NAV_ROUTES:
            self.nav_buttons[route].setText(self.t(key))
        for code, btn in self.lang_buttons.items():
            btn.setChecked(code == self.language)
        nav_map = dict(NAV_ROUTES)
        self.page_title.setText(self.t(nav_map[self.current_route]))
