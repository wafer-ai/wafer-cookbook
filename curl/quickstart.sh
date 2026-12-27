#!/usr/bin/env bash
# First request to Wafer with curl.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   bash quickstart.sh
set -euo pipefail

MODEL="GLM-5.3"

# Some models reason before they answer, and reasoning tokens count toward max_tokens.
# "reasoning_effort": "none" asks for the answer straight away.
curl -sS "https://pass.wafer.ai/v1/chat/completions" \
  -H "Authorization: Bearer $WAFER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "'"$MODEL"'",
    "messages": [
      {"role": "user", "content": "Reply with one word: ready"}
    ],
    "max_tokens": 128,
    "reasoning_effort": "none"
  }'
echo
