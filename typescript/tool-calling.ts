// Tool calling (function calling) on Wafer: the whole loop.
//
// The model asks for a tool, this script runs it and sends the result back, and the model
// answers. A model can ask for several tools in one turn; results are matched to calls by id.
//
// Run:
//   npm install
//   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//   npx tsx tool-calling.ts
import OpenAI from "openai";

const MODEL = "DeepSeek-V4.1-Flash";

const client = new OpenAI({ baseURL: "https://pass.wafer.ai/v1", apiKey: process.env.WAFER_API_KEY });

const tools: OpenAI.Chat.Completions.ChatCompletionTool[] = [
  {
    type: "function",
    function: {
      name: "get_weather",
      description: "Get the current weather for a city.",
      parameters: {
        type: "object",
        properties: { city: { type: "string", description: "City name, for example Paris" } },
        required: ["city"],
      },
    },
  },
];

// A stand-in for a real lookup.
function getWeather(city: string) {
  const temperatures: Record<string, number> = { Paris: 18, Tokyo: 24 };
  return { city, temperature_c: temperatures[city] ?? 20, conditions: "sunny" };
}

function runTool(name: string, rawArguments: string) {
  let args: { city?: unknown };
  try {
    args = JSON.parse(rawArguments); // arguments arrive as a JSON string: check them before use
  } catch {
    return { error: "arguments were not valid JSON" };
  }
  if (name === "get_weather" && typeof args.city === "string") return getWeather(args.city);
  return { error: "unknown tool or missing argument" };
}

const messages: OpenAI.Chat.Completions.ChatCompletionMessageParam[] = [
  { role: "user", content: "What is the weather in Paris and in Tokyo? Use the tool for each city." },
];

let answered = false;
for (let turn = 0; turn < 6 && !answered; turn++) {
  // reasoning_effort is left out on purpose: the model decides when to call a tool at its default effort.
  const response = await client.chat.completions.create({ model: MODEL, messages, tools, max_tokens: 2048 });
  const message = response.choices[0].message;
  const calls = (message.tool_calls ?? []).filter((call) => call.type === "function");
  if (calls.length === 0) {
    console.log(message.content);
    answered = true;
    break;
  }
  messages.push({ role: "assistant", content: message.content ?? "", tool_calls: calls });
  for (const call of calls) {
    const result = runTool(call.function.name, call.function.arguments);
    console.log(`tool call: ${call.function.name}(${call.function.arguments}) -> ${JSON.stringify(result)}`);
    messages.push({ role: "tool", tool_call_id: call.id, content: JSON.stringify(result) });
  }
}
if (!answered) throw new Error("the model was still calling tools after 6 turns");
