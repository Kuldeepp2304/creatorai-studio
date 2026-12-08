@echo off
setlocal
cd /d "%~dp0"

echo ============================================================================
echo   CreatorAI Studio - Switch to MySQL Database
echo ============================================================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found. Please double-click "setup.bat" first.
    pause
    exit /b 1
)

"venv\Scripts\python.exe" "scripts\configure_mysql.py"
echo.
pause
