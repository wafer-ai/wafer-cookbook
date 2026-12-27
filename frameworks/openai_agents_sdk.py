"""Wafer with the OpenAI Agents SDK: an agent that calls a tool.

The Agents SDK runs on any Chat Completions API when it is given a client for it. Tracing is
switched off because it uploads to OpenAI and would need an OpenAI key.

Run:
    pip install openai-agents
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python openai_agents_sdk.py
"""
import os

from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool, set_tracing_disabled
from openai import AsyncOpenAI

MODEL = "GLM-5.3-Flash"

set_tracing_disabled(True)
client = AsyncOpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])


@function_tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


agent = Agent(
    name="Assistant",
    instructions="Use the tool to look up the weather, then answer in one sentence.",
    model=OpenAIChatCompletionsModel(model=MODEL, openai_client=client),
    tools=[get_weather],
)

result = Runner.run_sync(agent, "What is the weather in Paris?")
print(result.final_output)
