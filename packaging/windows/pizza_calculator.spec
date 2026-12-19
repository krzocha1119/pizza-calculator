# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for the Windows build (onedir; wrapped by Inno Setup).
# Run from the repository root:  pyinstaller packaging/windows/pizza_calculator.spec
import os
import shutil

SPEC_DIR = os.path.abspath(SPECPATH)
REPO = os.path.abspath(os.path.join(SPEC_DIR, "..", ".."))

# The repo root *is* the `pizza_calculator` package, but the checkout folder may
# be named anything (e.g. in CI). Stage the package under its real name.
STAGE = os.path.join(os.path.abspath(workpath), "pkgsrc")
PKG = os.path.join(STAGE, "pizza_calculator")
shutil.rmtree(STAGE, ignore_errors=True)
os.makedirs(PKG)
for name in ("__init__.py", "__main__.py", "gui.py", "model.py", "pizza-icon.svg"):
    shutil.copy2(os.path.join(REPO, name), PKG)
shutil.copytree(os.path.join(REPO, "icons"), os.path.join(PKG, "icons"))

a = Analysis(
    [os.path.join(PKG, "__main__.py")],
    pathex=[STAGE],
    binaries=[],
    datas=[
        (os.path.join(PKG, "pizza-icon.svg"), "pizza_calculator"),
        (os.path.join(PKG, "icons"), os.path.join("pizza_calculator", "icons")),
    ],
    hiddenimports=["pizza_calculator.gui", "pizza_calculator.model", "PySide6.QtSvg"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # Trim Qt modules the app never touches to keep the installer small.
    excludes=[
        "tkinter",
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtQml",
        "PySide6.QtQuick",
        "PySide6.Qt3DCore",
        "PySide6.QtMultimedia",
        "PySide6.QtCharts",
        "PySide6.QtDataVisualization",
        "PySide6.QtPdf",
    ],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PizzaCalculator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=os.path.join(SPEC_DIR, "pizza.ico"),
    version=os.path.join(SPEC_DIR, "version_info.txt"),
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="PizzaCalculator",
)
