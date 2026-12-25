import subprocess
import sys
import unittest
from pathlib import Path

from contrast import luminance, normalize, rank


def cli(*args):
    return subprocess.run([sys.executable, Path(__file__).with_name("contrast.py"), *args],
                          text=True, capture_output=True)


class ContrastTests(unittest.TestCase):
    def test_extremes(self):
        self.assertEqual(rank("fff", ["fff", "000"]), [("#000000", 21), ("#FFFFFF", 1)])

    def test_primary_weights(self):
        self.assertEqual([luminance(c) for c in ("f00", "0f0", "00f")],
                         [0.2126, 0.7152, 0.0722])

    def test_shorthand_duplicates(self):
        self.assertEqual(rank("#abc", ["ABC", "#aabbcc"]), [("#AABBCC", 1)])

    def test_invalid(self):
        for value in ("#abcd", "123456ff", "red", "##fff", "12345g"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize(value)
        self.assertEqual(cli("fff", "bad-input").returncode, 2)

    def test_sample(self):
        result = cli("fff", "777", "767676")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "#767676  4.54:1  PASS\n#777777  4.48:1  FAIL\n")

    def test_large_and_aaa(self):
        for flags, expected in [((), 1), (("--large",), 0), (("--large", "--aaa"), 1)]:
            self.assertEqual(cli("fff", "777", *flags).returncode, expected)
        self.assertEqual(cli("fff", "767676", "--aaa").returncode, 1)

    def test_default_choices(self):
        self.assertTrue(cli("000").stdout.startswith("#FFFFFF  21.00:1  PASS"))
