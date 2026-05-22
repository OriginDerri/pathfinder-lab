Set-Location $PSScriptRoot

try {
    python --version | Out-Null
} catch {
    Write-Host "Python was not found. Please install Python 3.10 or newer."
    exit 1
}

python .\astar_visualizer.py

