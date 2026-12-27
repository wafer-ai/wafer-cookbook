"""Wafer with Pydantic AI: an agent with a tool and a typed result.

Run:
    pip install "pydantic-ai-slim[openai]"
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python pydantic_ai_agent.py
"""
import os

from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai_compatible import OpenAICompatibleProvider

MODEL = "Kimi-K3.1-Pro"

model = OpenAIChatModel(
    MODEL,
    provider=OpenAICompatibleProvider("wafer", base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"]),
)


class Forecast(BaseModel):
    city: str
    temperature_c: int
    advice: str


agent = Agent(model, output_type=Forecast, instructions="Look up the weather with the tool, then give one line of advice.")


@agent.tool_plain
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


result = agent.run_sync("Should I take a jacket for a walk in Paris today?")
print(result.output)
