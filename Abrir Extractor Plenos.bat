@echo off
setlocal

cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (
  set "PYTHON_CMD=py -3"
) else (
  set "PYTHON_CMD=python"
)

if not exist ".venv\Scripts\extractor-plenos-web.exe" (
  echo Preparando el entorno local...
  %PYTHON_CMD% -m venv .venv
  if errorlevel 1 goto python_error
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
  if errorlevel 1 goto install_error
  ".venv\Scripts\python.exe" -m pip install .
  if errorlevel 1 goto install_error
)

start "" "http://127.0.0.1:5050"
".venv\Scripts\extractor-plenos-web.exe" --host 127.0.0.1 --port 5050
goto end

:python_error
echo.
echo No se pudo ejecutar Python. Instala Python 3.9 o superior desde https://www.python.org/downloads/
echo Recuerda marcar "Add python.exe to PATH" durante la instalacion.
pause
goto end

:install_error
echo.
echo No se pudieron instalar las dependencias. Revisa la conexion a internet y vuelve a intentarlo.
pause
goto end

:end
endlocal
