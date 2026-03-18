#!/bin/bash
set -e

echo "🔧 (1) Configurando Poetry para crear entorno .venv local"
poetry config virtualenvs.in-project true --local

echo "🧹 (2) Eliminando entornos Poetry anteriores"
poetry env remove --all || true

echo "🐍 (3) Seleccionando versión de Python detectada en el sistema"

# Busca python3.X disponible, priorizando el más reciente
PYTHON_BIN=$(command -v python3 || true)

if [ -z "$PYTHON_BIN" ]; then
    echo "❌ No se ha encontrado un binario 'python3' en el PATH."
    echo "Instala Python 3.x y vuelve a ejecutar el script."
    exit 1
fi

echo "   → Usando Python: $PYTHON_BIN"
poetry env use "$PYTHON_BIN"

echo "📦 (4) Instalando dependencias del proyecto"
poetry install --no-interaction --no-root

echo "🔧 (5) Instalando el proyecto en modo desarrollo (editable)"
poetry install --no-interaction

# Alternativa explícita:
# poetry run pip install -e .

echo "🧠 (6) Registrando kernel de Jupyter"
poetry run python -m ipykernel install --user \
    --name "$(basename "$(pwd)")_env" \
    --display-name "Python ($(basename "$(pwd)"))"

echo "✅ (7) Entorno listo"
poetry run python --version
poetry env info
