"""Wafer with Instructor: a Pydantic model filled from text.

Instructor wraps the OpenAI client. It sends the Pydantic model as a tool definition, asks
for a call to it, and returns the arguments as a validated instance of the model.

Run:
    pip install instructor
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python instructor_extract.py
"""
import os

import instructor
from openai import OpenAI
from pydantic import BaseModel

MODEL = "DeepSeek-V4.1-Flash"

client = instructor.from_openai(OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"]))


class LineItem(BaseModel):
    description: str
    quantity: int


class Invoice(BaseModel):
    company: str
    amount_usd: float
    due_date: str
    line_items: list[LineItem]


INVOICE = """Invoice from Northwind Traders. 3 crates of green tea and 12 ceramic mugs.
Total due: $482.50 by March 14, 2027."""

invoice = client.chat.completions.create(
    model=MODEL,
    response_model=Invoice,
    messages=[
        {"role": "system", "content": "Extract the invoice fields. Write dates as YYYY-MM-DD."},
        {"role": "user", "content": INVOICE},
    ],
    max_tokens=1024,
)

print(invoice.model_dump_json(indent=2))
print("company: %s, amount: %.2f, items: %d" % (invoice.company, invoice.amount_usd, len(invoice.line_items)))
