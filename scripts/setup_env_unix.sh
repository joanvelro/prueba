#!/usr/bin/env bash
set -e

VENV_DIR=".venv"
ENV_FILE=".env"




echo " - Checking if Python is installed..."

if command -v python >/dev/null 2>&1; then
    echo "Python found → $(python --version)"
else
    echo "❌ Python not found. Please install Python 3 before continuing."
    exit 1
fi


echo " - Checking if pip is installed..."

if command -v pip >/dev/null 2>&1; then
    echo "pip already installed → $(pip --version)"
else
    echo "pip not found → installing pip"
    curl -sS https://bootstrap.pypa.io/get-pip.py -o get-pip.py
    python3 get-pip.py
    echo "pip installed → $(pip --version)"
fi



echo " - Checking uv..."

if command -v uv >/dev/null 2>&1; then
    echo "uv already installed → $(uv --version)"
else
    echo "uv not found → installing uv"
    curl -LsSf https://astral.sh/uv/install.sh | sh
fi

export PATH="$HOME/.local/bin:$PATH"


echo " - Removing previous venv"
rm -rf "$VENV_DIR"

echo " - Ensuring pip installed"
curl -sS https://bootstrap.pypa.io/get-pip.py -o get-pip.py
python3 get-pip.py

echo " - Installing uv"
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

echo " - Creating uv environment"
uv venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

echo " - Loading .env variables"
if [ -f "$ENV_FILE" ]; then
    set -a
    source "$ENV_FILE"
    set +a
fi

echo " - Installing dependencies"
uv sync
uv pip install -e .

echo " - Registering Jupyter kernel"
uv pip install jupyter ipykernel
python -m ipykernel install --user \
  --name horse-datacentric-agvs \
  --display-name "Python (horse-datacentric-agvs)"

echo "Environment ready."
uv --version
python --version
``