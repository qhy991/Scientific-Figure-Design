"""Exercise the offline proof through its CLI."""

import base64
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/review_figure.py"
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
    "+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.before = root / 'old <plot> & "baseline".png'
        self.after = root / "new.drawio.png"
        self.out = root / "proof.html"
        self.before.write_bytes(PNG)
        self.after.write_bytes(PNG)

    def render(self, width="169.164"):
        return subprocess.run(
            [
                sys.executable,
                "-B",
                SCRIPT,
                self.before,
                self.after,
                "--placed-width-mm",
                width,
                "--out",
                self.out,
            ],
            capture_output=True,
            text=True,
        )

    def test_order_escaping_embedded_images_and_print_controls(self):
        result = self.render()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.out.read_text(encoding="utf-8")
        name = "old &lt;plot&gt; &amp; &quot;baseline&quot;.png"
        self.assertLess(page.index(name), page.index(self.after.name))
        self.assertEqual(page.count(base64.b64encode(PNG).decode()), 2)
        self.assertIn("169.164mm", page)
        self.assertIn("50mm", page)
        self.assertIn("grayscale(1)", page)
        self.assertIn("@media screen", page)
        self.assertIn("@media print", page)

    def test_bad_width(self):
        for width in ("0", "-1", "nan", "inf"):
            with self.subTest(width=width):
                self.assertNotEqual(self.render(width).returncode, 0)
        self.assertFalse(self.out.exists())

    def test_missing_or_corrupt_file_keeps_existing_proof(self):
        self.out.write_text("prior", encoding="utf-8")
        self.after.unlink()
        self.assertNotEqual(self.render().returncode, 0)
        for bad in (b"not PNG", PNG[:-1], PNG[:20] + b"!" + PNG[21:]):
            self.after.write_bytes(bad)
            self.assertNotEqual(self.render().returncode, 0)
        self.assertEqual(self.out.read_text(encoding="utf-8"), "prior")

    def test_output_cannot_alias_input(self):
        self.out.hardlink_to(self.after)
        self.assertNotEqual(self.render().returncode, 0)
        self.assertEqual(self.after.read_bytes(), PNG)
