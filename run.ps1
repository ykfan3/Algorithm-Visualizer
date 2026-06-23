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

function Test-PortInUse {
  param([int]$Port)

  $connection = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue |
    Where-Object { $_.State -eq "Listen" } |
    Select-Object -First 1

  return $null -ne $connection
}

Write-Host "Algorithm Visualization System - starting services"
Write-Host "Project root: $root"

if (Test-PortInUse 8000) {
  Write-Host "Backend port 8000 is already in use. Skip backend startup."
} else {
  $backendArgs = @(
    "-m",
    "uvicorn",
    "backend.app.main:app",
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
  Write-Host "Frontend port 5173 is already in use. Skip frontend startup."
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

