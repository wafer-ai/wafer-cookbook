// Structured output on Wafer: a reply that follows a schema written with Zod.
//
// `response_format` with a JSON Schema constrains the reply to that schema. The JSON comes back
// as a string, and the Zod parse at the end checks it before the rest of the program uses it.
//
// Run:
//   npm install
//   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//   npx tsx structured-output.ts
import OpenAI from "openai";
import { z } from "zod";

const MODEL = "DeepSeek-V4.1-Flash";

const client = new OpenAI({ baseURL: "https://pass.wafer.ai/v1", apiKey: process.env.WAFER_API_KEY });

const Invoice = z.object({
  company: z.string(),
  amount_usd: z.number(),
  due_date: z.string().describe("YYYY-MM-DD"),
  line_items: z.array(z.object({ description: z.string(), quantity: z.number().int() })),
});

const response = await client.chat.completions.create({
  model: MODEL,
  messages: [
    { role: "system", content: "Extract the invoice fields. Write dates as YYYY-MM-DD." },
    {
      role: "user",
      content: "Invoice from Northwind Traders. 3 crates of green tea and 12 ceramic mugs. Total due: $482.50 by March 14, 2027.",
    },
  ],
  response_format: {
    type: "json_schema",
    json_schema: { name: "invoice", strict: true, schema: z.toJSONSchema(Invoice) },
  },
  max_tokens: 1024,
});

if (response.choices[0].finish_reason === "length") {
  throw new Error("the reply was cut off by max_tokens: raise it and send the request again");
}

const invoice = Invoice.parse(JSON.parse(response.choices[0].message.content ?? ""));
console.log(invoice);
console.log(`company: ${invoice.company}, amount: ${invoice.amount_usd.toFixed(2)}, items: ${invoice.line_items.length}`);
