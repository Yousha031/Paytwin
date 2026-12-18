$ErrorActionPreference = 'Stop'
Push-Location (Resolve-Path "$PSScriptRoot/../..")
try {
    uv run --project backend --frozen backend/local.py review
    if ($LASTEXITCODE -ne 0) { throw 'Review stopped with an error.' }
} finally {
    Pop-Location
}
