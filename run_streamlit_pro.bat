@echo off
setlocal enabledelayedexpansion

REM ======================================================
REM   Cobas Routing - Streamlit Launcher PRO (Windows)
REM   Características:
REM     ✔ Busca automáticamente response_algorithm_*.xlsx en .\data
REM     ✔ Detecta puerto libre (8501 → 8502 → ...)
REM     ✔ Activa entorno uv/.venv
REM     ✔ Lanza Streamlit
REM     ✔ Abre navegador automáticamente
REM ======================================================

echo ===============================================
echo      🖥️ Cobas Routing - Interfaz Streamlit (PRO)
echo ===============================================

REM ------------------------------------------------------
REM 1. Verificar uv
REM ------------------------------------------------------
where uv >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️ uv no está instalado. Instalando con winget...
    winget install --id AstralSoftware.UV -e --source winget
)

REM ------------------------------------------------------
REM 2. Crear/actualizar entorno Python
REM ------------------------------------------------------
echo 📦 Preparando entorno virtual con uv sync...
uv sync
if %errorlevel% neq 0 (
    echo ❌ ERROR: uv sync ha fallado.
    pause
    exit /b 1
)

REM ------------------------------------------------------
REM 3. Activar entorno .venv
REM ------------------------------------------------------
echo 🔧 Activando entorno virtual .venv...
call .venv\Scripts\activate

REM ------------------------------------------------------
REM 4. Buscar automáticamente Excel de respuesta
REM ------------------------------------------------------
set "DATA_DIR=%cd%\data"
set "RESULT_FILE="

if not exist "%DATA_DIR%" (
    echo ❌ ERROR: No existe la carpeta data en %DATA_DIR%
    pause
    exit /b 1
)

for %%F in ("%DATA_DIR%\response_*.xlsx") do (
    set RESULT_FILE=%%F
    goto found_result
)

:found_result
if "%RESULT_FILE%"=="" (
    echo ❌ ERROR: No se encontró ningún response_algorithm_*.xlsx en %DATA_DIR%
    echo Debes ejecutar antes el motor de routing.
    pause
    exit /b 1
)

echo ✔ Encontrado fichero de resultado:
echo     %RESULT_FILE%
echo.

REM ------------------------------------------------------
REM 5. Buscar puerto libre (8501 → 8502 → ...)
REM ------------------------------------------------------
echo 🔍 Buscando puerto libre para Streamlit...

set PORT=8501

:check_port
powershell -Command "(New-Object Net.Sockets.TcpClient).Connect('localhost',%PORT%)" 2>$null
if %errorlevel%==0 (
    echo ⚠️ Puerto %PORT% está ocupado. Probando siguiente...
    set /a PORT=%PORT%+1
    goto check_port
)

echo ✔ Puerto libre detectado: %PORT%
echo.


REM ------------------------------------------------------
REM 6. Establecer variable COBAS_DATA_DIR para Streamlit
REM ------------------------------------------------------
set "COBAS_DATA_DIR=%DATA_DIR%"
echo 📂 Usando COBAS_DATA_DIR=%COBAS_DATA_DIR%
echo.


REM ------------------------------------------------------
REM 7. Ejecutar Streamlit
REM ------------------------------------------------------
set "APP=src\cobas\routing\frontend\app_solution_bat.py"

if not exist "%APP%" (
    echo ❌ ERROR: No se encontró la app de Streamlit en:
    echo     %APP%
    pause
    exit /b 1
)

echo ▶ Lanzando Streamlit en puerto %PORT% ...
start "" "http://localhost:%PORT%"

python -m streamlit run "%APP%" ^
    --server.address=0.0.0.0 ^
    --server.port=%PORT% ^
    --browser.gatherUsageStats=false ^
    --server.headless=false

echo.
echo 🟩 Streamlit finalizado.
echo.

pause
exit /b 0