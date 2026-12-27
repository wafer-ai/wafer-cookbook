#!/usr/bin/env bash
# List Wafer's model IDs. Needs no API key.
#
# https://pass.wafer.ai/v1/models is public. Each entry carries the model's context window,
# output limit, features, reasoning efforts, and price per million tokens under `wafer`.
#
# Run:
#   bash list-models.sh
set -euo pipefail

echo "All model IDs:"
curl -sS "https://pass.wafer.ai/v1/models" | jq -r '.data[].id'

echo
echo "Models that take tool calls (what a coding agent needs):"
curl -sS "https://pass.wafer.ai/v1/models" | jq -r '.data[] | select(.wafer.capabilities.tools == true) | .id'

echo
echo "Models that take images:"
curl -sS "https://pass.wafer.ai/v1/models" | jq -r '.data[] | select(.wafer.capabilities.vision == true) | .id'
