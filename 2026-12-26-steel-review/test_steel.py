import csv
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

import numpy as np
import steel


class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = os.environ.get("STEEL_ZIP", "steel.zip")
        cls.names, cls.x, cls.y = steel.load(cls.archive)
        with open("example.csv") as f:
            cls.header, *cls.rows = list(csv.reader(f))

    def test_schema(self):
        self.assertEqual(self.header, self.names)
        self.assertFalse(set(self.header) & set(steel.LABELS))
        self.assertEqual(self.x.shape, (1941, 27))
        self.assertEqual(np.diff(self.y).astype(bool).sum(), 6)

    def test_split(self):
        parts = steel.split(self.y)
        self.assertEqual(sorted(np.concatenate(parts)), list(range(1941)))
        for idx in parts:
            self.assertEqual(len(set(self.y[idx])), 7)

    def test_leakage_guards(self):
        for change in ("label", "duplicate", "missing"):
            data = np.column_stack([self.x, np.eye(7)[self.y]])
            if change == "label":
                data[0, 27:] = 0
            elif change == "duplicate":
                data[-1, :27] = data[0, :27]
            else:
                data[0, 0] = np.nan
            with self.assertRaises(ValueError):
                steel.audit(data)

    def test_invalid_never_scored(self):
        model = Mock()
        a = self.rows[0]
        bad = [a[:-1], a + ["1"], ["nan"] + a[1:], self.rows[1], ["999"] + a[1:]]
        self.assertEqual([c[0] for c in steel.route(bad, model, .6)], [0] * len(bad))
        model.predict_proba.assert_not_called()

    def test_threshold_includes_ties(self):
        p = np.array([[.9, .1]] * 30 + [[.6, .4]] * 10)
        self.assertEqual(steel.threshold(p, np.array([0]*27 + [1]*13)), .9)
        self.assertGreater(steel.threshold(p, np.ones(40)), 1)

    def test_review_priority(self):
        model = Mock()
        model.predict_proba.side_effect = [np.array([[.51, .49]]), np.array([[.8, .2]])]
        cards = steel.route(self.rows, model, .8)
        self.assertEqual([(c[0], c[2]) for c in cards], [(0, 2), (1, 1), (2, 3)])

    def test_rebuild(self):
        expected = json.loads(Path("metrics.json").read_text())
        subprocess.run([sys.executable, "steel.py", self.archive, "example.csv"], check=True)
        actual = json.loads(Path("metrics.json").read_text())
        for name, result in actual["models"].items():
            test = result["test"]
            self.assertEqual(np.sum(test["confusion"]), 389)
            self.assertEqual(test["confusion"], expected["models"][name]["test"]["confusion"])
            self.assertGreaterEqual(result["validation"]["selective_accuracy"], .9)
            self.assertEqual(test["suggested"], expected["models"][name]["test"]["suggested"])
            self.assertEqual(test["mistakes"], expected["models"][name]["test"]["mistakes"])
