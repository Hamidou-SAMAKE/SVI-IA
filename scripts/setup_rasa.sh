#!/usr/bin/env bash
# Installe le serveur Rasa (Linux ou WSL) et entraine le modele.
set -euo pipefail
cd "$(dirname "$0")/.."

# Rasa 3.6 exige Python 3.10. S'il est absent (Ubuntu 24.04 fournit 3.12),
# on le telecharge avec uv, sans toucher au Python du systeme.
if [ ! -x .venv-rasa/bin/python ]; then
    if command -v python3.10 >/dev/null; then
        python3.10 -m venv .venv-rasa
    else
        echo "Python 3.10 absent, telechargement avec uv..."
        python3 -m venv .venv-uv
        .venv-uv/bin/pip install --quiet uv
        .venv-uv/bin/uv venv --seed --python 3.10 .venv-rasa
    fi
fi

.venv-rasa/bin/python -m pip install --upgrade pip
.venv-rasa/bin/python -m pip install -r rasa/requirements.txt

bash scripts/train_rasa.sh
echo "Installation terminee. Demarrer le serveur : bash scripts/run_rasa.sh"
