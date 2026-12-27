# Guide for coding agents

This repository holds runnable examples for Wafer, an inference API for open-weight models. If you are wiring Wafer into a project, this file has what you need. The model list and the docs it points to are public and need no key. The examples need a key to run.

## Connection facts

- OpenAI-compatible base URL: `https://pass.wafer.ai/v1`. Chat Completions is at `/chat/completions`, Responses at `/responses`.
- Anthropic-compatible base URL: `https://pass.wafer.ai`. The Anthropic SDK and Claude Code add `/v1/messages`.
- API key: read it from the `WAFER_API_KEY` environment variable. Send it as `Authorization: Bearer $WAFER_API_KEY`, or as `x-api-key` from an Anthropic-format client. Never write a key into a file.
- Model IDs: `GET https://pass.wafer.ai/v1/models`. Public, no key. Read the ID from there instead of guessing it.
- A person creates the account and the key once, at https://app.wafer.ai. The account is prepaid, so it needs credits before a request runs. You cannot do this step; ask for the key if `WAFER_API_KEY` is not set.

## Which file to copy

Python:

- `python/quickstart.py` for a first request with the OpenAI SDK
- `python/streaming.py` for a streamed reply with usage
- `python/tool_calling.py` for tool calls (function calling), the full loop
- `python/structured_output.py` for JSON that follows a schema
- `python/tools_then_structured_output.py` for tool calls first, then JSON that follows a schema
- `python/reasoning.py` for reasoning effort and reasoning tokens
- `python/prompt_caching.py` for cached-input usage and cost
- `python/agent_loop_caching.py` for cached tokens across the steps of an agent loop with tools, ending with the answer as JSON
- `python/vision.py` for image input
- `python/concurrent_requests.py` for many requests at once
- `python/errors_and_retries.py` for error handling
- `python/retry_loop.py` for a retry loop of your own that logs each try
- `python/list_models.py` for model limits, features and prices
- `python/anthropic_sdk.py` for the Anthropic SDK
- `python/responses_api.py` for the Responses API

Frameworks:

- `frameworks/langchain_chat.py`, `frameworks/llamaindex_chat.py`, `frameworks/pydantic_ai_agent.py`, `frameworks/openai_agents_sdk.py`
- `frameworks/dspy_signature.py`, `frameworks/instructor_extract.py`
- `frameworks/langgraph_agent.py`, `frameworks/smolagents_agent.py`, `frameworks/haystack_agent.py`, `frameworks/ag2_agent.py`, `frameworks/agno_agent.py`, `frameworks/strands_agent.py`
- `frameworks/crewai_crew.py`, which installs from `frameworks/requirements-crewai.txt` in an environment of its own

TypeScript:

- `typescript/quickstart.ts`, `typescript/streaming.ts`, `typescript/fetch-streaming.ts`, `typescript/tool-calling.ts`, `typescript/structured-output.ts`, `typescript/vercel-ai-sdk.ts`, `typescript/mastra-agent.ts`

curl:

- `curl/quickstart.sh`, `curl/streaming.sh`, `curl/messages.sh`, `curl/list-models.sh`

Ruby, standard library only:

- `ruby/quickstart.rb`, `ruby/streaming.rb`

Go, standard library only:

- `go/quickstart.go`, `go/streaming.go`

Running a coding agent on Wafer models:

- `coding-agents/claude-code.sh`, `coding-agents/codex-wafer.config.toml`, `coding-agents/opencode.sh`, `coding-agents/aider.sh`, `coding-agents/qwen-code.sh`

Setup guides for one tool, with code that was run:

- `guides/strands-agents.md` (Strands Agents, Python and TypeScript)

## Choosing a model

- Every model in the list takes the same request shape. To use another one, change the `MODEL` line.
- Models differ in price, context window, image input and the reasoning efforts they accept. `python/list_models.py` prints all of that from the public list. Read it before you pick: the model in an example was chosen to show a feature, not for its price.
- Before you rely on a model for structured replies, run a few of your own inputs through it and check the values, not only that the JSON parses.

