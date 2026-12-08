$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
try { & ./.venv/Scripts/python.exe -m streamlit run app/main.py }
finally { Pop-Location }
