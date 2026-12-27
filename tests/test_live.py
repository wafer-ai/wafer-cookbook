"""Runs every example against the live API. Needs WAFER_API_KEY and the packages the examples use.

Run:
    pip install -r python/requirements.txt -r frameworks/requirements.txt
    (cd typescript && npm install)
    python -m venv .venv-crewai && .venv-crewai/bin/pip install -r frameworks/requirements-crewai.txt
    WAFER_API_KEY=... CREWAI_PYTHON=.venv-crewai/bin/python python -m unittest tests.test_live

CrewAI needs an earlier major version of the OpenAI SDK than the other examples, so its example runs with the
Python that CREWAI_PYTHON names.

Each example must exit with status 0 and print what it is meant to print.
The coding-agent launchers and the Codex profile are not run here: they start an interactive agent.
"""
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSX = os.path.join(ROOT, "typescript", "node_modules", ".bin", "tsx")

# example -> a pattern its output must contain
EXPECT = {
    "python/quickstart.py": r"(?i)ready[\s\S]*tokens: \d+ in, \d+ out",
    "python/streaming.py": r"10[\s\S]*tokens: \d+ in, \d+ out",
    "python/tool_calling.py": r"tool call: get_weather\(.*Paris[\s\S]*tool call: get_weather\(.*Tokyo[\s\S]*18[\s\S]*24|"
                              r"tool call: get_weather\(.*Tokyo[\s\S]*tool call: get_weather\(.*Paris[\s\S]*(18[\s\S]*24|24[\s\S]*18)",
    "python/structured_output.py": r"company: Northwind Traders, amount: 482\.50, items: 2",
    "python/tools_then_structured_output.py": r"tool call: lookup_order\(.*A-1042[\s\S]*\{\"summary\": \"[^\n]*\"category\": \"delivery\"[\s\S]*\{\"summary\": \"[^\n]*\"category\": \"billing\"",
    "python/reasoning.py": r"effort=none[\s\S]*effort=high\n  reasoning: [1-9]\d* characters, [1-9]\d* tokens[\s\S]*0?\.05|5 cents",
    "python/prompt_caching.py": r"per million tokens: input \$[\d.]+, cached input \$[\d.]+, output \$[\d.]+(\nprompt \d+ tokens, \d+ cached \| cost \$[\d.]+, without the cache \$[\d.]+ \| .*){3}",
    "python/agent_loop_caching.py": r"without the tool list the first request is \d+ prompt tokens\n"
                                    r"step 1: \d+ prompt tokens, \d+ from the cache\n[\s\S]*tool call: lookup_carrier\([\s\S]*"
                                    r"step [2-6]: \d+ prompt tokens, [1-9]\d* from the cache[\s\S]*Northline[\s\S]*"
                                    r"\d steps, \d+ prompt tokens, [1-9]\d* from the cache\n"
                                    r"as JSON: \d+ prompt tokens, \d+ from the cache\n"
                                    r"carrier: Northline \| last seen: Lyon\n",
    "python/vision.py": r"(?i)left[\s\S]*red[\s\S]*blue|red[\s\S]*left[\s\S]*blue",
    "python/concurrent_requests.py": r"positive +Arrived two days early[\s\S]*negative +The box was crushed[\s\S]*12 requests, \d+ tokens in, \d+ tokens out",
    "python/errors_and_retries.py": r"(?i)ok: ready \(request id [0-9a-f-]{8,}\)\nstatus 404, code model_not_found, request id [0-9a-f-]{8,}",
    "python/retry_loop.py": r"try \d: status 200, request id [0-9a-f-]{8,}\n(?i:ready)",
    "python/list_models.py": r"GLM-5\.3\n  context [\d,]+ tokens, tools yes, images (yes|no)\n  JSON schema replies (yes|no)\n"
                             r"  reasoning efforts: .+ \(default: .+\)\n  per million tokens: input \$[\d.]+, cached input \$[\d.]+, output \$[\d.]+",
    "python/anthropic_sdk.py": r"\w[\s\S]*tokens: \d+ in, \d+ out, stop reason end_turn",
    "python/responses_api.py": r"(?i)saturn[\s\S]*tokens: \d+ in, \d+ out",
    "frameworks/langchain_chat.py": r"(?i)ready[\s\S]*tool call: get_weather\(\{'city': 'Paris'\}\) -> 18C and sunny in Paris",
    "frameworks/llamaindex_chat.py": r"(?i)retriev",
    "frameworks/pydantic_ai_agent.py": r"city='Paris' temperature_c=18 advice=",
    "frameworks/openai_agents_sdk.py": r"18",
    "frameworks/dspy_signature.py": r"category: delivery, urgent: True",
    "frameworks/instructor_extract.py": r"company: Northwind Traders, amount: 482\.50, items: 2",
    "frameworks/langgraph_agent.py": r"tool call: get_weather\(\{'city': 'Paris'\}\) -> 18C and sunny in Paris\n[\s\S]*18",
    "frameworks/smolagents_agent.py": r"18",
    "frameworks/haystack_agent.py": r"tool call: get_weather\(\{'city': 'Paris'\}\) -> 18C and sunny in Paris\n[\s\S]*18",
    "frameworks/ag2_agent.py": r"18",
    "frameworks/agno_agent.py": r"18",
    "frameworks/strands_agent.py": r"18",
    "frameworks/crewai_crew.py": r"18",
    "typescript/quickstart.ts": r"(?i)ready[\s\S]*tokens: \d+ in, \d+ out",
    "typescript/streaming.ts": r"10[\s\S]*tokens: \d+ in, \d+ out",
    "typescript/fetch-streaming.ts": r"10[\s\S]*request id: [0-9a-f-]{8,}\ntokens: \d+ in, \d+ out",
    "typescript/tool-calling.ts": r"tool call: get_weather\([\s\S]*tool call: get_weather\([\s\S]*18[\s\S]*24|tool call: get_weather\([\s\S]*24[\s\S]*18",
    "typescript/structured-output.ts": r"company: Northwind Traders, amount: 482\.50, items: 2",
    "typescript/vercel-ai-sdk.ts": r"(?i)ready[\s\S]*18[\s\S]*steps: [2-5], tokens: \d+ in, \d+ out",
    "typescript/mastra-agent.ts": r"18[\s\S]*steps: [2-5], tokens: \d+ in, \d+ out",
    "ruby/quickstart.rb": r"(?i)ready[\s\S]*tokens: \d+ in, \d+ out",
    "ruby/streaming.rb": r"10[\s\S]*tokens: \d+ in, \d+ out",
    "go/quickstart.go": r"(?i)ready[\s\S]*tokens: \d+ in, \d+ out",
    "go/streaming.go": r"10[\s\S]*tokens: \d+ in, \d+ out",
    "curl/quickstart.sh": r'(?i)"content": ?"ready',
    "curl/streaming.sh": r'"usage": ?\{"prompt_tokens": ?\d+[\s\S]*data: \[DONE\]',
    "curl/messages.sh": r'"type": ?"message"[\s\S]*"stop_reason": ?"end_turn"',
    "curl/list-models.sh": r"All model IDs:[\s\S]*GLM-5\.3[\s\S]*Models that take tool calls[\s\S]*Kimi-K3\.1-Pro[\s\S]*Models that take images",
}
NOT_RUN = {"coding-agents/claude-code.sh", "coding-agents/codex-wafer.config.toml", "coding-agents/opencode.sh",
           "coding-agents/aider.sh", "coding-agents/qwen-code.sh"}
