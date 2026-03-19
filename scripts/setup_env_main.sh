#!/usr/bin/env bash
set -e

# chmod +x scripts/setup

OS="$(uname -s | tr '[:upper:]' '[:lower:]')"

case "$OS" in
  linux*|darwin*)
    echo "[INFO] Linux/macOS detected"
    exec bash setup_env_unix.sh
    ;;
  *)
    # Detectar PowerShell en Windows (Git Bash NO sirve para instalar uv)
    if command -v pwsh >/dev/null 2>&1; then
        echo "[INFO] Windows detected (PowerShell)"
        exec pwsh -File setup_env_windows.ps1
    else
        echo "[ERROR] No PowerShell detected. Install PowerShell 7+."
        exit 1
    fi
    ;;
esac