## What differs from what you may assume

- **Model names.** Only the IDs in the model list are served. Names such as `gpt-...` or `claude-...` return `404` with code `model_not_found`. IDs are not case-sensitive.
- **`max_tokens` covers reasoning.** Some models reason before they answer, and those tokens count toward `max_tokens` and bill as output. A small `max_tokens` can end with `finish_reason: "length"` and an empty answer. Send `"reasoning_effort": "none"` for a direct answer, or leave room.
- **Tool calls.** Leave `reasoning_effort` out of a request that should call a tool, whatever the model's default is. Arguments arrive as a JSON string: parse and check them.
- **Tools and a schema in one request.** With `tools` and `response_format` together and the default `tool_choice`, the model answers in JSON and does not call the tool (run on six models on December 27, 2026: 0 of 3 requests called the tool on each). Run the tool loop first, then ask for the JSON in a last request without `tools`: `python/tools_then_structured_output.py`. After a long loop the tools can stay on that last request instead: the reply is still the JSON, and the request starts with the same tokens as the steps before it, so it can read them from the cache (`python/agent_loop_caching.py`). `tool_choice: "required"` gets a tool call instead of the JSON. `tools_with_response_format: true` in the model list means the request is accepted, not that the tool is called.
- **Each model's features.** The model list gives, per model, the context window (`wafer.context_length`), the output limit (`wafer.max_output_tokens`), tools and image input (`wafer.capabilities`), the reasoning efforts it accepts and its default where one is listed (`wafer.capabilities.reasoning_effort`) and its price per million tokens (`wafer.pricing`). `wafer.capabilities.chat_completions`, `.responses` and `.messages` say what each API accepts for that model, for example `json_schema`, `json_object`, `streaming`, `tool_streaming` and `tools_with_response_format`. Check there before relying on a feature.
- **Usage on a stream.** Send `"stream_options": {"include_usage": true}` to get a final chunk that carries `usage`.
- **Prompt caching is automatic.** There is no `cache_control` to send. Cached tokens are reported in `usage.prompt_tokens_details.cached_tokens` and bill at the model's cache-read price. Keep the stable part of the prompt first.
- **Retries.** Retry a `429` and any `5xx` after the `Retry-After` delay, with a cap on attempts. When the response carries no `Retry-After`, wait with a delay that doubles. The OpenAI and Anthropic SDKs do this by default. Do not retry another `4xx` unchanged; branch on `error.code`. The docs' error page says a busy model answers `429` with `Retry-After` in seconds, and lists every code: https://docs.wafer.ai/serverless/errors.md
- **Request ID.** It is in the `x-request-id` response header. Log it. An SDK's built-in retries do not show the ID of a try that failed; to log each one, set `max_retries=0` and retry in your own loop: `python/retry_loop.py`.
- **Responses API.** It is stateless: `previous_response_id` is not available, so send the whole conversation in `input`.
- **Messages API usage.** `usage.input_tokens` counts every prompt token, cached ones included.

## Where to read more

- Docs index: https://docs.wafer.ai/llms.txt. Any docs page is Markdown at its address plus `.md`, for example https://docs.wafer.ai/serverless.md.
- Docs MCP server: `https://docs.wafer.ai/mcp`
- Agent skill: https://docs.wafer.ai/skill.md
- Price list as JSON: https://www.wafer.ai/pricing.json

## If you change this repository

- Each runnable example names its model once, on a `MODEL` line, and reads the key from `WAFER_API_KEY`.
- Add the new file to the lists in `README.md` and in this file. `python -m unittest tests.test_static` checks both, and checks that every model ID is one Wafer lists today. It needs no key.
- Run the example against the live API before you propose it: `WAFER_API_KEY=... python -m unittest tests.test_live` runs them all. The CrewAI example runs in an environment of its own; the top of `tests/test_live.py` says how.
- Write only what you ran. Do not state a price, a speed or a limit here; link to the page that holds it.
