"""Stream a reply from Wafer token by token, then read the usage for the whole request.

With `stream_options={"include_usage": True}` the stream ends with one more chunk that has no
choices and carries `usage` for the whole request.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python streaming.py
"""
import os

from openai import OpenAI

MODEL = "GLM-5.3-Flash"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

stream = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "Count from 1 to 10, one number per line."}],
    reasoning_effort="none",
    max_tokens=512,
    stream=True,
    stream_options={"include_usage": True},
)

usage = None
for chunk in stream:
    if chunk.usage:
        usage = chunk.usage
    for choice in chunk.choices:
        if choice.delta.content:
            print(choice.delta.content, end="", flush=True)

print()
if usage:
    print("tokens: %d in, %d out" % (usage.prompt_tokens, usage.completion_tokens))
