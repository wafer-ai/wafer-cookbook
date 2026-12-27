"""First request to Wafer with the OpenAI SDK.

Wafer serves open-weight models behind an OpenAI-compatible API, so the only changes
from an OpenAI integration are the base URL, the key, and the model ID.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python quickstart.py
"""
import os

from openai import OpenAI

MODEL = "GLM-5.3"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "Reply with one word: ready"}],
    # Some models reason before they answer, and reasoning tokens count toward max_tokens.
    # "none" asks for the answer straight away. Leave it out to use the model's default.
    reasoning_effort="none",
    max_tokens=128,
)

print(response.choices[0].message.content)
print("tokens: %d in, %d out" % (response.usage.prompt_tokens, response.usage.completion_tokens))
