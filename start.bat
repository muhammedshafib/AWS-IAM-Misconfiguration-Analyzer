@echo off
setlocal EnableExtensions
rem ============================================================
rem  Double-click this ONE file to start the whole project.
rem  (It replaces start.bat, start.ps1, start-backend.ps1 and
rem   start-frontend.ps1.) Keep it in the project root, next to
rem  the "backend" and "frontend" folders.
rem ============================================================
cd /d "%~dp0"

if /i "%~1"=="backend"  goto :backend
if /i "%~1"=="frontend" goto :frontend

rem ------------------------- MAIN -------------------------
set "BACKEND_URL=http://127.0.0.1:8000/health"
set "FRONTEND_URL=http://127.0.0.1:5173"

echo AWS IAM Misconfiguration Analyzer
echo.

where python >nul 2>&1 || ( echo ERROR: python was not found. Install Python 3.10 or newer and add it to PATH. & goto :fail )
where node   >nul 2>&1 || ( echo ERROR: node was not found. Install the Node.js LTS version. & goto :fail )
where npm    >nul 2>&1 || ( echo ERROR: npm was not found. Install the Node.js LTS version. & goto :fail )
where curl   >nul 2>&1 || ( echo ERROR: curl was not found. It is included with Windows 10 and 11. & goto :fail )

call :launch "Backend"  "%BACKEND_URL%"  backend
call :launch "Frontend" "%FRONTEND_URL%" frontend

echo Waiting for both servers (the first run can take a few minutes)...
set /a tries=0
:wait
curl -s -f -o nul --max-time 2 "%BACKEND_URL%"
if errorlevel 1 goto :notyet
curl -s -f -o nul --max-time 2 "%FRONTEND_URL%"
if errorlevel 1 goto :notyet
goto :ready

:notyet
set /a tries+=1
if %tries% GEQ 300 (
    echo The servers did not start. Check the other two windows for errors.
    goto :fail
)
timeout /t 2 /nobreak >nul
goto :wait

:ready
start "" "%FRONTEND_URL%"
echo Application opened: %FRONTEND_URL%
echo To stop it, close the backend and frontend windows.
timeout /t 5 >nul
exit /b 0

:fail
echo.
pause
exit /b 1

:launch
rem %1 = name, %2 = health url, %3 = mode (backend/frontend)
curl -s -f -o nul --max-time 2 %2
if not errorlevel 1 (
    echo %~1 is already running.
    exit /b 0
)
echo Starting %~1 in a new window...
start "IAM %~1" cmd /k ""%~f0" %3"
exit /b 0

rem ------------------------ BACKEND ------------------------
:backend
title IAM Backend
cd /d "%~dp0backend" || goto :bfail

if not exist "venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    python -m venv venv
    if errorlevel 1 ( echo Could not create the virtual environment. & goto :bfail )
)

rem Reinstall only when requirements.txt changed (or venv was deleted).
fc /b "requirements.txt" "venv\.requirements.installed" >nul 2>&1
if errorlevel 1 (
    echo Installing backend packages...
    "venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 ( echo Backend package installation failed. & goto :bfail )
    copy /y "requirements.txt" "venv\.requirements.installed" >nul
)

echo Starting backend at http://127.0.0.1:8000
"venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
exit /b 0

:bfail
echo.
echo Backend failed to start.
exit /b 1

rem ------------------------ FRONTEND ------------------------
:frontend
title IAM Frontend
cd /d "%~dp0frontend" || goto :ffail

rem Reinstall when package-lock.json changes or an install did not finish.
fc /b "package-lock.json" "node_modules\.lock-installed" >nul 2>&1
if errorlevel 1 (
    echo Installing frontend packages...
    call npm install
    if errorlevel 1 ( echo npm install failed. & goto :ffail )
    copy /y "package-lock.json" "node_modules\.lock-installed" >nul
)

echo Starting frontend at http://127.0.0.1:5173
call npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
exit /b 0

:ffail
echo.
echo Frontend failed to start.
exit /b 1
