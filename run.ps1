param(
  [switch]$Restart
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendOut = Join-Path $root "backend\uvicorn.out.log"
$backendErr = Join-Path $root "backend\uvicorn.err.log"
$frontendOut = Join-Path $root "frontend\vite.out.log"
$frontendErr = Join-Path $root "frontend\vite.err.log"

# Load optional local environment variables, for example DEEPSEEK_API_KEY.
$envFile = Join-Path $root ".env"
if (Test-Path -LiteralPath $envFile) {
  foreach ($rawLine in Get-Content -LiteralPath $envFile) {
    $line = $rawLine.Trim()
    if ($line -eq "" -or $line.StartsWith("#") -or -not $line.Contains("=")) {
      continue
    }

    $parts = $line.Split("=", 2)
    $name = $parts[0].Trim()
    $value = $parts[1].Trim().Trim('"').Trim("'")
    if ($name) {
      [Environment]::SetEnvironmentVariable($name, $value, "Process")
    }
  }
}

function Get-PortListenerProcessIds {
  param([int]$Port)

  return @(Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue |
    Where-Object { $_.State -eq "Listen" } |
    Select-Object -ExpandProperty OwningProcess -Unique)
}

function Test-PortInUse {
  param([int]$Port)

  return (Get-PortListenerProcessIds -Port $Port).Count -gt 0
}

function Stop-PortListeners {
  param(
    [int]$Port,
    [string]$ServiceName
  )

  $listenerProcessIds = Get-PortListenerProcessIds -Port $Port
  foreach ($listenerProcessId in $listenerProcessIds) {
    try {
      $process = Get-Process -Id $listenerProcessId -ErrorAction Stop
      Write-Host "Stopping $ServiceName on port $Port. PID: $listenerProcessId ($($process.ProcessName))"
      Stop-Process -Id $listenerProcessId -Force
    } catch {
      Write-Host "Could not stop PID $listenerProcessId on port ${Port}: $($_.Exception.Message)"
    }
  }
}

Write-Host "Algorithm Visualization System - starting services"
Write-Host "Project root: $root"

if ($Restart) {
  Stop-PortListeners -Port 8000 -ServiceName "Backend"
  Stop-PortListeners -Port 5173 -ServiceName "Frontend"
  Start-Sleep -Milliseconds 600
}

if (Test-PortInUse 8000) {
  Write-Host "Backend port 8000 is already in use. Skip backend startup. Use .\run.ps1 -Restart to reload backend code."
} else {
  $backendArgs = @(
    "-m",
    "uvicorn",
    "backend.app.main:app",
    "--reload",
    "--host",
    "127.0.0.1",
    "--port",
    "8000"
  )

  $backendOptions = @{
    FilePath = "python"
    ArgumentList = $backendArgs
    WorkingDirectory = $root
    RedirectStandardOutput = $backendOut
    RedirectStandardError = $backendErr
    WindowStyle = "Hidden"
    PassThru = $true
  }

  $backend = Start-Process @backendOptions
  Write-Host "Backend started. PID: $($backend.Id)"
}

if (Test-PortInUse 5173) {
  Write-Host "Frontend port 5173 is already in use. Skip frontend startup. Use .\run.ps1 -Restart to restart both services."
} else {
  $frontendArgs = @(
    "run",
    "dev",
    "--",
    "--host",
    "127.0.0.1",
    "--port",
    "5173"
  )

  $frontendOptions = @{
    FilePath = "npm.cmd"
    ArgumentList = $frontendArgs
    WorkingDirectory = (Join-Path $root "frontend")
    RedirectStandardOutput = $frontendOut
    RedirectStandardError = $frontendErr
    WindowStyle = "Hidden"
    PassThru = $true
  }

  $frontend = Start-Process @frontendOptions
  Write-Host "Frontend started. PID: $($frontend.Id)"
}

Write-Host ""
Write-Host "Frontend URL: http://127.0.0.1:5173/"
Write-Host "Backend URL: http://127.0.0.1:8000/"
Write-Host "Backend health: http://127.0.0.1:8000/api/health"
Write-Host ""
Write-Host "Log files:"
Write-Host "  backend\uvicorn.out.log"
Write-Host "  backend\uvicorn.err.log"
Write-Host "  frontend\vite.out.log"
Write-Host "  frontend\vite.err.log"

