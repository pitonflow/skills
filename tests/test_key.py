import unittest
from types import SimpleNamespace
from unittest.mock import patch

from skills.piton.scripts import piton


class WorkflowKeyTest(unittest.TestCase):
    def test_limit_before_preflight(self):
        args = SimpleNamespace(
            op="start",
            key="订单/🐸 A" * 42 + "#123",
            type="order",
            input=False,
            version=None,
            workspace=None,
            apply=False,
        )
        with patch.object(
            piton,
            "api",
            return_value={"items": [{"type": "order", "workspace_id": "demo"}]},
        ) as api:
            self.assertEqual(piton.main(args)["parameters"]["workflow_key"], args.key)
            args.key += " "
            with self.assertRaisesRegex(SystemExit, "256"):
                piton.main(args)
            api.assert_called_once_with("workflows")
