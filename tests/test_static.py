"""Checks that need no API key.

Every example names Wafer's real base URL, reads its key from the WAFER_API_KEY environment variable,
uses only model IDs that https://pass.wafer.ai/v1/models lists today, and is listed in README.md and AGENTS.md.

Run: python -m unittest tests.test_static
"""
import json
import os
import re
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDERS = ("python", "frameworks", "typescript", "curl", "ruby", "go", "coding-agents")
NOT_EXAMPLES = {"requirements.txt", "requirements-crewai.txt", "package.json", "package-lock.json", "tsconfig.json"}
MODELS_URL = "https://pass.wafer.ai/v1/models"
MODEL_ID = re.compile(r"\b(?:GLM|Kimi|DeepSeek|Qwen)[0-9.]*-[A-Za-z0-9.-]*[A-Za-z0-9]")
NEEDS_NO_KEY = {"python/list_models.py", "curl/list-models.sh"}


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def examples():
    found = []
    for folder in FOLDERS:
        for name in sorted(os.listdir(os.path.join(ROOT, folder))):
            if name not in NOT_EXAMPLES and not name.startswith(".") and os.path.isfile(os.path.join(ROOT, folder, name)):
                found.append(folder + "/" + name)
    return found


def guides():
    folder = os.path.join(ROOT, "guides")
    if not os.path.isdir(folder):
        return []
    return ["guides/" + name for name in sorted(os.listdir(folder)) if name.endswith(".md")]


def documents():
    return ["README.md", "AGENTS.md"] + examples()


def live_model_ids():
    request = urllib.request.Request(MODELS_URL, headers={"User-Agent": "wafer-cookbook-tests"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return {model["id"] for model in json.load(response)["data"]}


class StaticTest(unittest.TestCase):
    def test_there_are_examples_in_every_folder(self):
        for folder in FOLDERS:
            self.assertTrue([e for e in examples() if e.startswith(folder + "/")], folder)

    def test_every_example_names_the_real_base_url(self):
        for path in examples():
            self.assertIn("pass.wafer.ai", read(path), path)

    def test_every_example_reads_the_key_from_the_environment(self):
        for path in examples():
            text = read(path)
            if path not in NEEDS_NO_KEY:
                self.assertIn("WAFER_API_KEY", text, path)
            self.assertIsNone(re.search(r"Bearer [A-Za-z0-9_-]{20,}", text), path)
            self.assertIsNone(re.search(r"""api_?[kK]ey\s*[=:]\s*["'][A-Za-z0-9_-]{16,}["']""", text), path)

    def test_every_model_id_is_one_wafer_lists_today(self):
        live = live_model_ids()
        self.assertGreater(len(live), 5)
        for path in documents():
            for model in sorted(set(MODEL_ID.findall(read(path)))):
                self.assertIn(model, live, "%s names %s, which %s does not list" % (path, model, MODELS_URL))

    def test_every_guide_names_the_base_url_the_key_variable_and_only_models_wafer_lists_today(self):
        live = live_model_ids()
        self.assertTrue(guides(), "there is no guide in guides/")
        for path in guides():
            text = read(path)
            self.assertIn("https://pass.wafer.ai/v1", text, path)
            self.assertIn("WAFER_API_KEY", text, path)
            for model in sorted(set(MODEL_ID.findall(text))):
                self.assertIn(model, live, "%s names %s, which %s does not list" % (path, model, MODELS_URL))

    def test_an_agent_given_tools_is_never_given_a_reasoning_effort(self):
        # AGENTS.md: "Leave `reasoning_effort` out of a request that should call a tool". A framework's model object
        # serves every request the agent makes, tool turns included, and a guide's code blocks share one model object.
        tools = re.compile(r"@tool\b|\btools\s*[=:]|function_tool|\btool\(")
        for path in [e for e in examples() if e.startswith("frameworks/")] + guides():
            with open(os.path.join(ROOT, path), encoding="utf-8") as f:
                text = f.read()
            code = "\n".join(re.findall(r"^```[a-z]+\n(.*?)^```", text, re.M | re.S)) if path.endswith(".md") else text
            if tools.search(code):
                with self.subTest(path=path):
                    self.assertNotIn("reasoning_effort", code)

    def test_the_readme_and_the_agent_guide_name_every_guide(self):
        for document in ("README.md", "AGENTS.md"):
            for path in guides():
                self.assertIn("`%s`" % path, read(document), document)

    def test_each_runnable_example_pins_one_model_on_a_model_line(self):
        for path in examples():
            if path.startswith("coding-agents/") or path in NEEDS_NO_KEY:
                continue
            self.assertEqual(len(re.findall(r"^(?:const )?(?:MODEL|model) ?= ?\"[^\"]+\"", read(path), re.M)), 1, path)

    def test_the_readme_and_the_agent_guide_list_every_example_and_nothing_else(self):
        for document in ("README.md", "AGENTS.md"):
            text = read(document)
            listed = set(re.findall(r"`((?:%s)/[A-Za-z0-9_.-]+)`" % "|".join(FOLDERS), text))
            self.assertEqual(listed - NOT_EXAMPLE_PATHS, set(examples()), document)

    def test_the_agent_guide_says_how_to_choose_a_model_and_how_tools_meet_a_schema(self):
        text = read("AGENTS.md")
        self.assertIn("## Choosing a model", text)
        self.assertIn("`tool_choice`", text)
        self.assertIn("python/tools_then_structured_output.py", text)

    def test_the_agent_guide_states_the_connection_facts(self):
        text = read("AGENTS.md")
        for fact in ("https://pass.wafer.ai/v1", "WAFER_API_KEY", "https://pass.wafer.ai/v1/models", "https://app.wafer.ai",
                     "https://docs.wafer.ai/llms.txt"):
            self.assertIn(fact, text, fact)

    def test_the_pydantic_ai_example_uses_the_provider_made_for_compatible_apis(self):
        text = read("frameworks", "pydantic_ai_agent.py")
        self.assertIn('OpenAICompatibleProvider("wafer", base_url="https://pass.wafer.ai/v1"', text)
        self.assertNotIn("OpenAIProvider(", text)


NOT_EXAMPLE_PATHS = {folder + "/" + name for folder in FOLDERS for name in NOT_EXAMPLES}

if __name__ == "__main__":
    unittest.main()
