@echo off
TITLE VirtuAudit Solutions - Backend Server
COLOR 0B

echo ====================================================
echo         VIRTU-AUDIT SOLUTIONS - BACKEND
echo ====================================================
echo.

:: Load .env variables
if exist .env (
    echo [*] Loading .env ...
    for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
        set "line=%%A"
        if not "!line:~0,1!"=="#" (
            if not "%%A"=="" set "%%A=%%B"
        )
    )
) else (
    echo [!] WARNING: .env not found.
)

echo [*] Installing dependencies...
pip install -r requirements.txt --quiet

echo.
echo [*] Starting server at http://localhost:7860
echo     Press Ctrl+C to stop.
echo.

start "" "http://localhost:7860"

python app.py

echo.
echo [!] Server stopped.
pause
