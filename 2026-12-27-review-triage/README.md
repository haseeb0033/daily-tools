# Review Triage Lab

Which Roman Urdu comments should a support team in Pakistan read first? This CPU experiment uses negative sentiment as a proxy for review priority. Both queues need human review. Sentiment alone cannot determine urgency, issue type or refund eligibility.

## Run from this folder

Use Python 3.12 in a fresh virtual environment. The CLI trains both models and prints evaluation JSON followed by a row number, route and hybrid negative score for each input line. Scores are uncalibrated.

```sh
python -m pip install -r requirements.txt
curl -fL https://archive.ics.uci.edu/static/public/458/roman+urdu+data+set.zip -o urdu.zip
python triage.py urdu.zip < demo.txt
OPENBLAS_NUM_THREADS=1 python -m unittest -v
```

[Six invented inputs](demo.txt) exercise the interface. The first two spellings both yield 0.0256. Adding *nahi* to “service achi hai” changes 0.0374 (standard) to 0.3780 (priority). The numeric line requires manual handling. These are regression examples, not evidence of general negation understanding. For your own batch, redirect a UTF-8 text file with one comment per line.

## What the inbox costs

[Measured results](results.json) on 3,854 holdout comments, including 1,044 negatives. Macro F1 uses three-way argmax predictions. Queue counts use separate thresholds on the negative score.

| Features | Macro F1 | Priority rows | Negatives caught | Missed |
|---|---:|---:|---:|---:|
| Word TF-IDF | 0.6200 | 1,920 | 851 | 193 |
| Word + character TF-IDF | 0.6432 | 1,879 | 875 | 169 |

The hybrid found 24 more negatives with 41 fewer priority rows. Only 875 of those 1,879 were negative. Its 83.8% recall fell short of the 85% validation target. A team with limited reviewer capacity should measure its own costs before adopting this policy.

1. Check the archive digest and read the first two CSV fields. Remove URLs and handles, keep Latin letters, collapse doubled letters and normalize a small set of spelling variants. Ignore the third field. Skip 190 records with unsupported labels or no usable text out of 20,229.
2. Group identical normalized text before splitting. Drop 39 groups with contradictory labels and keep one example per remaining group. Stratify 19,270 unique texts into 11,562 train, 3,854 validation and 3,854 test with seed 27. Similar paraphrases and authors may still overlap.
3. Fit vocabulary, IDF and logistic regression on training data only. Both use word unigrams and bigrams. The hybrid adds within-word character 3–5 grams. Select each cutoff from validation negatives to retain at least 85% including ties. Evaluate on the same test rows. Confusion rows are truth, columns predictions, ordered Negative, Neutral, Positive.
4. The demo separately routes empty or unseen vectors to manual inspection. Reported metrics measure the score policy before that safeguard. Alias collisions, mixed scripts, sarcasm and shifts from general comments to shop feedback need local evaluation.

**Source** — Zareen Sharf (2017), [Roman Urdu Data Set](https://doi.org/10.24432/C58325), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Normalization and aggregate evaluation as described above. The source corpus is downloaded separately for reproduction. The live demo downloads exported fitted vocabularies, IDF values and logistic-regression coefficients, then scores feedback locally in the browser. It does not send feedback to a model API. Use invented feedback for the public demo. OpenAI Codex assisted implementation, execution and documentation. Six automated tests include a full retraining check. Training evaluation remains offline.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-27-review-triage
```

## Visual walkthrough

![Review Triage Lab: Synthetic feedback, TF-IDF + logistic regression, Documented example](docs/workflow.svg)

*Illustrative workflow • scores from README regression example, not new evaluation.*

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#urdu) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
