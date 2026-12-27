"""A retry loop of your own on Wafer, so every try is logged with its request ID.

The OpenAI SDK retries a `429` and a `5xx` by itself, but it does not show the request ID of a
try that failed. With `max_retries=0` the SDK makes one try per call and this loop does the
waiting: the `Retry-After` delay when the response carries one in seconds, otherwise a delay
that doubles. Other `4xx` errors are not retried.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python retry_loop.py
"""
import os
import time

import openai
from openai import OpenAI

MODEL = "GLM-5.3-Flash"
TRIES = 5

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"], max_retries=0)


def delay_before(attempt, response=None):
    """Seconds to wait before try number `attempt`: Retry-After when it is sent, else 1, 2, 4, 8."""
    try:
        return max(0.0, float(response.headers["retry-after"]))
    except (AttributeError, KeyError, ValueError):
        return min(30.0, 2.0 ** (attempt - 2))


def ask(messages):
    for attempt in range(1, TRIES + 1):
        try:
            response = client.chat.completions.with_raw_response.create(
                model=MODEL,
                messages=messages,
                reasoning_effort="none",
                max_tokens=128,
            )
        except openai.APIStatusError as error:           # the API answered with a 4xx or a 5xx
            print("try %d: status %d, request id %s" % (attempt, error.status_code, error.response.headers.get("x-request-id")))
            if error.status_code != 429 and error.status_code < 500:
                raise                                    # another 4xx: sending it again unchanged will not help
            failed = error.response
        except openai.APIConnectionError as error:       # no answer: a timeout or a dropped connection
            print("try %d: no response (%s)" % (attempt, type(error).__name__))
            failed = None
        else:
            print("try %d: status 200, request id %s" % (attempt, response.headers.get("x-request-id")))
            return response.parse()
        if attempt == TRIES:
            raise SystemExit("gave up after %d tries" % TRIES)
        delay = delay_before(attempt + 1, failed)
        print("waiting %.1f seconds" % delay)
        time.sleep(delay)


reply = ask([{"role": "user", "content": "Reply with one word: ready"}])
print(reply.choices[0].message.content)
