import subprocess
import sys
import unittest
from pathlib import Path

from settle import settle


def bill(payer="A", amount="10.00", people=("A", "B")):
    return {"payer": payer, "amount": amount, "for": list(people)}


class SettlementTests(unittest.TestCase):
    def test_example(self):
        result = subprocess.run([sys.executable, "settle.py", "trip.json"],
                                cwd=Path(__file__).parent, check=True,
                                text=True, capture_output=True)
        self.assertEqual(result.stdout, "Sam -> Noor  16.00\nAli -> Noor  4.00\n")

    def test_cancellation(self):
        self.assertEqual(settle([bill(), bill("B")]), [])

    def test_rounding(self):
        self.assertEqual(settle([bill(amount="0.03")]), [("B", "A", 1)])

    def test_external_payer(self):
        self.assertEqual(settle([bill("C", "0.01")]), [("A", "C", 1)])

    def test_multiple_creditors(self):
        self.assertEqual(settle([bill("A", "2.00", ["C"]), bill("B", "3.00", ["C"])]),
                         [("C", "B", 300), ("C", "A", 200)])

    def test_invalid(self):
        for item in [None, {}, bill(amount=1.0), bill(amount="1.005"),
                     bill(amount="0.00"), bill(people=[]), bill(people=["A", "A"]),
                     bill(" "), bill(amount="-1.00")]:
            with self.subTest(item=item), self.assertRaises(ValueError):
                settle([item])
