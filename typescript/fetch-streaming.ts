// Stream a reply from Wafer with plain `fetch`: no SDK and no packages.
//
// The response body is server-sent events. Each event is a `data:` line with a
// chat.completion.chunk object, and the stream ends with `data: [DONE]`. A piece of the body
// can end in the middle of a line, so the unfinished part is kept for the next piece.
//
// Run:
//   npm install
//   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//   npx tsx fetch-streaming.ts
const MODEL = "GLM-5.3-Flash";

const response = await fetch("https://pass.wafer.ai/v1/chat/completions", {
  method: "POST",
  headers: { Authorization: `Bearer ${process.env.WAFER_API_KEY}`, "Content-Type": "application/json" },
  body: JSON.stringify({
    model: MODEL,
    messages: [{ role: "user", content: "Count from 1 to 10, one number per line." }],
    reasoning_effort: "none",
    max_tokens: 512,
    stream: true,
    stream_options: { include_usage: true },
  }),
});

const requestId = response.headers.get("x-request-id");
if (!response.ok || !response.body) {
  throw new Error(`status ${response.status}, request id ${requestId}: ${await response.text()}`);
}

let usage: { prompt_tokens: number; completion_tokens: number } | undefined;
let unfinished = "";
const decoder = new TextDecoder();

for await (const piece of response.body) {
  const lines = (unfinished + decoder.decode(piece, { stream: true })).split("\n");
  unfinished = lines.pop() ?? "";
  for (const line of lines) {
    if (!line.startsWith("data:")) continue;
    const data = line.slice(5).trim();
    if (data === "[DONE]") continue;
    const chunk = JSON.parse(data);
    if (chunk.usage) usage = chunk.usage;
    for (const choice of chunk.choices ?? []) {
      if (choice.delta?.content) process.stdout.write(choice.delta.content);
    }
  }
}

console.log();
console.log(`request id: ${requestId}`);
if (usage) console.log(`tokens: ${usage.prompt_tokens} in, ${usage.completion_tokens} out`);
