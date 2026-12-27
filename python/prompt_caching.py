"""Prompt caching on Wafer: it is automatic, and this shows what it saves.

When a request starts with the same tokens as a recent one, Wafer reuses the cached prefix
and bills those tokens at the model's cache-read price. There is no `cache_control` field to
send. A hit is likely, not certain, so read `usage.prompt_tokens_details.cached_tokens`.

To get more hits, keep the part that stays the same (system prompt, tool definitions, long
documents) at the start of the prompt and put what changes at the end.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python prompt_caching.py
"""
import json
import os
import urllib.request

from openai import OpenAI

MODEL = "GLM-5.3-Flash"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

# A long prefix that stays the same from request to request, like an agent's system prompt.
HANDBOOK = "\n".join(
    "Rule %d: orders in region %d ship from warehouse %d within %d days and are refunded within %d days."
    % (n, n % 17, n % 9, 2 + n % 5, 14 + n % 30)
    for n in range(1, 401)
)
QUESTIONS = ("Which warehouse ships orders under rule 37?", "How many days until a refund under rule 212?",
             "Which region does rule 400 cover?")


def price_card(model):
    """Prices in dollars per million tokens, from the public model list."""
    request = urllib.request.Request("https://pass.wafer.ai/v1/models", headers={"User-Agent": "wafer-cookbook"})
    with urllib.request.urlopen(request, timeout=30) as response:
        card = next(m for m in json.load(response)["data"] if m["id"] == model)["wafer"]["pricing"]

    def dollars(kind):
        if card.get(kind + "_microcents_per_million") is not None:
            return card[kind + "_microcents_per_million"] / 1e8
        return card[kind + "_cents_per_million"] / 100.0

    return {"input": dollars("input"), "cache_read": dollars("cache_read"), "output": dollars("output")}


price = price_card(MODEL)
print("%s per million tokens: input $%.4f, cached input $%.4f, output $%.4f"
      % (MODEL, price["input"], price["cache_read"], price["output"]))

for question in QUESTIONS:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": HANDBOOK}, {"role": "user", "content": question}],
        reasoning_effort="none",
        max_tokens=512,
    )
    usage = response.usage
    cached = usage.prompt_tokens_details.cached_tokens if usage.prompt_tokens_details else 0
    uncached = usage.prompt_tokens - cached
    cost = (uncached * price["input"] + cached * price["cache_read"] + usage.completion_tokens * price["output"]) / 1e6
    without = (usage.prompt_tokens * price["input"] + usage.completion_tokens * price["output"]) / 1e6
    print("prompt %d tokens, %d cached | cost $%.6f, without the cache $%.6f | %s"
          % (usage.prompt_tokens, cached, cost, without, " ".join((response.choices[0].message.content or "").split())[:60]))
