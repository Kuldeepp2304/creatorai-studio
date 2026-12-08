@echo off
setlocal
cd /d "%~dp0"

echo ============================================================================
echo   Starting CreatorAI Studio...
echo ============================================================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found.
    echo Please double-click "setup.bat" first to install everything automatically.
    pause
    exit /b 1
)

if not exist ".env" (
    echo [INFO] .env file was missing. Creating a default .env from .env.example...
    copy ".env.example" ".env" >nul
)

call "venv\Scripts\activate.bat"

echo [STEP] Checking configuration and database connection...
"venv\Scripts\python.exe" manage.py check --database default
if errorlevel 1 (
    echo.
    echo [ERROR] Could not connect to the database!
    echo Make sure MySQL Server is running and your .env password is correct,
    echo or set USE_SQLITE_FALLBACK=True in .env for temporary local mode.
    pause
    exit /b 1
)

echo [STEP] Applying any pending database updates...
"venv\Scripts\python.exe" manage.py migrate --noinput
if errorlevel 1 (
    echo.
    echo [ERROR] Database migration failed.
    pause
    exit /b 1
)

REM Stop any older CreatorAI Studio server already using port 8000 so new settings load cleanly
for /f "tokens=5" %%a in ('netstat -ano ^| findstr "127.0.0.1:8000" ^| findstr "LISTENING"') do (
    echo [INFO] Restarting existing server on port 8000...
    taskkill /PID %%a /F >nul 2>&1
)

echo.
echo [OK] Everything is ready!
echo [INFO] Opening http://127.0.0.1:8000/ in your web browser...
echo [TIP]  Keep this window open while using the website.
echo        To stop the website later, press CTRL+C or close this window.
echo.

start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8000/"
"venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000

echo.
echo [INFO] Server stopped. If it closed unexpectedly, check the message above.
pause
