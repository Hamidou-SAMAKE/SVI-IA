#!/usr/bin/env bash
# Reentraine le modele. A relancer apres chaque modification dans rasa/.
set -euo pipefail
cd "$(dirname "$0")/../rasa"
export RASA_TELEMETRY_ENABLED=false SQLALCHEMY_SILENCE_UBER_WARNING=1
../.venv-rasa/bin/python -m rasa train --fixed-model-name sam
