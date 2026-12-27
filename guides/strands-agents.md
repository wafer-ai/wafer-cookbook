# Wafer with Strands Agents

[Strands Agents](https://strandsagents.com) is an open-source SDK for building AI agents in Python and TypeScript. [Wafer](https://www.wafer.ai) is an inference API for open-weight models such as GLM, Kimi, DeepSeek and Qwen.

Strands reaches Wafer through its built-in OpenAI provider. There is no separate package to install: point the provider at `https://pass.wafer.ai/v1` and pass your Wafer key.

## Install

Python:

```bash
pip install 'strands-agents[openai]'
```

TypeScript:

```bash
npm install @strands-agents/sdk openai@6 zod
```

The TypeScript SDK asks for version 6 of the `openai` package.

## Get a key

Create a key at [app.wafer.ai](https://app.wafer.ai) and export it:

```bash
export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
```

## Run an agent

```python
import os

from strands import Agent
from strands.models.openai import OpenAIModel

model = OpenAIModel(
    client_args={"api_key": os.environ["WAFER_API_KEY"], "base_url": "https://pass.wafer.ai/v1"},
    model_id="DeepSeek-V4.1-Flash",
)

agent = Agent(model=model)
agent("Explain tool calling in one sentence.")
```

Any model ID from the list works here. With a model that reasons before it answers, such as `Kimi-K3.1-Pro`, the agent runs the same way and Strands logs a warning that it does not carry reasoning content into the next turn of a Chat Completions conversation.

## Tools

Strands tools work as usual. The model sees the tool, calls it, and answers with the result:

```python
from strands import Agent, tool


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return "18C and sunny in %s" % city


agent = Agent(model=model, tools=[get_weather])
agent("What is the weather in Paris?")
```

The complete file is [`frameworks/strands_agent.py`](../frameworks/strands_agent.py).

## Streaming

```python
import asyncio


async def main():
    agent = Agent(model=model, callback_handler=None)
    async for event in agent.stream_async("Count from 1 to 5, separated by commas."):
        if "data" in event:
            print(event["data"], end="", flush=True)


asyncio.run(main())
```

## TypeScript

```typescript
import { Agent, tool } from "@strands-agents/sdk";
import { OpenAIModel } from "@strands-agents/sdk/models/openai";
import { z } from "zod";

const getWeather = tool({
  name: "get_weather",
  description: "Get the current weather for a city.",
  inputSchema: z.object({ city: z.string().describe("City name, for example Paris") }),
  callback: (input) => `18C and sunny in ${input.city}`,
});

const model = new OpenAIModel({
  api: "chat",
  apiKey: process.env.WAFER_API_KEY,
  clientConfig: { baseURL: "https://pass.wafer.ai/v1" },
  modelId: "GLM-5.3-Flash",
});

const agent = new Agent({
  model,
  tools: [getWeather],
  systemPrompt: "Use the tool to look up the weather, then answer in one sentence.",
  printer: false,
});

const result = await agent.invoke("What is the weather in Paris?");
console.log(String(result).trim());
```

## Pick a model

Use any model ID from `GET https://pass.wafer.ai/v1/models`. The list is public and needs no key. Each entry gives the model's limits and features, including the reasoning efforts it accepts.

For other model settings, see the Strands [OpenAI provider guide](https://strandsagents.com/docs/user-guide/sdk/model-providers/openai/).

## Tested

Run against the live API on 2026-12-27:

- Python, `strands-agents` 1.71.0: the agent, the tool call and streaming above, on `DeepSeek-V4.1-Flash`. The tool call also ran on `Kimi-K3.1-Pro`, with the warning described above.
- TypeScript, `@strands-agents/sdk` 1.30.0 with `openai` 6.49.0: the tool call above, on `GLM-5.3-Flash`.

## Links

- Wafer documentation: https://docs.wafer.ai/serverless
- More Wafer examples: [the cookbook's README](../README.md)
- Strands Agents documentation: https://strandsagents.com/docs/
