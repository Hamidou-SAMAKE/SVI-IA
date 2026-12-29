#!/usr/bin/env bash
# Installe le client vocal sous Linux.
# Paquets systeme requis (Debian/Ubuntu) :
#   sudo apt install python3-venv python3-tk libportaudio2
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
"$PYTHON" -c 'import sys; v=sys.version_info[:2]; sys.exit(0 if (3,10)<=v<=(3,12) else "Python 3.10 a 3.12 requis. Exemple : PYTHON=python3.12 bash scripts/setup_client.sh")'
"$PYTHON" -c 'import tkinter' || { echo "Installer python3-tk"; exit 1; }
"$PYTHON" -m venv .venv-client
.venv-client/bin/python -m pip install --upgrade pip
.venv-client/bin/python -m pip install -r client/requirements.txt
echo "Termine. Lancer : .venv-client/bin/python client/sam_assistant.py"
