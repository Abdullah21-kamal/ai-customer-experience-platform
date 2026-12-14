<#
.SYNOPSIS
  Starts the AI-Powered Customer Experience Platform locally (prototype).
.DESCRIPTION
  1. Loads the project environment (caches inside .runtime; loopback only).
  2. Creates a random local API token in .env if there is none (never printed).
  3. Starts, if not already running: Ollama (127.0.0.1:11434), the API (127.0.0.1:8000), the web app (127.0.0.1:8501).
  4. With -WithAutomation: starts Docker Desktop if needed and the n8n container (127.0.0.1:5678), and imports the
     workflow on first use.
  Services that are already healthy are reused, so running the script twice does not start duplicates.
  Stop everything with scripts\stop_app.ps1. Nothing is registered as a Windows service or startup item.
.EXAMPLE
  .\scripts\start_app.ps1
  .\scripts\start_app.ps1 -WithAutomation
#>
param([switch]$WithAutomation, [switch]$NoBrowser)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
. "$Root\scripts\env.ps1" | Out-Null
$Pids = Join-Path $Root ".runtime\pids"; $Logs = Join-Path $Root ".runtime\logs"
New-Item -ItemType Directory -Force $Pids, $Logs | Out-Null
$Py = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { throw "Python environment missing: run 'uv sync' first (see README)." }

function Write-Step($m) { Write-Host "  - $m" }
function Test-Port($port) { [bool](Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $port -State Listen -ErrorAction SilentlyContinue) }
function Wait-Http($url, $seconds) {
  for ($i = 0; $i -lt $seconds; $i++) {
    try { Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 3 | Out-Null; return $true } catch { Start-Sleep 1 }
  }
  return $false
}
function Start-Logged($name, $exe, $argList) {
  $out = Join-Path $Logs "$name.log"; $err = Join-Path $Logs "$name.err.log"
  $p = Start-Process -FilePath $exe -ArgumentList $argList -WorkingDirectory $Root -WindowStyle Hidden -PassThru `
       -RedirectStandardOutput $out -RedirectStandardError $err
  Set-Content -Path (Join-Path $Pids "$name.pid") -Value $p.Id -Encoding ascii
  return $p
}
function Invoke-Docker {
  # Docker writes progress to stderr; under ErrorActionPreference=Stop PowerShell 5.1 would treat that as an error.
  # Run it with Continue and judge success by the exit code only.
  $prev = $ErrorActionPreference; $ErrorActionPreference = "Continue"
  try { & docker @args 2>&1 | Out-Null; return $LASTEXITCODE } finally { $ErrorActionPreference = $prev }
}
function Fail($name, $msg) {
  Write-Host "FAILED: $msg" -ForegroundColor Red
  $err = Join-Path $Logs "$name.err.log"
  if (Test-Path $err) { Write-Host "Last log lines ($err):"; Get-Content $err -Tail 15 }
  exit 1
}

Write-Host "AI-Powered Customer Experience Platform (local prototype, synthetic data)" -ForegroundColor Cyan

# ---- local API token (shared by the web app and n8n; not user authentication)
$EnvFile = Join-Path $Root ".env"
if (-not (Test-Path $EnvFile)) { Copy-Item (Join-Path $Root ".env.example") $EnvFile }
$envText = Get-Content $EnvFile -Raw
if ($envText -notmatch "(?m)^CXP_API_TOKEN=\S+") {
  $bytes = New-Object byte[] 32; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
  $tok = -join ($bytes | ForEach-Object { $_.ToString("x2") })
  if ($envText -match "(?m)^CXP_API_TOKEN=") { $envText = $envText -replace "(?m)^CXP_API_TOKEN=.*$", "CXP_API_TOKEN=$tok" }
  else { $envText = $envText.TrimEnd() + "`r`nCXP_API_TOKEN=$tok`r`n" }
  [IO.File]::WriteAllText($EnvFile, $envText, (New-Object Text.UTF8Encoding $false))
  Write-Step "created a local API token in .env (git-ignored)"
}
$env:CXP_API_TOKEN = ([regex]::Match((Get-Content $EnvFile -Raw), "(?m)^CXP_API_TOKEN=(\S+)")).Groups[1].Value

# ---- 1. Ollama
if (Test-Port 11434) { Write-Step "Ollama already running on 127.0.0.1:11434" }
else {
  Write-Step "starting Ollama ..."
  Start-Logged "ollama" "powershell.exe" @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$Root\scripts\start_ollama.ps1`"") | Out-Null
  if (-not (Wait-Http "http://127.0.0.1:11434/api/version" 60)) { Fail "ollama" "Ollama did not start" }
}

# ---- 2. API
if (Test-Port 8000) {
  if (-not (Wait-Http "http://127.0.0.1:8000/api/health" 5)) { Fail "api" "port 8000 is in use by something that is not this API" }
  Write-Step "API already running on 127.0.0.1:8000"
} else {
  Write-Step "starting API ..."
  Start-Logged "api" $Py @("-m", "uvicorn", "cxp.api:app", "--host", "127.0.0.1", "--port", "8000") | Out-Null
  if (-not (Wait-Http "http://127.0.0.1:8000/api/health" 90)) { Fail "api" "API did not become healthy" }
}

# ---- 3. Web app
if (Test-Port 8501) { Write-Step "web app already running on 127.0.0.1:8501" }
else {
  Write-Step "starting web app ..."
  Start-Logged "webapp" $Py @("-m", "streamlit", "run", "app/main.py") | Out-Null
  if (-not (Wait-Http "http://127.0.0.1:8501/_stcore/health" 60)) { Fail "webapp" "web app did not start" }
}

# ---- 4. Optional automation (n8n in Docker)
if ($WithAutomation) {
  $docker = Get-Command docker -ErrorAction SilentlyContinue
  if (-not $docker) { Fail "n8n" "Docker is not installed; automation is optional, the app works without it" }
  if ((Invoke-Docker info --format "{{.ServerVersion}}") -ne 0) {
    $dd = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (-not (Test-Path $dd)) { Fail "n8n" "Docker engine not running and Docker Desktop not found" }
    Write-Step "starting Docker Desktop (first start can take a minute) ..."
    Start-Process $dd | Out-Null
    $ok = $false
    for ($i = 0; $i -lt 150; $i++) { if ((Invoke-Docker info --format "{{.ServerVersion}}") -eq 0) { $ok = $true; break }; Start-Sleep 2 }
    if (-not $ok) { Fail "n8n" "Docker engine did not become ready" }
  }
  New-Item -ItemType Directory -Force (Join-Path $Root ".runtime\n8n") | Out-Null
  Write-Step "starting n8n container ..."
  if ((Invoke-Docker compose --env-file $EnvFile -f "$Root\deploy\n8n\docker-compose.yml" up -d) -ne 0) { Fail "n8n" "docker compose up failed" }
  if (-not (Wait-Http "http://127.0.0.1:5678/healthz" 120)) { Fail "n8n" "n8n did not become healthy (docker logs cxp-n8n)" }
  & "$Root\scripts\n8n_import.ps1"
}

Write-Host ""
Write-Host "Ready:" -ForegroundColor Green
Write-Host "  Web app      http://127.0.0.1:8501"
Write-Host "  API docs     http://127.0.0.1:8000/docs"
if ($WithAutomation) {
  Write-Host "  n8n          http://127.0.0.1:5678"
  Write-Host "  n8n webhook  POST http://127.0.0.1:5678/webhook/cx-inquiry"
}
Write-Host "Stop with: .\scripts\stop_app.ps1"
if (-not $NoBrowser) { Start-Process "http://127.0.0.1:8501" }
