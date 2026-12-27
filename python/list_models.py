"""List Wafer's models with their limits, features, and prices. Needs no API key and no packages.

https://pass.wafer.ai/v1/models is public. It is the place to check a model ID, its context
window, whether it takes tools or images, the reasoning efforts it accepts, and its price,
before any of those are written into code.

Run:
    python list_models.py
"""
import json
import urllib.request

request = urllib.request.Request("https://pass.wafer.ai/v1/models", headers={"User-Agent": "wafer-cookbook"})
with urllib.request.urlopen(request, timeout=30) as response:
    models = json.load(response)["data"]


def dollars(card, kind):
    """Dollars per million tokens. The card gives cents, and microcents where a price needs the detail."""
    if card.get(kind + "_microcents_per_million") is not None:
        return card[kind + "_microcents_per_million"] / 1e8
    if card.get(kind + "_cents_per_million") is not None:
        return card[kind + "_cents_per_million"] / 100.0
    return None


def money(value):
    return "n/a" if value is None else "$%.3f" % value


for model in sorted(models, key=lambda m: m["id"]):
    wafer = model["wafer"]
    features = wafer["capabilities"]
    efforts = (features.get("reasoning_effort") or {}).get("efforts") or []
    default = (features.get("reasoning_effort") or {}).get("default")
    chat = features.get("chat_completions") or {}
    card = wafer.get("pricing") or {}
    print(model["id"])
    print("  context %s tokens, tools %s, images %s" % (
        format(wafer["context_length"], ","), "yes" if features.get("tools") else "no", "yes" if features.get("vision") else "no"))
    print("  JSON schema replies %s" % ("yes" if chat.get("json_schema") else "no"))
    print("  reasoning efforts: %s (default: %s)" % (", ".join(efforts) or "not listed", default or "not listed"))
    print("  per million tokens: input %s, cached input %s, output %s" % (
        money(dollars(card, "input")), money(dollars(card, "cache_read")), money(dollars(card, "output"))))
