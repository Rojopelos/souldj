@echo off
title Instalar SoulDJ
rem Si este .bat esta junto a instalar.ps1 usa la copia local; si no, descarga la ultima version de GitHub.
if exist "%~dp0instalar.ps1" (
  powershell -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0instalar.ps1"
) else (
  powershell -NoProfile -STA -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/Rojopelos/souldj/main/installer/instalar.ps1 | iex"
)
