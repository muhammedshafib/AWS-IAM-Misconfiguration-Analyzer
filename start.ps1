$ErrorActionPreference = "Stop"

$projectRoot = $PSScriptRoot
$backendDir = Join-Path $projectRoot "backend"
$frontendScript = Join-Path $projectRoot "start-frontend.ps1"

function ConvertTo-EncodedCommand([string]$Command) {
    [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($Command))
}

function Test-LocalPort([int]$Port) {
    $client = [System.Net.Sockets.TcpClient]::new()
    try {
        $client.Connect("127.0.0.1", $Port)
        return $true
    }
    catch {
        return $false
    }
    finally {
        $client.Dispose()
    }
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   AWS IAM Misconfiguration Analyzer" -ForegroundColor Cyan
Write-Host "   Starting backend and frontend..." -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

if (!(Test-Path (Join-Path $backendDir "app\main.py"))) {
    throw "Backend entry point not found: backend\app\main.py"
}
if (!(Test-Path $frontendScript)) {
    throw "Frontend startup script not found: start-frontend.ps1"
}

if (Test-LocalPort 8000) {
    Write-Host "Backend port 8000 is already in use; skipping a second backend." -ForegroundColor Yellow
}
else {
    $backendCommand = @'
$ErrorActionPreference = "Stop"
Set-Location "__BACKEND_DIR__"

if (!(Test-Path ".\venv\Scripts\python.exe")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Cyan
    python -m venv venv
    if ($LASTEXITCODE -ne 0) { throw "Could not create the Python virtual environment." }
}

$requirementsHash = (Get-FileHash "requirements.txt" -Algorithm SHA256).Hash
$hashFile = ".requirements-installed-hash"
$installedHash = if (Test-Path $hashFile) { (Get-Content $hashFile -Raw).Trim() } else { "" }

if ($installedHash -ne $requirementsHash) {
    Write-Host "Installing/updating backend packages..." -ForegroundColor Cyan
    & ".\venv\Scripts\python.exe" -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw "Backend dependency installation failed." }
    Set-Content -Path $hashFile -Value $requirementsHash
}
else {
    Write-Host "Backend dependencies are already installed." -ForegroundColor Green
}

Write-Host "Starting FastAPI at http://127.0.0.1:8000" -ForegroundColor Green
& ".\venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
'@
    $backendCommand = $backendCommand.Replace("__BACKEND_DIR__", $backendDir.Replace("'", "''"))
    $encoded = ConvertTo-EncodedCommand $backendCommand
    Start-Process -FilePath "powershell.exe" -ArgumentList @("-NoExit", "-ExecutionPolicy", "Bypass", "-EncodedCommand", $encoded)
}

if (Test-LocalPort 5173) {
    Write-Host "Frontend port 5173 is already in use; skipping a second frontend." -ForegroundColor Yellow
}
else {
    $frontendCommand = "& '$($frontendScript.Replace("'", "''"))'"
    $encoded = ConvertTo-EncodedCommand $frontendCommand
    Start-Process -FilePath "powershell.exe" -ArgumentList @("-NoExit", "-ExecutionPolicy", "Bypass", "-EncodedCommand", $encoded)
}

Write-Host "Waiting for the frontend to start..." -ForegroundColor Cyan
$frontendReady = $false
for ($i = 0; $i -lt 60; $i++) {
    if (Test-LocalPort 5173) {
        $frontendReady = $true
        break
    }
    Start-Sleep -Seconds 1
}

if ($frontendReady) {
    Start-Process "http://localhost:5173"
    Write-Host "Application opened: http://localhost:5173" -ForegroundColor Green
}
else {
    Write-Host "Frontend did not become ready within 60 seconds. Check its terminal window." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Backend API: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "API docs:    http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host "Stop servers with Ctrl+C in their terminal windows, or close those windows." -ForegroundColor Gray
