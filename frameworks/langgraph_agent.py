"""Wafer with LangGraph: a graph that loops between the model and a tool.

The model node calls Wafer through `ChatOpenAI`. When the reply asks for a tool, the graph
runs it and goes back to the model, until the model answers in text.

Run:
    pip install langgraph langchain-openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python langgraph_agent.py
"""
import os

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

MODEL = "GLM-5.3-Flash"


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


llm = ChatOpenAI(
    model=MODEL,
    base_url="https://pass.wafer.ai/v1",
    api_key=os.environ["WAFER_API_KEY"],
    max_tokens=1024,
).bind_tools([get_weather])


def call_model(state: MessagesState):
    return {"messages": [llm.invoke(state["messages"])]}


graph = StateGraph(MessagesState)
graph.add_node("model", call_model)
graph.add_node("tools", ToolNode([get_weather]))
graph.add_edge(START, "model")
graph.add_conditional_edges("model", tools_condition)
graph.add_edge("tools", "model")
app = graph.compile()

result = app.invoke({"messages": [("user", "What is the weather in Paris? Use the tool, then answer in one sentence.")]})

results = {message.tool_call_id: message.content for message in result["messages"] if message.type == "tool"}
for message in result["messages"]:
    for call in getattr(message, "tool_calls", []):
        print("tool call: %s(%s) -> %s" % (call["name"], call["args"], results[call["id"]]))
print(result["messages"][-1].content)
