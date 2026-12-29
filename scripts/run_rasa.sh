#!/usr/bin/env bash
# Demarre le serveur Rasa sur http://localhost:5005 (Ctrl+C pour arreter).
set -euo pipefail
cd "$(dirname "$0")/../rasa"
export RASA_TELEMETRY_ENABLED=false SQLALCHEMY_SILENCE_UBER_WARNING=1
exec ../.venv-rasa/bin/python -m rasa run --model models/sam.tar.gz --port 5005
