@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "PYTHON=%~dp0.venv\Scripts\python.exe"

echo ==========================================
echo              INICIANDO VIASOS
echo ==========================================

if not exist "%PYTHON%" (
    echo ERROR: No existe el entorno virtual.
    echo Ejecuta primero INSTALAR_VIASOS.bat.
    pause
    exit /b 1
)

echo.
echo [1/6] Comprobando MongoDB...
"%PYTHON%" "%~dp0scripts\check_mongodb.py"
if errorlevel 1 goto error

echo.
echo [2/6] Migrando nombres antiguos de colecciones...
"%PYTHON%" "%~dp0scripts\migrar_colecciones_espanol.py"
if errorlevel 1 goto error

echo.
echo [3/6] Preparando datos de demostracion...
"%PYTHON%" "%~dp0scripts\seed_demo.py"
if errorlevel 1 goto error

echo.
echo [4/6] Verificando indices y restricciones de MongoDB...
"%PYTHON%" "%~dp0scripts\crear_indices.py"
if errorlevel 1 goto error

echo.
echo [5/6] Preparando almacenamiento seguro de sesiones...
"%PYTHON%" "%~dp0manage.py" migrate --noinput
if errorlevel 1 goto error
"%PYTHON%" "%~dp0manage.py" clearsessions
if errorlevel 1 goto error

echo.
echo [6/6] Comprobando configuracion Django...
"%PYTHON%" "%~dp0manage.py" check
if errorlevel 1 goto error

echo.
echo ==========================================
echo ViaSOS disponible en:
echo http://127.0.0.1:8000
echo.
echo Para un telefono en la misma Wi-Fi usa:
echo http://IP-DEL-PC:8000
echo.
echo Deja esta ventana abierta.
echo CTRL+C detiene el servidor.
echo ==========================================
echo.
"%PYTHON%" "%~dp0manage.py" runserver 0.0.0.0:8000
echo.
echo Servidor ViaSOS detenido.
pause
endlocal
exit /b 0

:error
echo.
echo ERROR: Un paso de comprobacion fallo.
echo Lee el mensaje anterior, corrige el problema y vuelve a iniciar.
pause
endlocal
exit /b 1
