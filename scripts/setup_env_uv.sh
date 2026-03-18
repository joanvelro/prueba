#!/bin/bash

# chmod +x scripts/setup_env_uv.sh
set -e
echo "(1) Deleting previous env"
rm -rf .venv
echo "(2) Building new env"

echo "Descargando get-pip.py..."
curl -sS https://bootstrap.pypa.io/get-pip.py -o get-pip.py

echo "Instalando pip..."
python3 get-pip.py

echo "pip instalado:"
pip --version

echo "Instalando pip/setuptools/wheel..."
curl -sS https://bootstrap.pypa.io/get-pip.py | python
pip install --upgrade setuptools wheel
pip install uv
uv venv .venv



S_TYPE="$(uname -s)"

#if echo "$OS_TYPE" | grep -qi "mingw\|msys\|cygwin"; then
echo "Running on Windows"
.venv/Scripts/Activate.bat
#else
#    echo "Running on Linux"
#    source .venv/bin/activate
#fi


#if uname -s | grep -qi "mingw\|msys\|cygwin"; then
#    echo "Windows"
##    .venv/Scripts/Activte.bat
#else
#    echo "Linux/Unix"
#    source .venv/bin/activate
#fi



echo "(3) Installing dependencies (uv)"
uv sync
#uv pip install -e .
echo "- (4) Registering Jupyter kernel"
uv pip install jupyter ipykernel
python -m ipykernel install --user --name airbus_env --display-name "Python (cobas)"