import subprocess
import sys
import unittest
from pathlib import Path

from scale import scale


class RecipeTests(unittest.TestCase):
    def test_example(self):
        result = subprocess.run([sys.executable, "scale.py", "oats.txt", "4", "6"],
                                cwd=Path(__file__).parent, capture_output=True,
                                text=True, check=True)
        self.assertEqual(result.stdout.splitlines(), [
            "2 1/4 cup rolled oats", "3 cup milk", "3/4 cup yogurt", "3/4 cup blueberries"])

    def test_decimal_precision(self):
        self.assertEqual(scale("0.1|g|salt\n0.2|g|salt", 3, 10), ["1 g salt"])

    def test_separate_units(self):
        self.assertEqual(scale("1|cup|milk\n1|ml|milk", 2, 1),
                         ["1/2 cup milk", "1/2 ml milk"])

    def test_unicode(self):
        self.assertEqual(scale("1/3 | kg | چاول", 1, 4), ["1 1/3 kg چاول"])

    def test_invalid_quantity(self):
        for quantity in ("-1", "1/0", "0", "a", "1 2"):
            with self.subTest(quantity=quantity), self.assertRaisesRegex(ValueError, "line 2"):
                scale("# Example\n" + quantity + "|g|salt", 1, 2)

    def test_bad_recipe(self):
        for text in ("# empty", "1|g", "1||rice", "1|g|rice|extra"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                scale(text, 1, 2)

    def test_bad_servings(self):
        for pair in [(0, 2), (2, -1)]:
            with self.assertRaises(ValueError):
                scale("1|g|salt", *pair)
