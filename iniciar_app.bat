@echo off
cd /d "%~dp0"
title SoulDJ
set "PY=python"
set "PYW=pythonw"
where py >nul 2>nul && (set "PY=py -3" & set "PYW=pyw -3")
%PY% -c "import mutagen, librosa" >nul 2>nul
if errorlevel 1 (
  echo Instalando el analisis de BPM y tono ^(solo la primera vez, puede tardar unos minutos^)...
  %PY% -m pip install --user --upgrade mutagen librosa soundfile
)
rem SoulDJ se ejecuta sin ventana negra; se cierra con el boton Salir o al cerrar su ventana.
start "" %PYW% app\app.py
exit /b
