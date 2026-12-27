"""Wafer with AG2: an agent that calls a tool.

`OpenAICompletionsConfig` sends Chat Completions requests to any OpenAI-compatible API, so it
needs only Wafer's base URL, the key, and a model ID.

Run:
    pip install "ag2[openai]"
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python ag2_agent.py
"""
import asyncio
import os

from ag2 import Agent
from ag2.config import OpenAICompletionsConfig

MODEL = "GLM-5.3-Flash"

config = OpenAICompletionsConfig(
    model=MODEL,
    base_url="https://pass.wafer.ai/v1",
    api_key=os.environ["WAFER_API_KEY"],
    max_tokens=1024,
)


def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


agent = Agent(
    "assistant",
    "Use the tool to look up the weather, then answer in one sentence.",
    config=config,
    tools=[get_weather],
)


async def main():
    reply = await agent.ask("What is the weather in Paris?")
    print(reply.body)


asyncio.run(main())
