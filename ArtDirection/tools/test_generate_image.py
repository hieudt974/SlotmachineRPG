"""Offline only. Patch transport before invoking the CLI."""
import base64
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
import generate_image as g

ARGS = ["--prompt", "ArtDirection/Prompts/Example_Crocodile_Brief.txt"]
CAM = "ArtDirection/References/Camera_Battle_Approved.png"


class Tests(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.http = stack.enter_context(patch.object(g.http.client, "HTTPSConnection"))
        self.conn = self.http.return_value
        self.log = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.out = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve() / "Drafts"
        stack.enter_context(patch.object(g, "DRAFTS", self.out))
        stack.enter_context(patch.object(g, "ROOT", g.ROOT))
        stack.enter_context(patch.object(g, "os"))
        g.os.environ = {"OPENAI_API_KEY": "test-only-value"}
        response = self.conn.getresponse.return_value
        response.status = 200
        response.getheader.return_value = "req_mock"
        img = Image.new("RGBA", (1024, 1024))
        img.putpixel((1, 1), (255, 0, 0, 255))
        data = io.BytesIO()
        img.save(data, "PNG")
        self.png = data.getvalue()
        response.read.return_value = json.dumps({"data": [{"b64_json": base64.b64encode(self.png).decode()}],
                                                 "usage": {"total_tokens": 17}})

    def run_cli(self, *opts):
        # Render paths relative to temporary root only during save.
        original = g.save

        def save(data, dest):
            with patch.object(g, "ROOT", self.out.parent):
                original(data, dest)
        with patch.object(g, "save", save):
            return g.main(ARGS + list(opts))

    def test_dry(self):
        self.assertEqual(self.run_cli("--camera", CAM), 0)
        self.http.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_missing_key(self):
        g.os.environ = {}
        self.assertEqual(self.run_cli("--execute"), 2)
        self.http.assert_not_called()

    def test_invalid(self):
        for opts in [["--identity", str(g.R3)], ["--edit", ARGS[1]], ["--camera", "../bad.png"],
                     ["--text-only", "--identity", CAM], ["--prompt", "missing.txt"]]:
            self.assertEqual(self.run_cli("--execute", *opts), 2)
        self.http.assert_not_called()

    def test_edit(self):
        self.assertEqual(self.run_cli("--execute", "--edit", str(g.R2), "--camera", CAM,
                                      "--identity", str(g.R2)), 0)
        self.conn.request.assert_called_once()
        method, url, raw, _ = self.conn.request.call_args.args
        body = json.loads(raw)
        self.assertEqual((method, url), ("POST", "/v1/images/edits"))
        self.assertEqual(body["model"], "gpt-image-2.6-sunburst")
        self.assertFalse(body["store"])
        self.assertEqual(len(body["images"]), 5)
        for i, (file, role) in enumerate(zip([g.R2, g.R1, g.R2, g.ROOT / CAM, g.R2],
                                             ["edit", "style", "simplicity", "camera", "character"])):
            self.assertIn(f"Image {i+1}: {role}", body["prompt"])
            self.assertEqual(base64.b64decode(body["images"][i]["image_url"].split(",")[1]), file.read_bytes())
        dest, = self.out.glob("*.png")
        self.assertEqual(dest.read_bytes(), self.png)
        with self.assertRaises(FileExistsError):
            g.save(self.png, dest)
        with self.assertRaises(OSError):
            g.save(b"broken", self.out / "bad.png")
        logs = self.log.getvalue()
        self.assertIn("alpha_min/max 0 255", logs)
        self.assertNotIn("test-only-value", logs)
        self.assertNotIn("Character:", logs)

    def test_text(self):
        self.assertEqual(self.run_cli("--execute", "--text-only", "--draft"), 0)
        _, url, raw, _ = self.conn.request.call_args.args
        body = json.loads(raw)
        self.assertEqual(url, "/v1/images/generations")
        self.assertEqual((body["model"], body["quality"]), ("gpt-image-2.6-flare", "low"))
        self.assertNotIn("images", body)
        self.assertNotIn("store", body)

    def test_timeout(self):
        self.conn.getresponse.side_effect = TimeoutError
        self.assertEqual(self.run_cli("--execute"), 1)
        self.conn.request.assert_called_once()
        self.assertFalse(list(self.out.glob("*.png")))


if __name__ == "__main__":
    unittest.main()
