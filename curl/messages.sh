#!/usr/bin/env bash
# Wafer's Anthropic-compatible Messages API with curl.
#
# For clients that speak the Anthropic format. The key goes in `x-api-key` (or as a Bearer
# token), and `model` is a Wafer model ID.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   bash messages.sh
set -euo pipefail

MODEL="Kimi-K3.1-Pro"

curl -sS "https://pass.wafer.ai/v1/messages" \
  -H "x-api-key: $WAFER_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "'"$MODEL"'",
    "max_tokens": 1024,
    "system": "Answer in one sentence.",
    "messages": [
      {"role": "user", "content": "What is an open-weight model?"}
    ]
  }'
echo
