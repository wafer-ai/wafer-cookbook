#!/usr/bin/env bash
# Run Qwen Code on Wafer models.
#
# Qwen Code reads an OpenAI-compatible endpoint, key and model from environment variables.
# Any model ID that takes tool calls works; https://pass.wafer.ai/v1/models lists them.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   source qwen-code.sh && qwen

export OPENAI_BASE_URL="https://pass.wafer.ai/v1"
export OPENAI_API_KEY="$WAFER_API_KEY"
export OPENAI_MODEL="Qwen3.8-27B"
