"""Wafer with CrewAI: a crew of one agent with a tool.

CrewAI's `LLM` reaches an OpenAI-compatible API when the model name starts with `openai/` and
`base_url` is the API's base URL, so it needs only Wafer's base URL, the key, and a model ID.

CrewAI needs an earlier major version of the OpenAI SDK than the other examples here, so
install it in an environment of its own.

Run:
    pip install -r requirements-crewai.txt
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python crewai_crew.py
"""
import os

from crewai import LLM, Agent, Crew, Task
from crewai.tools import tool

MODEL = "GLM-5.3"

llm = LLM(
    model="openai/" + MODEL,
    base_url="https://pass.wafer.ai/v1",
    api_key=os.environ["WAFER_API_KEY"],
    max_tokens=1024,
)


@tool("get_weather")
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


forecaster = Agent(
    role="Weather desk",
    goal="Answer weather questions from the tool's result",
    backstory="You report the weather in one plain sentence.",
    llm=llm,
    tools=[get_weather],
)
task = Task(description="What is the weather in Paris?", expected_output="One sentence.", agent=forecaster)

result = Crew(agents=[forecaster], tasks=[task]).kickoff()
print(result.raw)
