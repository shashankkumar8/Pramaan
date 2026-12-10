$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "Starting Pramaan Backend (http://127.0.0.1:8000)..."
$backendJob = Start-Process -FilePath "$root\backend\.venv\Scripts\uvicorn.exe" -ArgumentList "main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory "$root\backend" -PassThru

Write-Host "Starting Pramaan Frontend (http://localhost:5173)..."
$frontendJob = Start-Process -FilePath "npm.cmd" -ArgumentList "run", "dev" -WorkingDirectory "$root\frontend" -PassThru

Write-Host "Pramaan running. Press Enter to stop both servers."
Read-Host
Stop-Process -Id $backendJob.Id -ErrorAction SilentlyContinue
Stop-Process -Id $frontendJob.Id -ErrorAction SilentlyContinue
