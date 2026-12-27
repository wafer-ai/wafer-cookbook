"""Wafer with LlamaIndex.

`OpenAILike` is LlamaIndex's client for OpenAI-compatible APIs. It cannot look up a model it
does not know, so give it the context window from https://pass.wafer.ai/v1/models.

Run:
    pip install llama-index-llms-openai-like
    export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
    python llamaindex_chat.py
"""
import os

from llama_index.core.llms import ChatMessage
from llama_index.llms.openai_like import OpenAILike

MODEL = "DeepSeek-V4.1-Flash"

llm = OpenAILike(
    model=MODEL,
    api_base="https://pass.wafer.ai/v1",
    api_key=os.environ["WAFER_API_KEY"],
    is_chat_model=True,
    is_function_calling_model=True,
    context_window=1048576,
    max_tokens=1024,
)

reply = llm.chat([
    ChatMessage(role="system", content="Answer in one short sentence."),
    ChatMessage(role="user", content="What is retrieval-augmented generation?"),
])
print(reply.message.content)
