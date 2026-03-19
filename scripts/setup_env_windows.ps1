Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$VENV_DIR = ".venv"
$ENV_FILE = ".env"

Write-Host " - Removing previous virtual environment"
Remove-Item -Recurse -Force $VENV_DIR -ErrorAction SilentlyContinue

Write-Host " - Installing pip"
Invoke-WebRequest -Uri "https://bootstrap.pypa.io/get-pip.py" -OutFile "get-pip.py"
python get-pip.py

Write-Host " - Installing uv"
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

Write-Host " - Creating uv environment"
uv venv $VENV_DIR
& "$VENV_DIR\Scripts\Activate.ps1"

Write-Host " - Loading .env variables"
if (Test-Path $ENV_FILE) {
    Get-Content $ENV_FILE | ForEach-Object {
        if ($_ -match "^\s*#") { return }
        $parts = $_.Split("=", 2)
        if ($parts.Length -eq 2) {
            Set-Item -Path "env:$($parts[0])" -Value $parts[1]
        }
    }
}



Write-Host " - Checking Python..."

$pythonExists = (Get-Command python -ErrorAction SilentlyContinue)

if ($pythonExists) {
    Write-Host "Python found →" (python --version)
} else {
    Write-Host "❌ Python not found. Install Python 3 before continuing."
    exit 1
}


Write-Host " - Checking if pip is installed..."

$pipExists = (Get-Command pip -ErrorAction SilentlyContinue)

if ($pipExists) {
    Write-Host "pip already installed →" (pip --version)
} else {
    Write-Host "pip not found → installing pip"
    Invoke-WebRequest -Uri "https://bootstrap.pypa.io/get-pip.py" -OutFile "get-pip.py"
    python get-pip.py
    Write-Host "pip installed →" (pip --version)
}


Write-Host " - Checking uv..."

$uvExists = (Get-Command uv -ErrorAction SilentlyContinue)

if ($uvExists) {
    Write-Host "uv found →" (uv --version)
} else {
    Write-Host "uv not found → installing uv"
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
}


Write-Host " - Installing dependencies"
uv sync
uv pip install -e .

Write-Host " - Installing Jupyter"
uv pip install jupyter ipykernel
python -m ipykernel install --user `
    --name horse-datacentric-agvs `
    --display-name "Python (horse-datacentric-agvs)"

Write-Host "Environment ready"
uv --version
python --version