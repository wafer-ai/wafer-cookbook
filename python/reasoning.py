"""Reasoning (thinking) on Wafer: set the effort, read the reasoning, count its tokens.

Reasoning text comes back apart from the answer, in `message.reasoning_content`.
Reasoning tokens count toward `max_tokens` and bill as output tokens, so leave headroom.
Each model lists the efforts it accepts, and its default, in `wafer.capabilities.reasoning_effort`
at https://pass.wafer.ai/v1/models.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python reasoning.py
"""
import os

from openai import OpenAI

MODEL = "Qwen4-35B-A3B"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

QUESTION = "A bat and a ball cost $1.10 together. The bat costs $1.00 more than the ball. What does the ball cost?"

for effort in ("none", "high"):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": QUESTION}],
        reasoning_effort=effort,
        max_tokens=4096,
    )
    message = response.choices[0].message
    reasoning = getattr(message, "reasoning_content", None) or ""
    details = response.usage.completion_tokens_details
    print("effort=%s" % effort)
    print("  reasoning: %d characters, %d tokens" % (len(reasoning), details.reasoning_tokens if details else 0))
    print("  output tokens in all: %d" % response.usage.completion_tokens)
    print("  answer: %s" % " ".join((message.content or "").split())[:200])
