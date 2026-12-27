"""Wafer with Strands Agents: an agent that calls a tool.

`OpenAIModel` is Strands' model class for OpenAI-compatible APIs, so it needs only Wafer's
base URL, the key, and a model ID.

Run:
    pip install 'strands-agents[openai]'
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python strands_agent.py
"""
import os

from strands import Agent, tool
from strands.models.openai import OpenAIModel

MODEL = "Kimi-K3.1-Pro"


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


model = OpenAIModel(
    client_args={"api_key": os.environ["WAFER_API_KEY"], "base_url": "https://pass.wafer.ai/v1"},
    model_id=MODEL,
    # This model reasons before it answers unless told not to. "none" asks for the answer
    # straight away. Leave it out to use the model's default.
    params={"reasoning_effort": "none"},
)

agent = Agent(
    model=model,
    tools=[get_weather],
    system_prompt="Use the tool to look up the weather, then answer in one sentence.",
    callback_handler=None,
)

result = agent("What is the weather in Paris?")
print(str(result).strip())
