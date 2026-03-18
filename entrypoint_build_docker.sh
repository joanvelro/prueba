#!/usr/bin/env bash
set -euo pipefail

# Activar venv
source /app/.venv/bin/activate

echo "Using Python from: $(which python)"
python --version

echo "-------------------------------------------"
echo "🚀 Starting Cobas Routing Engine / Streamlit"
echo "-------------------------------------------"

export PYTHONIOENCODING=utf-8
export PYTHONUTF8=1
export PYTHONPATH=/app/src

# Obtener comando correctamente
COMMAND="${1:-both}"
shift || true

echo "➡️  Selected mode: $COMMAND"
echo "➡️  Passed args: $*"
echo ""

# -----------------------------------------
#  Funciones de ejecución
# -----------------------------------------
run_routing() {
    echo "🔧 Executing Routing Engine..."

    if [ $# -eq 0 ]; then
        set -- --input "input_data_3PX13_2SWA.xlsx"
    fi

    echo "📄 Using input file: $2"
    python -m cobas.routing.main_build "$@"
}

run_streamlit() {
    echo "🖥️ Launching Streamlit App..."
    streamlit run src/cobas/routing/frontend/app_solution.py \
        --server.address=0.0.0.0 \
        --server.port=8501
}

run_both() {
    run_routing "$@"
    run_streamlit



}

run_open_browser() {
    xdg-open http://localhost:8501 2>/dev/null || \
    open http://localhost:8501 2>/dev/null || \
    start http://localhost:8501

}

# -----------------------------------------
#  Casos
# -----------------------------------------
case "$COMMAND" in
    routing)
        run_routing "$@"
        ;;
    streamlit)
        run_streamlit "$@"
        ;;
    both)
        run_both "$@"
        run_open_browser
        ;;
    *)
        echo "❌ Unknown mode: $COMMAND"
        exit 1
        ;;
esac