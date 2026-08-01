$ErrorActionPreference = "Stop"
node (Join-Path $PSScriptRoot "scripts/install.js") @args
