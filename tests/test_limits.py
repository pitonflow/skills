import unittest
from types import SimpleNamespace
from unittest.mock import patch

from skills.piton.scripts import piton


class LimitsTest(unittest.TestCase):
    @patch.object(piton, "api")
    def test_reject_before_preflight(self, api):
        long = "🐸" * 257
        for args in (
            dict(op="runs", type="", search=long),
            dict(op="start", type=" order", key="ok", version=None),
            dict(op="start", type="order", key="a b ", version=None),
            dict(op="runs", type="", search="x\u200b"),
            dict(op="start", type="order", key="trip:\u202ex", version=None),
            dict(op="signal", signal_type="ok", wait_key="a\n", id="ok"),
            dict(op="start", type="order", key="ok", version=long),
            dict(op="signal", signal_type="ok", wait_key=long, id="ok"),
            dict(op="signal", signal_type="ok", wait_key="ok", id=long),
        ):
            with self.subTest(op=args["op"]), self.assertRaises(SystemExit):
                piton.main(SimpleNamespace(**args))
        api.assert_not_called()
