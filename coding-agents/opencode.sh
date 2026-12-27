#!/usr/bin/env bash
# Run OpenCode on Wafer models.
#
# Wafer is in OpenCode's provider catalog under the ID `wafer.ai`, so there is no provider to
# configure: OpenCode reads the key from WAFER_API_KEY. Models are named wafer.ai/<MODEL_ID>,
# with the model IDs that https://pass.wafer.ai/v1/models lists.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   bash opencode.sh
set -euo pipefail

# The catalog copy that OpenCode ships with can be out of date: this downloads the current one
# and lists the Wafer models.
opencode models wafer.ai --refresh

opencode -m wafer.ai/GLM-5.3
