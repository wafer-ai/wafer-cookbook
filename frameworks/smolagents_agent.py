"""Wafer with smolagents: an agent that calls a tool.

`OpenAIServerModel` is smolagents' client for OpenAI-compatible APIs, so it needs only
Wafer's base URL, the key, and a model ID.

Run:
    pip install "smolagents[openai]"
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python smolagents_agent.py
"""
import os

from smolagents import OpenAIServerModel, ToolCallingAgent, tool

MODEL = "DeepSeek-V4.1-Flash"

model = OpenAIServerModel(
    model_id=MODEL,
    api_base="https://pass.wafer.ai/v1",
    api_key=os.environ["WAFER_API_KEY"],
    max_tokens=1024,
)


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city.

    Args:
        city: The name of the city.
    """
    return "18C and sunny in %s" % city


agent = ToolCallingAgent(tools=[get_weather], model=model, max_steps=4, verbosity_level=0)
print(agent.run("What is the weather in Paris? Answer in one sentence."))
