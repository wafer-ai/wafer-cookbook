"""Wafer with the OpenAI Responses API.

For clients already built on the Responses API. It is stateless on Wafer: nothing is stored,
so `previous_response_id` is not available and each request carries the whole conversation
in `input`. For a new integration, Chat Completions has the widest feature set.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python responses_api.py
"""
import os

from openai import OpenAI

MODEL = "GLM-5.3"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

first = client.responses.create(
    model=MODEL,
    instructions="Answer in one short sentence.",
    input="Name one planet with rings.",
    reasoning={"effort": "none"},
    max_output_tokens=512,
)
print(first.output_text)

# A second turn: send the earlier turns again, since nothing is stored between requests.
second = client.responses.create(
    model=MODEL,
    instructions="Answer in one short sentence.",
    input=[
        {"type": "message", "role": "user", "content": "Name one planet with rings."},
        {"type": "message", "role": "assistant", "content": first.output_text},
        {"type": "message", "role": "user", "content": "How many moons does it have?"},
    ],
    reasoning={"effort": "none"},
    max_output_tokens=512,
)
print(second.output_text)
print("tokens: %d in, %d out" % (second.usage.input_tokens, second.usage.output_tokens))
