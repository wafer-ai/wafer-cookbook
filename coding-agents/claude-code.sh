#!/usr/bin/env bash
# Run Claude Code on Wafer models.
#
# Claude Code reads its endpoint, key, and models from environment variables. The base URL has
# no /v1: Claude Code adds /v1/messages. Any model ID that takes tool calls works in any slot;
# see https://docs.wafer.ai/serverless/coding-agents for the details.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   source claude-code.sh && claude

export ANTHROPIC_BASE_URL="https://pass.wafer.ai"
export ANTHROPIC_AUTH_TOKEN="$WAFER_API_KEY"
export ANTHROPIC_MODEL="Kimi-K3.1-Pro"                 # the model the session runs on
export ANTHROPIC_DEFAULT_OPUS_MODEL="Kimi-K3.1-Pro"
export ANTHROPIC_DEFAULT_SONNET_MODEL="Kimi-K3.1-Pro"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="GLM-5.3-Flash"   # Claude Code uses this slot for background work
