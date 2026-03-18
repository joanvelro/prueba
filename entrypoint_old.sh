#!/usr/bin/env bash
set -euo pipefail

echo "-------------------------------------------"
echo "🚀 Starting Cobas Routing Algorithm"
echo "-------------------------------------------"
echo "📂 Excel data directory: /data/"
echo "➡️  Passed args: $*"
echo ""

# Verificar si el directorio montado existe
if [ ! -d "/app/data" ]; then
    echo "⚠️  Warning: /app/data/ does not exist or is not mounted."
    echo "   Make sure to mount the volume with:"
    echo "   docker run -v /ruta/local/excels:/app/data ..."
fi

# Si no se pasan argumentos, usar valor por defecto
if [ $# -eq 0 ]; then
    set -- --input "input_data_3PX13_2SWA.xlsx"
fi

echo "📄 Using input file: $2"

# Ejecutar el módulo principal pasando todos los argumentos recibidos
echo "🔧 Executing routing engine..."
PYTHONPATH=/app/src python -m cobas.routing.main "$@"