# example -> the environment variable that names the Python it runs with, when that is not this one
OWN_PYTHON = {"frameworks/crewai_crew.py": "CREWAI_PYTHON"}
# Haystack, Agno, CrewAI and Mastra send usage telemetry unless these are set. The examples leave each library as
# it ships; the runs here switch the telemetry off.
QUIET = {"HAYSTACK_TELEMETRY_ENABLED": "False", "AGNO_TELEMETRY": "false", "OTEL_SDK_DISABLED": "true",
         "CREWAI_TRACING_ENABLED": "false", "MASTRA_TELEMETRY_DISABLED": "1"}


def command(path):
    if path.endswith(".py"):
        return [os.path.abspath(os.environ[OWN_PYTHON[path]]) if path in OWN_PYTHON else sys.executable, path]
    if path.endswith(".ts"):
        return [TSX, os.path.basename(path)]
    if path.endswith(".rb"):
        return ["ruby", path]
    if path.endswith(".go"):
        return ["go", "run", path]
    return ["bash", path]


def run(path):
    cwd = os.path.join(ROOT, "typescript") if path.endswith(".ts") else ROOT
    done = subprocess.run(command(path), cwd=cwd, capture_output=True, text=True, timeout=600, env=dict(os.environ, **QUIET))
    return done.returncode, done.stdout, done.stderr


@unittest.skipUnless(os.environ.get("WAFER_API_KEY"), "set WAFER_API_KEY to run the examples against the live API")
class LiveTest(unittest.TestCase):
    def test_every_example_is_either_run_here_or_named_as_not_run(self):
        from tests.test_static import examples
        self.assertEqual(set(examples()), set(EXPECT) | NOT_RUN)

    def test_every_example_runs_and_prints_what_it_should(self):
        only = os.environ.get("ONLY")
        for path, pattern in sorted(EXPECT.items()):
            if only and only not in path:
                continue
            with self.subTest(example=path):
                if path in OWN_PYTHON and not os.environ.get(OWN_PYTHON[path]):
                    self.fail("%s runs in its own environment: set %s to its Python" % (path, OWN_PYTHON[path]))
                status, out, err = run(path)
                self.assertEqual(status, 0, "%s exited with %d\n%s\n%s" % (path, status, out[-1500:], err[-1500:]))
                self.assertRegex(out, pattern, path)


if __name__ == "__main__":
    unittest.main()
