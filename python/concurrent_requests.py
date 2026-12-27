"""Many requests at once on Wafer: a batch job with a cap on how many run together.

For classification, extraction, and other jobs with thousands of small requests. The cap keeps
the job steady, and the SDK retries a `429` after the `Retry-After` delay the response gives.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python concurrent_requests.py
"""
import asyncio
import os

from openai import AsyncOpenAI

MODEL = "DeepSeek-V4.1-Flash"
AT_ONCE = 8

client = AsyncOpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"], max_retries=5)

REVIEWS = [
    "Arrived two days early and works perfectly.",
    "The box was crushed and the screen is cracked.",
    "It does the job. Nothing special.",
    "Support never answered my three emails.",
    "Best purchase I have made this year.",
    "Stopped charging after a week.",
    "Setup took five minutes and it has been solid since.",
    "The color is not what the photos show.",
    "Does what it says, at a fair price.",
    "I returned it the same day.",
    "My kids use it every day and it still looks new.",
    "The app crashes whenever I open settings.",
]


async def classify(review, limit):
    async with limit:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Classify the review. Reply with one word: positive, negative, or neutral."},
                {"role": "user", "content": review},
            ],
            reasoning_effort="none",
            max_tokens=64,
        )
    return (response.choices[0].message.content or "").strip().lower(), response.usage


async def main():
    limit = asyncio.Semaphore(AT_ONCE)
    results = await asyncio.gather(*(classify(review, limit) for review in REVIEWS))
    for review, (label, _) in zip(REVIEWS, results):
        print("%-8s %s" % (label, review))
    print("%d requests, %d tokens in, %d tokens out" % (
        len(results), sum(u.prompt_tokens for _, u in results), sum(u.completion_tokens for _, u in results)))


asyncio.run(main())
