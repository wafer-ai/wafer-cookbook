// First request to Wafer with the OpenAI SDK for TypeScript.
//
// Wafer serves open-weight models behind an OpenAI-compatible API, so the only changes from
// an OpenAI integration are the base URL, the key, and the model ID.
//
// Run:
//   npm install
//   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//   npx tsx quickstart.ts
import OpenAI from "openai";

const MODEL = "GLM-5.3";

const client = new OpenAI({ baseURL: "https://pass.wafer.ai/v1", apiKey: process.env.WAFER_API_KEY });

const response = await client.chat.completions.create({
  model: MODEL,
  messages: [{ role: "user", content: "Reply with one word: ready" }],
  // Some models reason before they answer, and reasoning tokens count toward max_tokens.
  // "none" asks for the answer straight away. Leave it out to use the model's default.
  reasoning_effort: "none",
  max_tokens: 128,
});

console.log(response.choices[0].message.content);
console.log(`tokens: ${response.usage?.prompt_tokens} in, ${response.usage?.completion_tokens} out`);
