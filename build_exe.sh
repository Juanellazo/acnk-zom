#!/usr/bin/env bash
# Compila ACNKZom (Linux/macOS) con PyInstaller — equivalente a build_exe.bat
set -euo pipefail
cd "$(dirname "$0")"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller ACNKZom.spec --noconfirm
echo "Listo: dist/ACNKZom"