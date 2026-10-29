@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" app.py
) else if exist "..\.venv\Scripts\python.exe" (
  "..\.venv\Scripts\python.exe" app.py
) else (
  echo Primero crea el entorno e instala requirements.txt como indica README.md.
  pause
  exit /b 1
)
pause
