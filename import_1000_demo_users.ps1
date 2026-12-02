# Run from the project root after stopping the backend server.
$ErrorActionPreference = "Stop"
$backendPath = Join-Path $PSScriptRoot "backend"
Push-Location $backendPath
try {
    python -m app.utils.import_demo_data
}
finally {
    Pop-Location
}
