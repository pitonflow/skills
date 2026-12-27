import io
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from skills.piton.scripts import piton


class EndpointTest(unittest.TestCase):
    @patch.dict(os.environ, {"PITON_API_KEY": "fake-key", "PITON_URL": "https://other.invalid"})
    @patch.object(piton, "build_opener")
    def test_requests_and_preview_use_official_origin(self, opener):
        opener.return_value.open.side_effect = [
            io.BytesIO(b'{"code":0,"data":{"run":{"workspace_id":"test","status":"running"}}}'),
            io.BytesIO(b'{"code":0,"data":{}}'),
        ]
        args = SimpleNamespace(op="cancel", run_id="example", workspace="test", apply=False)
        preview = piton.main(args)
        self.assertEqual(preview["origin"], "https://pitonflow.com")
        piton.api(preview["action"], {})
        calls = opener.return_value.open.call_args_list
        self.assertEqual(len(calls), 2)
        for call, suffix in zip(calls, ("", "/cancel")):
            request = call.args[0]
            self.assertEqual(request.full_url, "https://pitonflow.com/api/v1/runs/example" + suffix)
            self.assertEqual(request.get_header("Authorization"), "Bearer fake-key")
        opener.assert_called_with(piton.NoRedirect)
        self.assertIsNone(piton.NoRedirect().redirect_request(None))
