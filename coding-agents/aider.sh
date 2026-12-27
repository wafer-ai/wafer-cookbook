#!/usr/bin/env bash
# Run Aider on Wafer models.
#
# Aider talks to any OpenAI-compatible API. Point OPENAI_API_BASE at Wafer, pass the key, and
# name the model as openai/<MODEL_ID>, with the model IDs that https://pass.wafer.ai/v1/models
# lists. Arguments to this script are passed on to Aider.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   bash aider.sh
set -euo pipefail

export OPENAI_API_BASE="https://pass.wafer.ai/v1"
export OPENAI_API_KEY="$WAFER_API_KEY"

# Aider keeps its own table of model names and Wafer's are not in it, so it warns that it does
# not know the model. The warning is turned off here; the model works without the table.
exec aider --model openai/GLM-5.3 --no-show-model-warnings "$@"
