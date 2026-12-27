"""Wafer with Agno: an agent that calls a tool.

`OpenAILike` is Agno's model class for OpenAI-compatible APIs, so it needs only Wafer's base
URL, the key, and a model ID.

Run:
    pip install agno openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python agno_agent.py
"""
import os

from agno.agent import Agent
from agno.models.openai.like import OpenAILike

MODEL = "Kimi-K3.1-Pro"


def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


agent = Agent(
    model=OpenAILike(id=MODEL, base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"]),
    tools=[get_weather],
    instructions="Use the tool to look up the weather, then answer in one sentence.",
)

run = agent.run("What is the weather in Paris?")
print(run.content)
