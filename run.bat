@echo off
rem Sets up the project if needed, then starts the web page
cd /d "%~dp0"

if not exist .venv (
    python -m venv .venv || goto :error
)
.venv\Scripts\python -m pip install -q -r requirements.txt || goto :error

start "" /b cmd /c "timeout /t 3 >nul & start http://127.0.0.1:8001"
.venv\Scripts\python -m uvicorn web:app --port 8001 || goto :error
exit /b 0

:error
echo Something went wrong. Read the message above.
pause
exit /b 1
