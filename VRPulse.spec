# -*- mode: python ; coding: utf-8 -*-

from pathlib import PureWindowsPath


def _basename(destination):
    return PureWindowsPath(destination.replace("/", "\\")).name.lower()


qt_optional_binaries = {
    "opengl32sw.dll",
    "qt6opengl.dll",
    "qt6pdf.dll",
    "qt6qml.dll",
    "qt6qmlmeta.dll",
    "qt6qmlmodels.dll",
    "qt6qmlworkerscript.dll",
    "qt6quick.dll",
    "qt6svg.dll",
    "qt6virtualkeyboard.dll",
    "qdirect2d.dll",
    "qgif.dll",
    "qicns.dll",
    "qico.dll",
    "qjpeg.dll",
    "qoffscreen.dll",
    "qpdf.dll",
    "qsvg.dll",
    "qsvgicon.dll",
    "qtga.dll",
    "qtiff.dll",
    "qtvirtualkeyboardplugin.dll",
    "qwbmp.dll",
    "qwebp.dll",
}

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[
        ("vrpulse/localization/translations", "vrpulse/localization/translations"),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "PySide6.QtOpenGL",
        "PySide6.QtPdf",
        "PySide6.QtQml",
        "PySide6.QtQuick",
        "PySide6.QtSvg",
        "PySide6.QtVirtualKeyboard",
    ],
    noarchive=False,
    optimize=1,
)

a.binaries = [
    entry
    for entry in a.binaries
    if _basename(entry[0]) not in qt_optional_binaries
    and ("\\plugins\\" not in entry[0].lower() or _basename(entry[0]) in {"qwindows.dll"})
]
a.datas = [
    entry
    for entry in a.datas
    if "\\pyside6\\translations\\" not in entry[0].lower()
    and "/pyside6/translations/" not in entry[0].lower()
]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="VRPulse",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
)
