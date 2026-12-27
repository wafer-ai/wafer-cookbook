// Wafer with Mastra: an agent that calls a tool.
//
// Mastra takes an OpenAI-compatible API as a model object: an `id` of the form
// `provider/model`, the API's `url` and an `apiKey`. So it needs only Wafer's base URL, the
// key, and a model ID.
//
// Run:
//   npm install
//   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//   npx tsx mastra-agent.ts
import { Agent } from "@mastra/core/agent";
import { createTool } from "@mastra/core/tools";
import { z } from "zod";

const MODEL = "GLM-5.3-Flash";

const getWeather = createTool({
  id: "get_weather",
  description: "Get the current weather for a city.",
  inputSchema: z.object({ city: z.string().describe("City name, for example Paris") }),
  execute: async ({ city }) => ({ city, temperature_c: 18, conditions: "sunny" }),
});

const agent = new Agent({
  id: "weather",
  name: "weather",
  instructions: "Use the tool to look up the weather, then answer in one sentence.",
  model: { id: `wafer/${MODEL}`, url: "https://pass.wafer.ai/v1", apiKey: process.env.WAFER_API_KEY },
  tools: { getWeather },
});

const result = await agent.generate("What is the weather in Paris?");
console.log(result.text);
console.log(`steps: ${result.steps.length}, tokens: ${result.usage.inputTokens} in, ${result.usage.outputTokens} out`);
