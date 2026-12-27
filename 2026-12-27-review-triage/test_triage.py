import unittest
import os
import numpy as np
from triage import clean, corpus, tune, run, route


class Guards(unittest.TestCase):
    def test_duplicates_and_conflicts(self):
        rows = [["bht", "Positive", ""], ["bohat", "Negative", ""],
                ["abc", "Neutral", ""], ["ABC", "Neutral", ""], ["", "Negative", ""]]
        (texts, _), audit = corpus(rows)
        self.assertEqual(list(texts), ["abc"])
        self.assertEqual(audit["conflicts"], 1)
        self.assertEqual(audit["skipped"], 1)

    def test_ties(self):
        scores = np.array([.5]*9 + [.2])
        self.assertEqual(tune(scores, np.array(["Negative"]*10)), .5)

    def test_negation_retained(self):
        self.assertEqual(clean("NHI!!!"), "nahi")
        self.assertNotEqual(clean("achi hai"), clean("achi nahi hai"))

    def test_non_latin(self):
        self.assertEqual(route(None, .2, "۱۲۳"), ("manual", None))


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model, cls.cutoff, cls.stats = run(os.environ.get("URDU_ZIP", "urdu.zip"))

    def test_holdout(self):
        for name, caught, count in [("word", 851, 1920), ("hybrid", 875, 1879)]:
            m = self.stats[name]["test"]
            self.assertEqual((m["caught"], m["queued"], m["n"]), (caught, count, 3854))

    def test_pairs(self):
        def score(t):
            return route(self.model, self.cutoff, t)
        self.assertEqual(score("delivery bohat achi hai"), score("delivery bht achi hy"))
        self.assertEqual(score("service achi hai")[0], "standard")
        self.assertEqual(score("service achi nahi hai")[0], "priority")
