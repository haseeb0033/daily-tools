import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from shift import shift

ROOT = Path(__file__).parent
SAMPLE = (ROOT / "example.srt").read_text(encoding="utf-8")


class CaptionTests(unittest.TestCase):
    def test_advance(self):
        self.assertEqual(shift(SAMPLE, -750).splitlines()[1],
                         "00:00:00,000 --> 00:00:01,250")

    def test_drop_and_renumber(self):
        self.assertEqual(shift(SAMPLE, -2000),
                         "1\n00:00:01,250 --> 00:00:03,500\nآئیے شروع کریں۔\nLet's begin.\n")

    def test_hour_rollover(self):
        self.assertIn("01:00:00,100 --> 01:00:01,600", shift(SAMPLE, 3599600))

    def test_preserve_text_and_position(self):
        cue = "1\n00:00:01,000 --> 00:00:02,000 X1:10\nA --> B\n"
        self.assertEqual(shift(cue.replace("\n", "\r\n"), 0), cue)

    def test_invalid(self):
        for cue in ["", "1\nbad\nHi", "1\n00:61:00,000 --> 01:02:00,000\nHi",
                    "1\n00:00:02,000 --> 00:00:01,000\nHi"]:
            with self.subTest(cue=cue), self.assertRaises(ValueError):
                shift(cue, 0)

    def test_no_survivors(self):
        with self.assertRaises(ValueError):
            shift(SAMPLE, -5500)

    def test_cli_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "fixed.srt"
            command = [sys.executable, ROOT / "shift.py", ROOT / "example.srt", "500", target]
            subprocess.run(command, check=True)
            original = target.read_bytes()
            self.assertIn(b"00:00:01,000", original)
            command[-2] = "900"
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            self.assertEqual(target.read_bytes(), original)
