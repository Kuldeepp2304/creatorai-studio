@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ============================================================================
echo   CreatorAI Studio - First-Time Setup (Windows)
echo ============================================================================
echo.

REM 1. Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please download Python 3.12+ from https://www.python.org/downloads/
    echo IMPORTANT: Check "Add Python to PATH" during installation.
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do echo [OK] Found %%i

REM 2. Create virtual environment if missing
if not exist "venv\Scripts\python.exe" (
    echo [STEP] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Could not create virtual environment.
        pause
        exit /b 1
    )
) else (
    echo [OK] Virtual environment already exists.
)

REM 3. Activate venv and install requirements
call "venv\Scripts\activate.bat"
echo [STEP] Installing required Python libraries...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install packages from requirements.txt.
    pause
    exit /b 1
)
echo [OK] All dependencies installed.

REM 4. Check .env configuration file
if not exist ".env" (
    echo [STEP] Creating .env from .env.example...
    copy ".env.example" ".env" >nul
    echo [ACTION NEEDED] A new .env file was created.
    echo Please open .env in Notepad to add your MySQL password and GEMINI_API_KEY.
) else (
    echo [OK] Found .env configuration file.
)

REM 5. Check MySQL availability
where mysql >nul 2>&1
if errorlevel 1 (
    echo [INFO] MySQL command-line client was not detected in PATH.
    echo        If you have not installed MySQL Server yet, see README.md for easy steps.
) else (
    echo [OK] MySQL client detected.
)

REM 6. Validate Django configuration and database connectivity
echo [STEP] Checking Django configuration and database connection...
python manage.py check --database default
if errorlevel 1 (
    echo.
    echo [ERROR] Database connection or configuration check failed.
    echo Please check your .env settings (DB_NAME, DB_USER, DB_PASSWORD, or USE_SQLITE_FALLBACK).
    echo See README.md for step-by-step MySQL setup help.
    pause
    exit /b 1
)

REM 7. Run migrations
echo [STEP] Running database migrations...
python manage.py migrate
if errorlevel 1 (
    echo [ERROR] Database migration failed.
    pause
    exit /b 1
)

REM 8. Collect static files
echo [STEP] Collecting static files...
python manage.py collectstatic --noinput
if errorlevel 1 (
    echo [WARNING] collectstatic reported a warning, continuing...
)

echo.
echo ============================================================================
echo   SETUP COMPLETE!
echo   Next step: Double-click "run.bat" to start CreatorAI Studio.
echo ============================================================================
pause
