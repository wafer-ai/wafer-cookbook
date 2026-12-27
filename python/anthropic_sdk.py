"""Wafer with the Anthropic SDK (the Messages API).

Wafer accepts Anthropic Messages requests, so code written for the Anthropic SDK runs on
open-weight models by changing the base URL, the key, and the model ID. The base URL has
no /v1: the SDK adds /v1/messages.

One difference to know: on Wafer, `usage.input_tokens` counts every prompt token, cached
ones included. Subtract `usage.cache_read_input_tokens` to get the uncached part.

Run:
    pip install anthropic
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python anthropic_sdk.py
"""
import os

from anthropic import Anthropic

MODEL = "Kimi-K3.1-Pro"

client = Anthropic(base_url="https://pass.wafer.ai", api_key=os.environ["WAFER_API_KEY"])

message = client.messages.create(
    model=MODEL,
    max_tokens=1024,
    system="Answer in one sentence.",
    messages=[{"role": "user", "content": "Why do open-weight models matter to a developer?"}],
)

print("".join(block.text for block in message.content if block.type == "text"))
print("tokens: %d in, %d out, stop reason %s" % (message.usage.input_tokens, message.usage.output_tokens, message.stop_reason))
