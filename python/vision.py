"""Image input on Wafer: send an image to a model that takes one.

Models whose card at https://pass.wafer.ai/v1/models has `wafer.capabilities.vision: true`
accept images as `image_url` parts. A base64 data URI is the dependable way to send one;
a public https:// URL also works when Wafer can fetch it.

This script draws its own small PNG so it runs with no image file.

Run:
    pip install openai
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python vision.py
"""
import base64
import os
import struct
import zlib

from openai import OpenAI

MODEL = "Qwen3.8-27B"

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])


def png(width, height, pixel):
    """A PNG of `width` x `height` pixels; `pixel(x, y)` gives each one as (red, green, blue)."""
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    rows = b"".join(b"\x00" + b"".join(bytes(pixel(x, y)) for x in range(width)) for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


# The left half is red and the right half is blue.
image = png(128, 128, lambda x, y: (220, 30, 30) if x < 64 else (30, 60, 220))
data_uri = "data:image/png;base64," + base64.b64encode(image).decode()

response = client.chat.completions.create(
    model=MODEL,
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "This image has two halves. Which color is on the left and which is on the right?"},
            {"type": "image_url", "image_url": {"url": data_uri}},
        ],
    }],
    reasoning_effort="none",
    max_tokens=512,
)

print(response.choices[0].message.content)
