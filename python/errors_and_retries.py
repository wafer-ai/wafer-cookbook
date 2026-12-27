"""Errors and retries on Wafer.

- Retry a `429`, and any `5xx`, after the `Retry-After` delay. The OpenAI SDK does this by
  itself; `max_retries` sets how many times.
- Do not retry other `4xx` errors unchanged. Branch on `error.code`, never on the message text.
- Log the request ID (the `x-request-id` response header) and send it to support@wafer.ai
  when you ask about a request.

This script asks for a model that does not exist, to show the error fields. A request that is
rejected before it runs is not charged.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python errors_and_retries.py
"""
import os

import openai
from openai import OpenAI

MODEL = "GLM-5.3"

client = OpenAI(
    base_url="https://pass.wafer.ai/v1",
    api_key=os.environ["WAFER_API_KEY"],
    max_retries=5,    # 429 and 5xx responses are retried with backoff, after Retry-After when it is sent
    timeout=900,      # a long reply without streaming can take minutes: stream it, or allow the time
)


def ask(model):
    try:
        response = client.chat.completions.with_raw_response.create(
            model=model,
            messages=[{"role": "user", "content": "Reply with one word: ready"}],
            reasoning_effort="none",
            max_tokens=128,
        )
    except openai.RateLimitError as error:           # still 429 after every retry
        print("busy, try again later. request id:", error.response.headers.get("x-request-id"))
    except openai.APIStatusError as error:           # any other 4xx or 5xx
        body = error.body if isinstance(error.body, dict) else {}
        print("status %d, code %s, request id %s" % (error.status_code, body.get("code"), error.response.headers.get("x-request-id")))
        if body.get("code") == "insufficient_credits":
            print("add credits at https://app.wafer.ai, then send the request again")
    except openai.APIConnectionError as error:       # the request never reached Wafer
        print("connection problem:", error)
    else:
        print("ok: %s (request id %s)" % (response.parse().choices[0].message.content, response.headers.get("x-request-id")))


ask(MODEL)
ask("a-model-that-does-not-exist")
