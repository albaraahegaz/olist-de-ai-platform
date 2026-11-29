# Start FastAPI (8001) and Next.js (3000). Open http://localhost:3000
# Usage:  .\start.ps1

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"
$uvicorn = Join-Path $backend ".venv\Scripts\uvicorn.exe"

# If npm is not in PATH, check default Node.js installation location
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    if (Test-Path "C:\Program Files\nodejs") {
        $env:Path = "C:\Program Files\nodejs;" + $env:Path
    }
}
$npm = Get-Command npm -ErrorAction SilentlyContinue

if (-not (Test-Path $uvicorn)) {
    Write-Error "Missing $uvicorn. Create the venv and pip install -r backend\requirements.txt first."
}
if (-not $npm) {
    Write-Error "npm is not on PATH. Install Node.js first."
}

$envLocal = Join-Path $frontend ".env.local"
if (-not (Test-Path $envLocal)) {
    [System.IO.File]::WriteAllText($envLocal, "NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001`n")
    Write-Host "Wrote frontend\.env.local -> FastAPI on port 8001"
}

Write-Host "Starting FastAPI on http://127.0.0.1:8001"
Start-Process cmd.exe -ArgumentList "/k","cd /d `"$backend`" && `"$uvicorn`" app.main:app --port 8001"

Start-Sleep -Seconds 2

Write-Host "Starting Next.js on http://localhost:3000"
Start-Process cmd.exe -ArgumentList "/k","cd /d `"$frontend`" && npm run dev -- --port 3000"

Start-Sleep -Seconds 3
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "Dashboard: http://localhost:3000"
Write-Host "API:       http://127.0.0.1:8001/health"
Write-Host "Pages use the Gold snapshot. Click Refresh Gold to rebuild from Snowflake."
Write-Host "Close the two new windows to stop the app."
