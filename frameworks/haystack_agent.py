"""Wafer with Haystack: an agent with a tool.

`OpenAIChatGenerator` takes any OpenAI-compatible API through `api_base_url`, so it needs
only Wafer's base URL, the key, and a model ID.

Run:
    pip install haystack-ai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python haystack_agent.py
"""
from typing import Annotated

from haystack.components.agents import Agent
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.dataclasses import ChatMessage
from haystack.tools import tool
from haystack.utils import Secret

MODEL = "DeepSeek-V4.1-Flash"


@tool
def get_weather(city: Annotated[str, "The name of the city"]) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


llm = OpenAIChatGenerator(
    api_key=Secret.from_env_var("WAFER_API_KEY"),
    api_base_url="https://pass.wafer.ai/v1",
    model=MODEL,
    generation_kwargs={"max_tokens": 1024},
)

agent = Agent(
    chat_generator=llm,
    tools=[get_weather],
    system_prompt="Use the tool to look up the weather, then answer in one sentence.",
)
result = agent.run(messages=[ChatMessage.from_user("What is the weather in Paris?")])

results = {done.origin.id: done.result for message in result["messages"] for done in message.tool_call_results}
for message in result["messages"]:
    for call in message.tool_calls:
        print("tool call: %s(%s) -> %s" % (call.tool_name, call.arguments, results[call.id]))
print(result["last_message"].text)
