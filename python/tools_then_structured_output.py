"""Call tools, then return JSON that follows a schema: two steps, not one request.

A request that carries both `tools` and `response_format` with the default `tool_choice`
answers in JSON at once and does not call the tool. So this script works in two steps:

1. The tool loop, with `tools` and no `response_format`, until the model stops asking.
2. One more request with `response_format` and no `tools`. It sees what the tools
   returned and writes the final JSON.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python tools_then_structured_output.py
"""
import json
import os

from openai import OpenAI

MODEL = "Qwen4-35B-A3B"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

TOOLS = [{
    "type": "function",
    "function": {
        "name": "lookup_order",
        "description": "Look up the status of an order by its order number.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "Order number, for example A-1042"}},
            "required": ["order_id"],
        },
    },
}]

# The summary comes before the category, so the model has put the ticket in its own words before it picks a value.
SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "category": {"type": "string", "enum": ["delivery", "billing", "praise", "other"]},
        "urgent": {"type": "boolean"},
    },
    "required": ["summary", "category", "urgent"],
    "additionalProperties": False,
}

# The prompt describes the fields and names the categories: the schema shapes the reply, the prompt tells the model what goes in it.
SYSTEM = ("You triage support tickets. Look up any order number a ticket mentions before you answer. "
          "The answer is a one-sentence summary, a category (delivery, billing, praise or other) "
          "and whether the ticket is urgent.")

TICKETS = [
    "My order A-1042 was due Monday and still has not arrived. I need it by Thursday.",
    "Why is there a new 4.99 service fee on this month's invoice?",
]


def lookup_order(order_id):
    """A stand-in for a real lookup."""
    return {"order_id": order_id, "status": "held at the depot", "expected": "Wednesday"}


def run_tool(name, arguments):
    try:
        args = json.loads(arguments)   # arguments arrive as a JSON string: check them before use
    except ValueError:
        return {"error": "arguments were not valid JSON"}
    if name == "lookup_order" and isinstance(args.get("order_id"), str):
        return lookup_order(args["order_id"])
    return {"error": "unknown tool or missing argument"}


def triage(ticket):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": ticket},
    ]

    # Step 1: the tool loop. No response_format here, or the model would skip the tool.
    for _ in range(4):   # a cap on turns, so a run cannot loop forever
        response = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS, max_tokens=2048)
        calls = response.choices[0].message.tool_calls
        if not calls:
            break   # the model has what it needs; its plain-text answer is not used
        messages.append({
            "role": "assistant",
            "content": response.choices[0].message.content or "",
            "tool_calls": [{"id": call.id, "type": "function",
                            "function": {"name": call.function.name, "arguments": call.function.arguments}}
                           for call in calls],
        })
        for call in calls:
            result = run_tool(call.function.name, call.function.arguments)
            print("tool call: %s(%s) -> %s" % (call.function.name, call.function.arguments, json.dumps(result)))
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})

    # Step 2: the answer as JSON. No tools here, so the schema is what shapes the reply.
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        response_format={"type": "json_schema", "json_schema": {"name": "triage", "strict": True, "schema": SCHEMA}},
        max_tokens=2048,
    )
    return json.loads(response.choices[0].message.content)


for ticket in TICKETS:
    print(json.dumps(triage(ticket)))
