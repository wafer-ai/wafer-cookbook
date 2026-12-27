// Wafer with the Vercel AI SDK: text, then a tool call.
//
// `@ai-sdk/openai-compatible` connects the AI SDK to any OpenAI-compatible API, so it needs
// only Wafer's base URL, the key, and a model ID.
//
// Run:
//   npm install
//   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//   npx tsx vercel-ai-sdk.ts
import { createOpenAICompatible } from "@ai-sdk/openai-compatible";
import { generateText, isStepCount, tool } from "ai";
import { z } from "zod";

const MODEL = "Kimi-K3.1-Pro";

const wafer = createOpenAICompatible({
  name: "wafer",
  baseURL: "https://pass.wafer.ai/v1",
  apiKey: process.env.WAFER_API_KEY,
});

const { text } = await generateText({
  model: wafer.chatModel(MODEL),
  prompt: "Reply with one word: ready",
  maxOutputTokens: 1024,
});
console.log(text);

const result = await generateText({
  model: wafer.chatModel(MODEL),
  prompt: "What is the weather in Paris? Use the tool, then answer in one sentence.",
  tools: {
    getWeather: tool({
      description: "Get the current weather for a city.",
      inputSchema: z.object({ city: z.string().describe("City name, for example Paris") }),
      execute: async ({ city }) => ({ city, temperature_c: 18, conditions: "sunny" }),
    }),
  },
  stopWhen: isStepCount(5),
  maxOutputTokens: 2048,
});
console.log(result.text);
console.log(`steps: ${result.steps.length}, tokens: ${result.totalUsage.inputTokens} in, ${result.totalUsage.outputTokens} out`);
