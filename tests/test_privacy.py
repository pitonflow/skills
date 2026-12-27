import unittest
from types import SimpleNamespace
from unittest.mock import patch

from skills.piton.scripts import piton


class RunPrivacyTest(unittest.TestCase):
    def get_run(self, details=False):
        response = {
            "run": {
                "status": "failed",
                "input": {"note": "private"},
                "output": {"result": "private"},
                "resume": {"payload": "private"},
                "steps": [
                    {"name": "a", "error": "private", "checkpoint": "private"},
                    {"name": "b", "error": "private", "resume": "private"},
                ],
            },
            "attempts": [
                {"attempt": 1, "error_message": "private", "elapsed_ms": 12},
                {"attempt": 2, "error_message": "private", "status": "failed"},
            ],
        }
        with patch.object(piton, "api", return_value=response):
            return piton.main(SimpleNamespace(op="get", run_id="test", details=details))

    def test_default_hides_errors_and_keeps_diagnostics(self):
        result = self.get_run()
        self.assertEqual(result["run"], {
            "status": "failed",
            "steps": [{"name": "a"}, {"name": "b"}],
        })
        self.assertEqual(result["attempts"], [
            {"attempt": 1, "elapsed_ms": 12},
            {"attempt": 2, "status": "failed"},
        ])

    def test_explicit_details_include_errors(self):
        result = self.get_run(details=True)
        self.assertEqual(result["run"]["steps"][0]["error"], "private")
        self.assertEqual(result["attempts"][1]["error_message"], "private")
