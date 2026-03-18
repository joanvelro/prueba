#!/bin/bash

# chmod +x scripts/setup_env_poetry.sh
set -e

PYTHON_PATH="/opt/homebrew/bin/python3.11"


echo "(1) Configuring Poetry to create .venv in project"
poetry config virtualenvs.in-project true --local

echo "(2) Removing previous Poetry env"
poetry env remove --all || true
#rm -rf $VENV_DIR

#echo "⚙️ Creando entorno virtual..."
#$PYTHON_PATH -m venv --without-pip $VENV_DIR
#source $VENV_DIR/bin/activate

#echo "⬆ Instalando pip/setuptools/wheel..."
#curl -sS https://bootstrap.pypa.io/get-pip.py | python
#pip install --upgrade setuptools wheel

#pyenv install 3.12.2
#pyenv local 3.12.2
#poetry env use 3.12
#poetry install

echo "(3) Creating env with Python"
poetry env use $PYTHON_PATH

echo "(4) Installing dependencies"
poetry install --no-interaction --no-root

echo "(5) Installing project"
poetry install

#echo "(5) Adding Jupyter + ipykernel"
#poetry add --group dev jupyter ipykernel

echo "(6) Registering Jupyter kernel"
poetry run python -m ipykernel install --user \
    --name airbus_env \
    --display-name "Python (cobas)"

echo "(7) Environment ready"
poetry run python --version
poetry env info

# poetry run pip install jupyter ipykernel
# poetry add --group dev jupyter ipykernel