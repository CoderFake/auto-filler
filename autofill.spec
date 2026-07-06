# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build spec for the Auto-Filler app.

Cross-platform: produces AutoFiller.exe on Windows and AutoFiller.app on macOS.
Build with:  uv run pyinstaller autofill.spec

The critical part is bundling the QML sources and the Qt QML runtime — a
plain `pyinstaller src/autofill/main.py` will NOT include them and the app
will start to a blank/closed window.
"""

from PyInstaller.utils.hooks import collect_all

# Our own QML files + static assets (logo), shipped at the same relative
# layout main.py's _base_dir() expects when frozen.
datas = [
    ("src/autofill/views/qml", "autofill/views/qml"),
    ("src/static", "static"),
]
binaries = []
hiddenimports = []

# Pull in all of PyQt6, including the QtQuick / QtQml / Material style plugins
# that our QML depends on. This is the safe, explicit option; it makes the
# bundle larger but avoids "module QtQuick.Controls is not installed" at runtime.
for pkg in ("PyQt6",):
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden

a = Analysis(
    ["src/autofill/main.py"],
    pathex=["src"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AutoFiller",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # GUI app: no console window on Windows
    icon="src/static/img/app.ico",  # Windows exe icon
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="AutoFiller",
)

# macOS: wrap the COLLECT output into a proper .app bundle.
app = BUNDLE(
    coll,
    name="AutoFiller.app",
    icon="src/static/img/app.icns",  # macOS .app icon
    bundle_identifier="com.autofill.uppromote",
)
