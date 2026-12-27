import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from benchmark import form
from deskew import estimate, correct


class Tests(unittest.TestCase):
    def test_blank(self):
        self.assertIsNone(estimate(Image.new("L", (500, 700), 255)))

    def test_outside_search(self):
        self.assertIsNone(estimate(form(22)))

    def test_opposed_bands(self):
        page = form(8)
        other = form(-8)
        page.paste(other.crop((0, 0, page.width, page.height//2)), (0, 0))
        self.assertIsNone(estimate(page))

    def test_correction(self):
        for angle in [-7, 0, 4.3]:
            page = form(angle, 2)
            result = correct(page, estimate(page))
            self.assertLess(abs(estimate(result)), .3)
            self.assertGreaterEqual(result.width, page.width)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/"input.png", Path(d)/"output.png"
            cmd = [sys.executable, "deskew.py", src, dst]
            Image.new("L", (300, 500), 255).save(src)
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
            self.assertFalse(dst.exists())
            form(8).save(src)
            subprocess.run(cmd, check=True)
            before = dst.read_bytes()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(dst.read_bytes(), before)
