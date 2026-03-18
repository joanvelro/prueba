#!/usr/bin/env bash

set -e

# chmod +x scripts/build_executable2.sh
# ./scripts/build_executable2.sh (linux)
# wsl ./scripts/build_executable.sh (windows WSL)
# bash ./scripts/build_executable.sh (windows bash)

SRC_DIR="src/cobas/routing"
ENTRY_POINT="$SRC_DIR/main_exec2.py"

if [ ! -d "$SRC_DIR" ]; then
    echo "❌ Error: No existe la carpeta '$SRC_DIR'."
    exit 1
fi

if [ ! -f "$ENTRY_POINT" ]; then
    ENTRY_POINT=$(find "$SRC_DIR" -maxdepth 1 -name "*.py" | head -n 1)

    if [ -z "$ENTRY_POINT" ]; then
        echo "❌ No se encontró ningún archivo .py en '$SRC_DIR'."
        exit 1
    fi

    echo "⚠️ No existe main.py, usando entry point: $ENTRY_POINT"
else
    echo "➡️ Usando entry point: $ENTRY_POINT"
fi

if ! command -v pyinstaller >/dev/null 2>&1; then
    echo "⚠️ PyInstaller no está instalado. Instalando..."
    pip install pyinstaller
fi

echo "🚀 Generando ejecutable..."

#pyinstaller
#   --onefile \
#     --name cobas-routing \
#       --add-data "data:data" \
#         src/cobas/routing/main.py

pyinstaller \
  --onefile \
  --name cobas-routing \
  --collect-all pydantic \
  "$ENTRY_POINT"

echo "✅ Ejecutable generado en: dist/cobas-routing"