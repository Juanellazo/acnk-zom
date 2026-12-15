# -*- mode: python ; coding: utf-8 -*-
"""Spec de PyInstaller para ACNK Zom (GUI del diagrama A/CNK vs A/NK).

Uso (desde la raíz del repo):
    pyinstaller ACNKZom.spec --noconfirm

Genera dist/ACNKZom.exe (Windows) o dist/ACNKZom (Linux/macOS).
Los hooks de PyInstaller resuelven PySide6, matplotlib, pandas y openpyxl;
los datos de ejemplo se embeben en data/ dentro del paquete.
"""

a = Analysis(
    ['acnk_gui.py'],
    pathex=[],
    binaries=[],
    datas=[('data/muestras_mayores.xlsx', 'data')],
    hiddenimports=[],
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
    a.binaries,
    a.datas,
    [],
    name='ACNKZom',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)