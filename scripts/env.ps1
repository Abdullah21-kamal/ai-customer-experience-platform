# Dot-source this in a PowerShell session:  . .\scripts\env.ps1
# Sets PROCESS-SCOPED variables only (nothing is written to the user or system environment).
# Purpose: keep caches, temporary files and models started by these scripts inside the project's .runtime folder.
$root = Split-Path -Parent $PSScriptRoot
$rt   = Join-Path $root ".runtime"

$env:UV_CACHE_DIR          = Join-Path $rt "uv-cache"     # uv package/wheel cache
$env:UV_PYTHON_INSTALL_DIR = Join-Path $rt "python"       # uv-managed Python 3.12
$env:UV_PYTHON_BIN_DIR     = Join-Path $rt "python-bin"   # stop uv placing launchers in C:\Users\<you>\.local\bin
$env:UV_NO_MODIFY_PATH     = "1"
$env:TEMP                  = Join-Path $rt "tmp"          # installer/extraction temp files
$env:TMP                   = Join-Path $rt "tmp"
$env:OLLAMA_MODELS         = Join-Path $rt "ollama-models" # model blobs (GBs)
$env:OLLAMA_HOST           = "127.0.0.1:11434"            # loopback only, never exposed to the network
$env:PATH = (Join-Path $rt "tools\uv") + ";" + (Join-Path $rt "tools\ollama") + ";" + $env:PATH

Write-Host "Project env loaded (process scope). Runtime dir: $rt"
