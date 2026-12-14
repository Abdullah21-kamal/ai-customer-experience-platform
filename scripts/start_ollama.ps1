# Starts the portable Ollama server (from the official standalone zip) bound to 127.0.0.1 only.
# Models are stored under .runtime\ollama-models. Stop it with Ctrl+C or by its process id.
. (Join-Path $PSScriptRoot "env.ps1")
$log = Join-Path (Split-Path -Parent $PSScriptRoot) ".runtime\ollama-serve.log"
Write-Host "Starting ollama serve on $env:OLLAMA_HOST, logging to $log"
& ollama.exe serve *>> $log
