// Stream a reply from Wafer token by token, then read the usage for the whole request.
//
// With `stream_options: { include_usage: true }` the stream ends with one more chunk that has
// no choices and carries `usage`.
//
// Run:
//   npm install
//   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//   npx tsx streaming.ts
import OpenAI from "openai";

const MODEL = "GLM-5.3-Flash";

const client = new OpenAI({ baseURL: "https://pass.wafer.ai/v1", apiKey: process.env.WAFER_API_KEY });

const stream = await client.chat.completions.create({
  model: MODEL,
  messages: [{ role: "user", content: "Count from 1 to 10, one number per line." }],
  reasoning_effort: "none",
  max_tokens: 512,
  stream: true,
  stream_options: { include_usage: true },
});

let usage;
for await (const chunk of stream) {
  if (chunk.usage) usage = chunk.usage;
  for (const choice of chunk.choices) {
    if (choice.delta.content) process.stdout.write(choice.delta.content);
  }
}

console.log();
if (usage) console.log(`tokens: ${usage.prompt_tokens} in, ${usage.completion_tokens} out`);
