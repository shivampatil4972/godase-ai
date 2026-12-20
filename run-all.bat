@echo off
setlocal EnableExtensions

cd /d "%~dp0"

set "OPEN_BROWSER=1"
set "DO_PAUSE=1"
for %%A in (%*) do (
    if /I "%%~A"=="--no-browser" set "OPEN_BROWSER=0"
    if /I "%%~A"=="--no-pause" set "DO_PAUSE=0"
)

echo ====================================================================
echo   GODASE AI - Intelligent Business Assistant (Full Local Runner)
echo ====================================================================
echo.

if not exist "apps\api\.venv\Scripts\uvicorn.exe" (
    echo [ERROR] Python virtual environment not found at apps\api\.venv
    echo Please create it first: uv venv apps\api\.venv --python 3.12
    if "%DO_PAUSE%"=="1" pause
    exit /b 1
)

if not exist ".env" (
    if exist ".env.example" (
        echo [INFO] Copying .env.example to .env...
        copy /Y ".env.example" ".env" >nul
    ) else (
        echo [ERROR] Neither .env nor .env.example exists.
        if "%DO_PAUSE%"=="1" pause
        exit /b 1
    )
)

if not exist "apps\widget\dist\widget.js" (
    echo [INFO] Building Chat Widget bundle ^(apps\widget\dist\widget.js^)...
    call npm.cmd --workspace=@godase-ai/widget run build
    if errorlevel 1 (
        echo [ERROR] Failed to build widget.
        if "%DO_PAUSE%"=="1" pause
        exit /b 1
    )
)

if not exist "apps\demo\dist" mkdir "apps\demo\dist"
copy /Y "apps\widget\dist\widget.js" "apps\demo\dist\widget.js" >nul
if errorlevel 1 (
    echo [ERROR] Failed to copy widget.js to apps\demo\dist\widget.js
    if "%DO_PAUSE%"=="1" pause
    exit /b 1
)

if not exist "apps\admin\.next\BUILD_ID" (
    echo [INFO] Building Admin Dashboard ^(apps\admin^)...
    call npm.cmd --workspace=@godase-ai/admin run build
    if errorlevel 1 (
        echo [ERROR] Failed to build Admin Dashboard.
        if "%DO_PAUSE%"=="1" pause
        exit /b 1
    )
)

echo [1/3] Starting Backend API on http://localhost:8000 ...
start "GODASE AI Backend (8000)" /D "%~dp0" cmd /k "apps\api\.venv\Scripts\uvicorn.exe app.main:app --app-dir apps\api --host 127.0.0.1 --port 8000"

echo [2/3] Starting Admin Dashboard on http://localhost:3000/admin ...
start "GODASE AI Admin (3000)" /D "%~dp0" cmd /k "npm.cmd --workspace=@godase-ai/admin run start"

echo [3/3] Starting Demo Website on http://localhost:4173 ...
start "GODASE AI Demo (4173)" /D "%~dp0" cmd /k "apps\api\.venv\Scripts\python.exe -m http.server 4173 --directory apps\demo"

echo.
echo Waiting for Backend API, Admin Dashboard, and Demo Website to become ready...
powershell -NoProfile -Command "$deadline = (Get-Date).AddSeconds(45); $ok = $false; while ((Get-Date) -lt $deadline) { try { $h = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8000/api/v1/health' -TimeoutSec 2; $a = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:3000/admin/login' -TimeoutSec 2; $d = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:4173/dist/widget.js' -TimeoutSec 2; if ($h.StatusCode -eq 200 -and $a.StatusCode -eq 200 -and $d.StatusCode -eq 200) { $ok = $true; break } } catch {} Start-Sleep -Milliseconds 700 }; if (-not $ok) { exit 1 }"
if errorlevel 1 (
    echo [WARN] Timed out waiting for one or more servers. Check the service terminal windows for details.
) else (
    echo [OK] All services are running and healthy!
)

echo.
echo   Demo Website + Widget : http://localhost:4173/
echo   Admin Dashboard       : http://localhost:3000/admin/login
echo   Backend Ready Check   : http://localhost:8000/api/v1/ready
echo   Backend OpenAPI Docs  : http://localhost:8000/api/v1/docs
echo.
echo   Dev Admin Credentials : admin@godaseconsultancy.dev / ChangeMe!DevOnly2026
echo   To stop everything    : Close the 3 spawned GODASE AI terminal windows.
echo.

if "%OPEN_BROWSER%"=="1" (
    start "" "http://localhost:4173/"
    start "" "http://localhost:3000/admin/login"
)

if "%DO_PAUSE%"=="1" pause
exit /b 0
