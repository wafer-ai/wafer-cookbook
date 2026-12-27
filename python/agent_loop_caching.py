"""Prompt caching in an agent loop on Wafer: each step reuses what earlier steps sent.

An agent sends its system prompt, its tool definitions and the conversation so far on every
step. All of that sits at the start of the prompt and only grows at the end, so most of each
step's prompt is text an earlier step already sent, and Wafer can serve it from the cache.
Tool definitions count: they are part of the prompt. There is nothing to send to turn this
on. A hit is likely, not certain, so this prints what each step reports in
`usage.prompt_tokens_details.cached_tokens`.

The first line printed is the size of the first request without the tool list. The cached
count of a step is larger than that, which shows the tool list itself came from the cache.
When nothing has been sent yet there is nothing to reuse, so the first step of a first run
reports 0.

To keep the hits coming, do not change the system prompt or the order of the tools between
steps, and add new messages at the end.

The last request asks for the answer as JSON with `response_format`. The tools stay on it, so
it starts with the same tokens as the steps before it and can read them from the cache. With
`response_format` set, the reply is the JSON and not another tool call.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python agent_loop_caching.py
"""
import json
import os

from openai import OpenAI

MODEL = "GLM-5.3-Flash"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

SYSTEM = ("You are a support agent for a shop. Use the lookup tools to find facts; never guess one. "
          "Look up one record at a time. When you have the answer, give it in one sentence.")

# Stand-ins for a real system of record.
RECORDS = {
    "order": {"A-1042": {"status": "shipped", "shipment": "S-88", "customer": "U-7"}},
    "shipment": {"S-88": {"carrier": "C-3", "last_seen": "Lyon", "state": "in transit"}},
    "carrier": {"C-3": {"name": "Northline", "phone": "+33 4 55 01 02 03"}},
}
KINDS = ("order", "shipment", "carrier", "customer", "invoice", "refund", "warehouse", "product", "coupon",
         "subscription", "ticket", "address")

# One lookup tool per kind of record, each with the fields a real one would describe.
TOOLS = [{
    "type": "function",
    "function": {
        "name": "lookup_" + kind,
        "description": "Look up one %s by its identifier. Returns its fields, or an error if there is no such %s." % (kind, kind),
        "parameters": {
            "type": "object",
            "properties": {"identifier": {"type": "string", "description": "The identifier of the %s." % kind}},
            "required": ["identifier"],
        },
    },
} for kind in KINDS]


def run_tool(name, arguments):
    try:
        args = json.loads(arguments)   # arguments arrive as a JSON string: check them before use
    except ValueError:
        return {"error": "arguments were not valid JSON"}
    kind = name[len("lookup_"):] if name.startswith("lookup_") else ""
    record = RECORDS.get(kind, {}).get(args.get("identifier")) if isinstance(args, dict) else None
    return record or {"error": "no such record"}


messages = [
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": "Order A-1042 has not arrived. Which carrier has it, and where was it last seen?"},
]
steps = prompt_total = cached_total = 0

# The same first request without the tools, to show how much of the prompt the tool list is.
# A cached count above this number can only come from the tool list.
bare = client.chat.completions.create(model=MODEL, messages=messages, reasoning_effort="none", max_tokens=1)
print("without the tool list the first request is %d prompt tokens" % bare.usage.prompt_tokens)

for _ in range(8):   # a cap on steps, so a run cannot loop forever
    # reasoning_effort is left out on purpose: the model decides when to call a tool at its default effort.
    response = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS, max_tokens=2048)
    usage = response.usage
    cached = usage.prompt_tokens_details.cached_tokens if usage.prompt_tokens_details else 0
    steps, prompt_total, cached_total = steps + 1, prompt_total + usage.prompt_tokens, cached_total + cached
    print("step %d: %d prompt tokens, %d from the cache" % (steps, usage.prompt_tokens, cached))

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
    raise SystemExit("the model was still calling tools after 8 steps")

print("%d steps, %d prompt tokens, %d from the cache" % (steps, prompt_total, cached_total))

# The answer again, as JSON. `messages` ends at the last tool result: the sentence printed above was never added.
# The tools are kept so this request starts with the same tokens as the steps above.
ANSWER = {"type": "object", "properties": {"carrier_name": {"type": "string"}, "last_seen_city": {"type": "string"}},
          "required": ["carrier_name", "last_seen_city"], "additionalProperties": False}
final = client.chat.completions.create(
    model=MODEL, messages=messages, tools=TOOLS, max_tokens=2048,
    response_format={"type": "json_schema", "json_schema": {"name": "answer", "strict": True, "schema": ANSWER}})
usage = final.usage
cached = usage.prompt_tokens_details.cached_tokens if usage.prompt_tokens_details else 0
print("as JSON: %d prompt tokens, %d from the cache" % (usage.prompt_tokens, cached))
answer = json.loads(final.choices[0].message.content)
print("carrier: %s | last seen: %s" % (answer["carrier_name"], answer["last_seen_city"]))
