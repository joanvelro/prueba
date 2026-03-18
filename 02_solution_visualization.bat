@echo off
setlocal enabledelayedexpansion

REM ======================================================
REM    Streamlit Launcher for Windows (.bat)
REM    Levanta solo la interfaz, usando ./data
REM ======================================================

echo ===============================================
echo      Cobas Routing - Interfaz Streamlit
echo ===============================================

REM --- 1. Check uv installation ---
where uv >nul 2>&1
if %errorlevel% neq 0 (
    echo uv no está instalado. Instalando...
    winget install --id AstralSoftware.UV -e --source winget
)

REM --- 2. Prepare Python environment ---
echo Preparando entorno con uv sync...
uv sync
if %errorlevel% neq 0 (
    echo ERROR ejecutando uv sync
    pause
    exit /b 1
)

REM --- 3. Activate virtual environment ---
echo Activando entorno .venv...
call .venv\Scripts\activate

REM --- 4. Set COBAS_DATA_DIR for Streamlit ---
set "COBAS_DATA_DIR=%cd%\data"

echo Usando carpeta de datos: %COBAS_DATA_DIR%
echo.

REM --- 5. Launch Streamlit ---
set "APP=src\cobas\routing\frontend\app_solution_bat.py"

if not exist "%APP%" (
    echo ERROR: No se encontró %APP%
    pause
    exit /b 1
)

echo Lanzando Streamlit...
python -m streamlit run "%APP%" --server.address=0.0.0.0 --server.port=8501

pause
exit /b 0