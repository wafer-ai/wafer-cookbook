# Wafer Cookbook

Runnable examples for [Wafer](https://www.wafer.ai), an inference API for open-weight models such as GLM, Kimi, DeepSeek and Qwen.

Wafer speaks the OpenAI and Anthropic API formats. Code written for either SDK runs on Wafer after three changes: the base URL, the API key, and the model ID.

## Connect

- **OpenAI-compatible base URL:** `https://pass.wafer.ai/v1` (Chat Completions and Responses)
- **Anthropic-compatible base URL:** `https://pass.wafer.ai` (Messages; the SDK adds `/v1/messages`)
- **API key:** create one at [app.wafer.ai](https://app.wafer.ai) and keep it in the `WAFER_API_KEY` environment variable
- **Model IDs:** [pass.wafer.ai/v1/models](https://pass.wafer.ai/v1/models) lists them with their limits, features and prices. The list is public and needs no key.

## First request

```python
import os
from openai import OpenAI

client = OpenAI(base_url="https://pass.wafer.ai/v1", api_key=os.environ["WAFER_API_KEY"])

response = client.chat.completions.create(
    model="GLM-5.3",
    messages=[{"role": "user", "content": "Reply with one word: ready"}],
    reasoning_effort="none",
    max_tokens=128,
)
print(response.choices[0].message.content)
```

```bash
curl -sS "https://pass.wafer.ai/v1/chat/completions" \
  -H "Authorization: Bearer $WAFER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "GLM-5.3", "messages": [{"role": "user", "content": "Reply with one word: ready"}], "max_tokens": 128, "reasoning_effort": "none"}'
```

## Examples

Every file runs as it is. Each one names its model on a single `MODEL` line, so another model ID from the list can be swapped in.

### Python, with the OpenAI and Anthropic SDKs

- `python/quickstart.py`: a first request
- `python/streaming.py`: stream a reply, then read the usage for the whole request
- `python/tool_calling.py`: the whole tool-calling loop, with several calls in one turn
- `python/structured_output.py`: a reply that follows a JSON Schema
- `python/tools_then_structured_output.py`: tool calls first, then a reply that follows a JSON Schema
- `python/reasoning.py`: set the reasoning effort, read the reasoning, count its tokens
- `python/prompt_caching.py`: automatic prompt caching, and what it saves on each request
- `python/agent_loop_caching.py`: prompt caching across the steps of a tool-calling agent loop, ending with the answer as JSON
- `python/vision.py`: send an image to a model that takes one
- `python/concurrent_requests.py`: a batch job with a cap on how many requests run together
- `python/errors_and_retries.py`: which errors to retry, and where the request ID is
- `python/retry_loop.py`: a retry loop of your own that logs the request ID of every try
- `python/list_models.py`: every model with its limits, features and prices (no key, no packages)
- `python/anthropic_sdk.py`: the Messages API through the Anthropic SDK
- `python/responses_api.py`: the Responses API, with a second turn

### Frameworks

- `frameworks/langchain_chat.py`: LangChain `ChatOpenAI`, with a tool call
- `frameworks/llamaindex_chat.py`: LlamaIndex `OpenAILike`
- `frameworks/pydantic_ai_agent.py`: a Pydantic AI agent with a tool and a typed result
- `frameworks/openai_agents_sdk.py`: an OpenAI Agents SDK agent that calls a tool
- `frameworks/dspy_signature.py`: a DSPy signature with typed output fields
- `frameworks/instructor_extract.py`: Instructor, a Pydantic model filled from text
- `frameworks/langgraph_agent.py`: a LangGraph graph that loops between the model and a tool
- `frameworks/smolagents_agent.py`: a smolagents `ToolCallingAgent`
- `frameworks/haystack_agent.py`: a Haystack `Agent` with a tool
- `frameworks/ag2_agent.py`: an AG2 agent that calls a tool
- `frameworks/agno_agent.py`: an Agno agent that calls a tool
- `frameworks/strands_agent.py`: a Strands agent that calls a tool
- `frameworks/crewai_crew.py`: a CrewAI crew of one agent with a tool

### TypeScript

- `typescript/quickstart.ts`: a first request with the OpenAI SDK
- `typescript/streaming.ts`: stream a reply, then read the usage
- `typescript/fetch-streaming.ts`: stream a reply with plain `fetch`, no SDK
- `typescript/tool-calling.ts`: the whole tool-calling loop
- `typescript/structured-output.ts`: a reply that follows a Zod schema
- `typescript/vercel-ai-sdk.ts`: the Vercel AI SDK, text and a tool call
- `typescript/mastra-agent.ts`: a Mastra agent that calls a tool

### curl

- `curl/quickstart.sh`: a first request
- `curl/streaming.sh`: a streamed reply as server-sent events
- `curl/messages.sh`: the Anthropic-compatible Messages API
- `curl/list-models.sh`: model IDs, and which ones take tools or images (no key)

### Ruby

- `ruby/quickstart.rb`: a first request with the standard library, no gem
- `ruby/streaming.rb`: a streamed reply read as server-sent events, then the usage

### Go

- `go/quickstart.go`: a first request with the standard library, no module
- `go/streaming.go`: a streamed reply read as server-sent events, then the usage

### Coding agents on Wafer models

- `coding-agents/claude-code.sh`: the environment variables that run Claude Code on Wafer models
- `coding-agents/codex-wafer.config.toml`: a Codex profile for Wafer
- `coding-agents/opencode.sh`: OpenCode, where Wafer is already in the provider catalog
- `coding-agents/aider.sh`: Aider, through its OpenAI-compatible settings
- `coding-agents/qwen-code.sh`: the environment variables that run Qwen Code on Wafer models

### Guides

- `guides/strands-agents.md`: Wafer with Strands Agents, in Python and TypeScript

## Run them

```bash
export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"

# Python
pip install -r python/requirements.txt
python python/quickstart.py

# Frameworks
pip install -r frameworks/requirements.txt
python frameworks/langchain_chat.py

# CrewAI, in an environment of its own
pip install -r frameworks/requirements-crewai.txt
python frameworks/crewai_crew.py

# TypeScript (Node 22 or later)
cd typescript && npm install && npx tsx quickstart.ts

# curl
bash curl/quickstart.sh

# Ruby (standard library only)
ruby ruby/quickstart.rb

# Go (standard library only)
go run go/quickstart.go
```

## For coding agents

[AGENTS.md](AGENTS.md) holds the connection facts, which file to copy for which task, and the things that differ from what an agent may assume. Wafer's docs are also readable without a browser:

- Docs index: [docs.wafer.ai/llms.txt](https://docs.wafer.ai/llms.txt), and any docs page as Markdown by adding `.md` to its address
- Docs MCP server: `https://docs.wafer.ai/mcp`
- Agent skill: [docs.wafer.ai/skill.md](https://docs.wafer.ai/skill.md)

## How these are checked

- Every example was run against the live API on December 27, 2026, with the package versions in `python/requirements.txt`, `frameworks/requirements.txt`, `frameworks/requirements-crewai.txt` and `typescript/package.json`. The Ruby examples use only the standard library and were run with Ruby 2.6. The Go examples use only the standard library and were run with Go 1.27. `tests/test_live.py` runs them all again with a key.
- The coding-agent files were run the same day: Claude Code, Codex 0.180.0 and OpenCode 1.18.10 each answered on a Wafer model, and Aider 0.86.2 and Qwen Code 0.32.0 each wrote the file they were asked for.
- `tests/test_static.py` needs no key. It runs on every push and once a week, and fails when an example names a model ID that Wafer no longer lists.

## Links

- Docs: [docs.wafer.ai](https://docs.wafer.ai/serverless)
- Prices: [wafer.ai/pricing](https://www.wafer.ai/pricing)
- Measured comparisons with other providers: [wafer.ai/compare](https://www.wafer.ai/compare)
- Help: support@wafer.ai, with the request ID from the `x-request-id` response header

## License

MIT. See [LICENSE](LICENSE).
