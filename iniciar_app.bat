@echo off
cd /d "%~dp0"
title SoulDJ
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% -c "import mutagen, librosa" >nul 2>nul
if errorlevel 1 (
  echo Instalando el analisis de BPM y tono ^(solo la primera vez, puede tardar unos minutos^)...
  %PY% -m pip install --user --upgrade mutagen librosa soundfile
)
echo Iniciando SoulDJ... ^(deja esta ventana abierta mientras uses la app^)
%PY% app\app.py
pause
