@echo off
setlocal enabledelayedexpansion

REM ======================================================
REM   Cobas Routing + Streamlit Launcher for Windows (.bat)
REM   Ejecuta main_bat.py desde src\cobas\routing
REM   main_bat.py buscará automáticamente Excel en .\data
REM ======================================================

echo ===============================================
echo             Cobas Routing Solver
echo ===============================================

REM -------- 1. Check uv --------
where uv >nul 2>&1
if %errorlevel% neq 0 (
    echo uv no está instalado. Instalando con winget...
    winget install --id AstralSoftware.UV -e --source winget
)

REM -------- 2. Preparar entorno (pyproject.toml) --------
echo.
echo Preparando entorno virtual segun pyproject.toml...
uv sync
if %errorlevel% neq 0 (
    echo ERROR: uv sync ha fallado.
    pause
    exit /b 1
)

REM -------- 3. Activar entorno Python --------
echo Activando entorno .venv...
call .venv\Scripts\activate

REM -------- 4. Ejecutar main_bat.py (SIN INPUT, busca automáticamente en .\data) --------
set "ENTRY=src\cobas\routing\main_bat.py"

echo.
echo Ejecutando algoritmo:
echo     python %ENTRY% --ui
echo.

python "%ENTRY%" --ui

if %errorlevel% neq 0 (
    echo ERROR ejecutando el script Python.
    pause
    exit /b 1
)

echo.
echo Todo ejecutado correctamente.
echo -----------------------------------------------
echo El archivo de salida se ha generado en .\data
echo La interfaz Streamlit debe estar abierta
echo -----------------------------------------------
echo.

pause
exit /b 0