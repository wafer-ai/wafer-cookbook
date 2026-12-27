#!/usr/bin/env bash
# Stream a reply from Wafer as server-sent events.
#
# Each event is a `data:` line with a chat.completion.chunk object. The stream ends with
# `data: [DONE]`. With "stream_options": {"include_usage": true} the last chunk before it has
# no choices and carries the usage for the whole request.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   bash streaming.sh
set -euo pipefail

MODEL="GLM-5.3-Flash"

curl -N -sS "https://pass.wafer.ai/v1/chat/completions" \
  -H "Authorization: Bearer $WAFER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "'"$MODEL"'",
    "messages": [{"role": "user", "content": "Count from 1 to 5."}],
    "max_tokens": 256,
    "reasoning_effort": "none",
    "stream": true,
    "stream_options": {"include_usage": true}
  }'
