param(
    [switch]$Build
)

$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$backend = $null
$frontend = $null

Write-Host "Starting QuantForge..." -ForegroundColor Cyan

docker info *> $null

if ($LASTEXITCODE -ne 0) {
    throw "Please start Docker Desktop first."
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "Python virtual environment not found."
}

foreach ($port in @(8000, 5173)) {

    if (Get-NetTCPConnection `
        -LocalPort $port `
        -State Listen `
        -ErrorAction SilentlyContinue) {

        throw "Port $port is already in use. Stop the existing application first."

    }

}

try {

    Write-Host "Starting Redis and Celery..." -ForegroundColor Yellow

    if ($Build) {
        docker compose up -d --build
    }
    else {
        docker compose up -d
    }

    if ($LASTEXITCODE -ne 0) {
        throw "Docker Compose startup failed."
    }

    Write-Host "Starting FastAPI..." -ForegroundColor Yellow

    $backend = Start-Process `
        -FilePath "powershell.exe" `
        -WorkingDirectory $PSScriptRoot `
        -ArgumentList "-NoProfile", "-NoExit", "-Command", "& '.\.venv\Scripts\python.exe' -m uvicorn src.api.main:app --reload" `
        -PassThru

    Write-Host "Starting React..." -ForegroundColor Yellow

    $frontend = Start-Process `
        -FilePath "powershell.exe" `
        -WorkingDirectory "$PSScriptRoot\frontend" `
        -ArgumentList "-NoProfile", "-NoExit", "-Command", "npm.cmd run dev -- --strictPort" `
        -PassThru

    Write-Host ""
    Write-Host "QuantForge services launched!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Frontend: http://localhost:5173"
    Write-Host "Backend:  http://127.0.0.1:8000"
    Write-Host "API Docs: http://127.0.0.1:8000/docs"
    Write-Host ""

    Read-Host "Press Enter to shut down QuantForge"

}
finally {

    Write-Host "Stopping QuantForge..." -ForegroundColor Yellow

    if ($frontend -and -not $frontend.HasExited) {
        taskkill /PID $frontend.Id /T /F | Out-Null
    }

    if ($backend -and -not $backend.HasExited) {
        taskkill /PID $backend.Id /T /F | Out-Null
    }

    docker compose stop

    Write-Host "QuantForge stopped." -ForegroundColor Green

}