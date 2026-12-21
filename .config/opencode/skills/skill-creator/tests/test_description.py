import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.improve_description import improve_description
from scripts.run_eval import run_eval, run_single_query
from scripts.run_loop import run_loop


def response(text):
    return subprocess.CompletedProcess([], 0, json.dumps({"data": {"text": text}}), "")


class DescriptionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        environment = patch.dict(os.environ, {"HOME": directory.name, "PATH": directory.name}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def evaluate(self, model=None):
        return run_single_query('Please inspect "Q4.csv"', "csv", "Summarize tables", 5, str(self.root), model)

    @patch("subprocess.run", return_value=response("YES"))
    def test_evaluation_sends_only_a_stateless_request(self, run):
        self.assertTrue(self.evaluate("fixture/org/model#fast"))
        command = run.call_args.args[0]
        self.assertEqual(command[:-1], ["opencode", "api", "post", "/api/experimental/generate/text", "--data"])
        body = json.loads(command[-1])
        self.assertEqual(body["model"], {"providerID": "fixture", "id": "org/model", "variant": "fast"})
        self.assertIn("Q4.csv", body["prompt"])
        self.assertIn("Summarize tables", body["prompt"])
        self.assertNotIn("should_trigger", body["prompt"])
        self.assertEqual(list(self.root.iterdir()), [])

    @patch("subprocess.run", return_value=response("NO\n"))
    def test_default_model_and_negative_decision(self, run):
        self.assertFalse(self.evaluate())
        self.assertNotIn("model", json.loads(run.call_args.args[0][-1]))

    @patch("subprocess.run")
    def test_invalid_output_is_never_a_negative_decision(self, run):
        for output in [response("maybe"), response(""), response(False),
                       subprocess.CompletedProcess([], 0, "bad JSON", ""),
                       subprocess.CompletedProcess([], 1, "private text", "private text")]:
            with self.subTest(output=output), self.assertRaises(RuntimeError) as error:
                run.return_value = output
                self.evaluate()
            self.assertNotIn("private text", str(error.exception))

    @patch("subprocess.run", side_effect=subprocess.TimeoutExpired(["private text"], 5))
    def test_timeout_does_not_expose_prompt(self, run):
        with self.assertRaisesRegex(RuntimeError, "timed out") as error:
            self.evaluate()
        self.assertNotIn("private text", str(error.exception))

    def test_missing_cli_cannot_pass_a_negative_case(self):
        with self.assertRaisesRegex(RuntimeError, "OpenCode"):
            run_eval([{"query": "test", "should_trigger": False}], "csv", "Tables", 1, 5, self.root)

    @patch("subprocess.run")
    def test_small_loop_improves_and_leaves_skill_unchanged(self, run):
        original = "---\nname: csv\ndescription: Tables\n---\nFixture body"
        skill = self.root / "SKILL.md"
        skill.write_text(original)
        cases = [{"query": "Check CSV", "should_trigger": True},
                 {"query": "Check PDF", "should_trigger": False}]
        run.side_effect = [response("NO"), response("NO"), response("Use for CSV."),
                           response("YES"), response("NO")]
        result = run_loop(cases, self.root, None, 1, 5, 2, 1, 0.5, 0.4, "fixture/demo", False)
        self.assertEqual(result["best_score"], "2/2")
        self.assertEqual(result["best_description"], "Use for CSV.")
        self.assertEqual(skill.read_text(), original)

    @patch("subprocess.run")
    def test_repeated_decisions_use_threshold(self, run):
        run.side_effect = [response("YES"), response("NO"), response("YES"), response("NO")]
        cases = [{"query": "CSV", "should_trigger": True}, {"query": "TSV", "should_trigger": False}]
        result = run_eval(cases, "csv", "Tables", 1, 5, self.root, 2, 0.5)
        self.assertEqual(result["summary"], {"total": 2, "passed": 1, "failed": 1})
        self.assertEqual([r["pass"] for r in result["results"]], [True, False])
        self.assertEqual(result["results"][0]["trigger_rate"], 0.5)

    @patch("subprocess.run")
    def test_improvement_retries_long_description(self, run):
        run.side_effect = [response("x" * 1025), response("<new_description>Use for CSV.</new_description>")]
        result = improve_description("csv", "Fixture body", "Tables", {
            "results": [], "summary": {"passed": 0, "total": 0}
        }, [], "fixture/demo")
        self.assertEqual(result, "Use for CSV.")
        for call in run.call_args_list:
            self.assertEqual(call.args[0][1:4], ["api", "post", "/api/experimental/generate/text"])
            self.assertIn("Fixture body", json.loads(call.args[0][-1])["prompt"])
