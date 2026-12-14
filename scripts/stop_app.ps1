<#
.SYNOPSIS
  Stops what scripts\start_app.ps1 started: web app and API; Ollama and n8n on request.
.DESCRIPTION
  Only processes recorded in .runtime\pids (or listening on the project ports AND running from this project's
  Python/Ollama) are stopped. Docker Desktop itself is left running (it is a user application); the n8n
  container is stopped with -IncludeAutomation. Data (SQLite, n8n workflows) is kept.
.EXAMPLE
  .\scripts\stop_app.ps1                 # web app + API
  .\scripts\stop_app.ps1 -All            # also Ollama (frees ~6 GiB VRAM) and the n8n container
#>
param([switch]$IncludeOllama, [switch]$IncludeAutomation, [switch]$All)
$Root = Split-Path -Parent $PSScriptRoot
$Pids = Join-Path $Root ".runtime\pids"
if ($All) { $IncludeOllama = $true; $IncludeAutomation = $true }

function Stop-Ours($name, $port) {
  $stopped = $false
  $pidFile = Join-Path $Pids "$name.pid"
  $ids = @()
  if (Test-Path $pidFile) { $ids += [int](Get-Content $pidFile) }
  $conn = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $port -State Listen -ErrorAction SilentlyContinue
  if ($conn) { $ids += $conn.OwningProcess }
  foreach ($id in ($ids | Select-Object -Unique)) {
    $p = Get-Process -Id $id -ErrorAction SilentlyContinue
    if (-not $p) { continue }
    $path = $p.Path
    # only stop processes that belong to this project (its venv/runtime) or the PowerShell launcher we recorded
    if ($path -and ($path.StartsWith($Root, [StringComparison]::OrdinalIgnoreCase) -or
                    ($p.ProcessName -eq "powershell" -and (Test-Path $pidFile) -and [int](Get-Content $pidFile) -eq $id))) {
      Get-CimInstance Win32_Process -Filter "ParentProcessId=$id" -ErrorAction SilentlyContinue |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
      Stop-Process -Id $id -Force -ErrorAction SilentlyContinue
      $stopped = $true
    }
  }
  Remove-Item $pidFile -ErrorAction SilentlyContinue
  Start-Sleep 1
  $still = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $port -State Listen -ErrorAction SilentlyContinue
  if ($still) { Write-Host "  - $name : port $port still in use by pid $($still.OwningProcess) (not ours; left running)" }
  elseif ($stopped) { Write-Host "  - $name stopped" } else { Write-Host "  - $name was not running" }
}

Stop-Ours "webapp" 8501
Stop-Ours "api" 8000
if ($IncludeOllama) { Stop-Ours "ollama" 11434 }
if ($IncludeAutomation -and (Get-Command docker -ErrorAction SilentlyContinue)) {
  # Stop only this project's container, by name (the compose file needs the .env token just to be parsed).
  $prev = $ErrorActionPreference; $ErrorActionPreference = "Continue"
  $exists = docker ps -a --filter "name=^cxp-n8n$" --format "{{.Names}}" 2>$null
  if ($exists -eq "cxp-n8n") { docker stop cxp-n8n 2>&1 | Out-Null; $code = $LASTEXITCODE } else { $code = $null }
  $ErrorActionPreference = $prev
  if ($null -eq $code) { Write-Host "  - n8n container was not present" }
  elseif ($code -eq 0) { Write-Host "  - n8n container stopped (Docker Desktop left running; quit it from the tray if you want)" }
  else { Write-Host "  - FAILED to stop the n8n container (exit $code); try: docker stop cxp-n8n" -ForegroundColor Red }
}
