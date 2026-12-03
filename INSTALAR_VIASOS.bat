@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo ==========================================
echo          INSTALACION LOCAL VIASOS
echo ==========================================

set "PY_LAUNCHER="
where py >nul 2>nul
if not errorlevel 1 (
    set "PY_LAUNCHER=py -3"
) else (
    where python >nul 2>nul
    if not errorlevel 1 set "PY_LAUNCHER=python"
)

if not defined PY_LAUNCHER (
    echo ERROR: No se encontro Python.
    echo Instala Python desde https://www.python.org/downloads/windows/
    echo y marca Add python.exe to PATH, o instala el launcher py.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    %PY_LAUNCHER% -m venv .venv
    if errorlevel 1 (
        echo ERROR: No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
)

set "PYTHON=%~dp0.venv\Scripts\python.exe"
echo Actualizando pip...
"%PYTHON%" -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: No se pudo actualizar pip.
    pause
    exit /b 1
)

echo Instalando dependencias...
"%PYTHON%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias.
    pause
    exit /b 1
)

if not exist ".env" copy ".env.example" ".env" >nul
if not exist "static\IMG" mkdir "static\IMG"

echo.
echo Instalacion terminada correctamente.
echo Comprueba que MongoDB Community Server este ejecutandose.
pause
endlocal
