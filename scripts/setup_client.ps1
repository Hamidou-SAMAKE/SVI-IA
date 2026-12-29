# Installe le client vocal sous Windows (Python 3.10 requis, avec le lanceur py).
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

py -3.10 -m venv .venv-client
if ($LASTEXITCODE -ne 0) { throw "Python 3.10 introuvable : l'installer depuis python.org" }

$python = ".\.venv-client\Scripts\python.exe"
& $python -m pip install --upgrade pip
& $python -m pip install -r client\requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Echec de l'installation des dependances" }

Write-Host "Termine. Lancer : .\.venv-client\Scripts\python.exe client\sam_assistant.py"
