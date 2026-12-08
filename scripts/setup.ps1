param([string]$PythonCommand = "python3.14")
$ErrorActionPreference = "Stop"
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
        & $PythonCommand -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Python environment creation failed. Pass -PythonCommand with a valid Python executable.' }
    }
    $runtime = Join-Path (Get-Location) '.venv/Scripts/python.exe'
    & $runtime -m pip install -r requirements.lock.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
    & $runtime scripts/download_data.py
    if ($LASTEXITCODE -ne 0) { throw 'Dataset acquisition failed; check network access.' }
    if (-not (Test-Path -LiteralPath 'data/metadata/dataset_profile.json')) {
        & $runtime scripts/prepare_data.py
        if ($LASTEXITCODE -ne 0) { throw 'Dataset preparation failed.' }
    }
    & $runtime scripts/train_models.py
    if ($LASTEXITCODE -ne 0) { throw 'Training failed.' }
    & $runtime scripts/evaluate_models.py
    if ($LASTEXITCODE -ne 0) { throw 'Artifact verification failed. See docs/setup.md.' }
    if (-not (Test-Path -LiteralPath 'experiments/backtesting.json')) {
        & $runtime scripts/backtest.py
        if ($LASTEXITCODE -ne 0) { throw 'Backtest failed.' }
    }
    & $runtime scripts/report_results.py
    if ($LASTEXITCODE -ne 0) { throw 'Experiment reporting failed.' }
    & $runtime -m pytest -q
    if ($LASTEXITCODE -ne 0) { throw 'Verification failed.' }
    Write-Output 'FinSight is ready. Run ./scripts/start.ps1'
} finally {
    Pop-Location
}
