<#
.SYNOPSIS
  Imports and publishes the project's n8n workflow (deploy/n8n/workflows/cx_inquiry_routing.json) into the local
  n8n container (cxp-n8n). Safe to run repeatedly: importing the same workflow id updates it in place.
  Called by scripts/start_app.ps1 -WithAutomation.
#>
$ErrorActionPreference = "Stop"
function Invoke-Docker {
  # Docker writes progress to stderr; under ErrorActionPreference=Stop PowerShell 5.1 would treat that as an error.
  # Run it with Continue and judge success by the exit code only.
  $prev = $ErrorActionPreference; $ErrorActionPreference = "Continue"
  try { & docker @args 2>&1 | Out-Null; return $LASTEXITCODE } finally { $ErrorActionPreference = $prev }
}
$Id = "cxInquiryRouting01"
$Root = Split-Path -Parent $PSScriptRoot
$Wf = Join-Path $Root "deploy\n8n\workflows\cx_inquiry_routing.json"
$Marker = Join-Path $Root ".runtime\n8n\.cxp_workflow_sha256"
$running = docker ps --filter "name=^cxp-n8n$" --format "{{.Names}}"
if ($running -ne "cxp-n8n") { throw "n8n container cxp-n8n is not running (start_app.ps1 -WithAutomation)" }
$hash = (Get-FileHash $Wf -Algorithm SHA256).Hash
if ((Test-Path $Marker) -and ((Get-Content $Marker -Raw).Trim() -eq $hash)) {
  Write-Host "  - n8n workflow '$Id' already imported (unchanged)"
  return
}

if ((Invoke-Docker exec cxp-n8n n8n import:workflow --input=/workflows/cx_inquiry_routing.json) -ne 0) { throw "workflow import failed (docker logs cxp-n8n)" }
if ((Invoke-Docker exec cxp-n8n n8n publish:workflow --id=$Id) -ne 0) { throw "workflow publish failed" }
# A published workflow's production webhook is registered when n8n (re)starts.
if ((Invoke-Docker restart cxp-n8n) -ne 0) { throw "n8n restart failed" }
for ($i = 0; $i -lt 60; $i++) {
  try { Invoke-WebRequest "http://127.0.0.1:5678/healthz" -UseBasicParsing -TimeoutSec 2 | Out-Null; break } catch { Start-Sleep 1 }
}
Set-Content -Path $Marker -Value $hash -Encoding ascii
Write-Host "  - n8n workflow '$Id' imported and published (webhook POST http://127.0.0.1:5678/webhook/cx-inquiry)"
