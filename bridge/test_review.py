import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from review import ROOT, changes, render


class ReviewTest(unittest.TestCase):
    def test_saved_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            page = base / "page.html"

            def run(name, html, *args):
                page.write_text(html)
                folder = base / name
                subprocess.run(
                    [
                        ROOT / "seo",
                        "review",
                        "https://example.org/",
                        "--file",
                        page,
                        "--out",
                        folder,
                        *args,
                    ],
                    check=True,
                )
                return json.loads((folder / "review.json").read_text())

            a = run(
                "a",
                '<html><head><meta name="robots" content="noindex"></head><body>Demo</body></html>',
            )
            b = run(
                "b",
                "<html><body><h1>Demo</h1></body></html>",
                "--before",
                base / "a/review.json",
            )
            self.assertIn("noindex", b["changes"]["No longer detected"])
            self.assertIn("missing-h1", b["changes"]["No longer detected"])
            b["not_checked"].append(dict(id="noindex", reason="Test"))
            self.assertNotIn("noindex", changes(a, b)["No longer detected"])
            b["findings"][0]["evidence"] = "<script>alert(1)</script>"
            self.assertNotIn("<script>", render(b))
            b["url"] += "different"
            with self.assertRaises(ValueError):
                changes(a, b)
