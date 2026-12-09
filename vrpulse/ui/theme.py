"""Cyberpunk neon stylesheet for VRPulse."""

APP_STYLESHEET = """
QWidget {
    color: #E8ECF8;
    font-family: "Segoe UI", "Inter", "DejaVu Sans", sans-serif;
    font-size: 10pt;
}
QMainWindow, QWidget#Root { background: #060912; }
QWidget#Sidebar { background: #0A0F1D; border-right: 1px solid #1C253B; }
QWidget#Content { background: #060912; }
QLabel { background: transparent; }
QLabel#BrandMark {
    color: #FFFFFF; font-size: 22pt; font-weight: 850; letter-spacing: 2px;
}
QLabel#Tagline { color: #67E8F9; font-size: 8.5pt; font-weight: 650; }
QLabel#SectionLabel { color: #64748B; font-size: 8pt; font-weight: 750; letter-spacing: 1.5px; }
QLabel#PageTitle { color: #F8FAFC; font-size: 13pt; font-weight: 700; }
QLabel#Eyebrow { color: #38BDF8; font-size: 8.5pt; font-weight: 750; letter-spacing: 1.3px; }
QLabel#HeroTitle { color: #FFFFFF; font-size: 23pt; font-weight: 800; }
QLabel#HeroCopy { color: #94A3B8; font-size: 10.5pt; }
QLabel#CardTitle { color: #F1F5F9; font-size: 11.5pt; font-weight: 700; }
QLabel#MetricValue { color: #FFFFFF; font-size: 22pt; font-weight: 800; }
QLabel#CardCopy { color: #94A3B8; font-size: 9.5pt; }
QLabel#Muted { color: #64748B; font-size: 9pt; }
QLabel#BadgePass {
    color: #34D399; background: #06281E; border: 1px solid #10B981;
    border-radius: 9px; padding: 4px 10px; font-size: 8.5pt; font-weight: 750;
}
QLabel#BadgeWarn {
    color: #FBBF24; background: #291D05; border: 1px solid #F59E0B;
    border-radius: 9px; padding: 4px 10px; font-size: 8.5pt; font-weight: 750;
}
QLabel#BadgeFail {
    color: #F87171; background: #2A0A0E; border: 1px solid #EF4444;
    border-radius: 9px; padding: 4px 10px; font-size: 8.5pt; font-weight: 750;
}
QFrame#Card {
    background: #0D1425; border: 1px solid #1E293B; border-radius: 14px;
}
QFrame#HeroCard {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #161436, stop:0.55 #0F1A2E, stop:1 #09242E);
    border: 1px solid #334155; border-radius: 16px;
}
QFrame#AccentLine { background: #8B5CF6; border: none; border-radius: 2px; }
QPushButton {
    background: #131C31; color: #E2E8F0; border: 1px solid #28354E;
    border-radius: 9px; padding: 10px 15px; font-weight: 650;
}
QPushButton:hover { background: #1B2845; border-color: #38BDF8; }
QPushButton:pressed { background: #0F172A; }
QPushButton:disabled { color: #475569; background: #0B101D; border-color: #182235; }
QPushButton#PrimaryButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7C3AED, stop:1 #06B6D4);
    color: #FFFFFF; border: 1px solid #A78BFA;
    padding: 11px 18px; font-weight: 750;
}
QPushButton#PrimaryButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8B5CF6, stop:1 #22D3EE);
    border-color: #E0E7FF;
}
QPushButton#NavButton {
    background: transparent; color: #94A3B8; border: 1px solid transparent;
    text-align: left; padding: 11px 13px; font-weight: 600; border-radius: 10px;
}
QPushButton#NavButton:hover { color: #F8FAFC; background: #111A2E; }
QPushButton#NavButton:checked {
    color: #FFFFFF; background: #1A1836; border: 1px solid #4C3B82;
}
QPushButton#LanguageButton {
    min-width: 40px; padding: 6px 10px; color: #94A3B8;
    background: #0D1425; border: 1px solid #1E293B; border-radius: 8px;
}
QPushButton#LanguageButton:checked {
    color: #67E8F9; background: #0C2534; border-color: #0891B2;
}
QProgressBar {
    background: #090E1A; border: 1px solid #1E293B; border-radius: 6px;
    min-height: 12px; max-height: 12px; text-align: center; color: transparent;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8B5CF6, stop:1 #22D3EE);
    border-radius: 5px;
}
QListWidget {
    background: #090E1A; color: #E8ECF8; border: 1px solid #1E293B;
    border-radius: 10px; padding: 6px; outline: none;
}
QListWidget::item { padding: 8px 10px; border-radius: 7px; }
QListWidget::item:hover { background: #131E36; }
QListWidget::item:selected { color: #FFFFFF; background: #261B4D; border: 1px solid #7C3AED; }
QCheckBox { spacing: 9px; color: #E2E8F0; font-weight: 600; }
QScrollArea { border: none; background: transparent; }
QScrollArea > QWidget > QWidget { background: transparent; }
"""
