import unittest
from analysis_core import sentiment,keywords,textblob_baseline
class TestFeedback(unittest.TestCase):
 def test_positive(self): self.assertEqual(sentiment("great service")["label"],"positive")
 def test_negative(self): self.assertEqual(sentiment("broken login")["label"],"negative")
 def test_negation(self): self.assertEqual(sentiment("not good")["label"],"negative")
 def test_mixed(self): self.assertEqual(sentiment("great app but slow")["label"],"review")
 def test_unknown(self): self.assertEqual(sentiment("meeting tomorrow")["label"],"review")
 def test_empty_or_long(self):
  for t in ("","x"*4001):
   with self.assertRaises(ValueError): sentiment(t)
 def test_keywords(self): self.assertEqual(keywords("login login app",1)["keywords"][0],{"term":"login","count":2})
 def test_invalid_limit(self):
  with self.assertRaises(ValueError): keywords("text",0)
 def test_textblob_baseline(self): self.assertGreater(textblob_baseline("This is great")["polarity"],0)
