"""Structured output on Wafer: a reply that follows a JSON Schema.

`response_format` with a JSON Schema constrains the reply to that schema. The JSON comes
back as a string in `message.content`, so parse it. Keywords that cannot be applied while
the reply is generated (`format`, `multipleOf`, `uniqueItems`, `not`, `if`/`then`/`else`)
are dropped, so validate the parsed value if you rely on one of them.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python structured_output.py
"""
import json
import os

from openai import OpenAI

MODEL = "DeepSeek-V4.1-Flash"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

SCHEMA = {
    "type": "object",
    "properties": {
        "company": {"type": "string"},
        "amount_usd": {"type": "number"},
        "due_date": {"type": "string", "description": "YYYY-MM-DD"},
        "line_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"description": {"type": "string"}, "quantity": {"type": "integer"}},
                "required": ["description", "quantity"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["company", "amount_usd", "due_date", "line_items"],
    "additionalProperties": False,
}

INVOICE = """Invoice from Northwind Traders. 3 crates of green tea and 12 ceramic mugs.
Total due: $482.50 by March 14, 2027."""

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "Extract the invoice fields. Write dates as YYYY-MM-DD."},
        {"role": "user", "content": INVOICE},
    ],
    response_format={"type": "json_schema", "json_schema": {"name": "invoice", "strict": True, "schema": SCHEMA}},
    max_tokens=1024,
)

if response.choices[0].finish_reason == "length":
    raise SystemExit("the reply was cut off by max_tokens: raise it and send the request again")

invoice = json.loads(response.choices[0].message.content)
print(json.dumps(invoice, indent=2))
print("company: %s, amount: %.2f, items: %d" % (invoice["company"], invoice["amount_usd"], len(invoice["line_items"])))
