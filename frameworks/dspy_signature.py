"""Wafer with DSPy: a signature with typed output fields.

`dspy.LM` reaches an OpenAI-compatible API when the model name starts with `openai/` and
`api_base` is the API's base URL, so it needs only Wafer's base URL, the key, and a model ID.

Run:
    pip install dspy
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python dspy_signature.py
"""
import os
from typing import Literal

import dspy

MODEL = "GLM-5.3"

lm = dspy.LM(
    "openai/" + MODEL,
    api_base="https://pass.wafer.ai/v1",
    api_key=os.environ["WAFER_API_KEY"],
    max_tokens=2048,
)
dspy.configure(lm=lm)


class Triage(dspy.Signature):
    """Triage a customer support message."""

    message: str = dspy.InputField()
    category: Literal["billing", "delivery", "other"] = dspy.OutputField()
    urgent: bool = dspy.OutputField()


triage = dspy.Predict(Triage)
result = triage(message="My parcel was due on Monday and has not arrived. I need it for a wedding on Friday.")
print("category: %s, urgent: %s" % (result.category, result.urgent))
