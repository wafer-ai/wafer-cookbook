"""Tool calling (function calling) on Wafer: the whole loop.

The model asks for a tool, this script runs it and sends the result back, and the model
answers. A model can ask for several tools in one turn; results are matched to calls by id.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python tool_calling.py
"""
import json
import os

from openai import OpenAI

MODEL = "Kimi-K3.1-Pro"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather for a city.",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "City name, for example Paris"}},
            "required": ["city"],
        },
    },
}]


def get_weather(city):
    """A stand-in for a real lookup."""
    return {"city": city, "temperature_c": {"Paris": 18, "Tokyo": 24}.get(city, 20), "conditions": "sunny"}


def run_tool(name, arguments):
    try:
        args = json.loads(arguments)   # arguments arrive as a JSON string: check them before use
    except ValueError:
        return {"error": "arguments were not valid JSON"}
    if name == "get_weather" and isinstance(args.get("city"), str):
        return get_weather(args["city"])
    return {"error": "unknown tool or missing argument"}


messages = [{"role": "user", "content": "What is the weather in Paris and in Tokyo? Use the tool for each city."}]

for _ in range(6):   # a cap on turns, so a run cannot loop forever
    # reasoning_effort is left out on purpose: the model decides when to call a tool at its default effort.
    response = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS, max_tokens=2048)
    choice = response.choices[0]
    if not choice.message.tool_calls:
        print(choice.message.content)
        break
    messages.append({
        "role": "assistant",
        "content": choice.message.content or "",
        "tool_calls": [{"id": call.id, "type": "function",
                        "function": {"name": call.function.name, "arguments": call.function.arguments}}
                       for call in choice.message.tool_calls],
    })
    for call in choice.message.tool_calls:
        result = run_tool(call.function.name, call.function.arguments)
        print("tool call: %s(%s) -> %s" % (call.function.name, call.function.arguments, json.dumps(result)))
        messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})
else:
    raise SystemExit("the model was still calling tools after 6 turns")
