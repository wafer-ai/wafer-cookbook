"""Wafer with LangChain: a chat model and one tool call.

`ChatOpenAI` talks to any OpenAI-compatible API, so it needs only Wafer's base URL, the key,
and a model ID.

Run:
    pip install langchain-openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python langchain_chat.py
"""
import os

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

MODEL = "GLM-5.3-Flash"

llm = ChatOpenAI(
    model=MODEL,
    base_url="https://pass.wafer.ai/v1",
    api_key=os.environ["WAFER_API_KEY"],
    max_tokens=1024,
)

print(llm.invoke("Reply with one word: ready").content)


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


reply = llm.bind_tools([get_weather]).invoke("What is the weather in Paris? Use the tool.")
for call in reply.tool_calls:
    print("tool call: %s(%s) -> %s" % (call["name"], call["args"], get_weather.invoke(call["args"])))
