"""Regression cases for roles."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import sectionecholens as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="roles"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class RolesTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("roles.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "roles.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_separate_baselines(self):
        result = check()
        self.assertEqual(result["summary"]["redundant_known_tokens"], 3)
        self.assertEqual(check(scope="prompt")["summary"]["redundant_known_tokens"], 7)
        self.assertEqual(result["details"]["cross_role"][0]["roles"], ["developer", "system"])
        self.assertNotIn("structured", json.dumps(result))

    def test_echo_only(self):
        result = check(**load("flagged"))
        self.assertTrue(result["ok"])
        self.assertEqual(result["summary"]["cross_role_texts"], 1)
        self.assertEqual(result["details"]["groups"], [])

    def test_unknown_counts_and_intentional_reuse(self):
        sections = load()["sections"]
        del sections[2]["tokens"]
        self.assertEqual(check(sections=sections)["summary"]["redundant_unknown_counts"], 1)
        for r in sections[1:]:
            r["reusable"] = True
        self.assertTrue(check(sections=sections)["ok"])

    def test_invalid_scope(self):
        for bad in (None, "roles", False, {}):
            with self.assertRaisesRegex(ValueError, "scope"):
                check(scope=bad)
