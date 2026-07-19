@echo off
REM Starts the Notes To Audio web app using the project virtual environment.
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Create it first:
    echo     python -m venv .venv
    echo     .venv\Scripts\python.exe -m pip install -r requirements.txt
    pause
    exit /b 1
)

echo Starting Notes To Audio...
".venv\Scripts\python.exe" web_app.py
pause
