"""Route Roman Urdu feedback to a human inbox."""
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline, FeatureUnion
from threadpoolctl import threadpool_limits

LABELS = ["Negative", "Neutral", "Positive"]
ALIASES = {word: key for key, variants in {
    "nahi": "nai nhi nahin nahe nh", "acha": "achha accha achaah",
    "bohat": "boht bht bahut bhot", "hai": "hy he hay",
    "kharab": "khrab kharab", "theek": "thik thek"
}.items() for word in variants.split()}


def clean(text):
    text = re.sub(r"https?://\S+|@\w+", " ", text.lower())
    words = re.findall("[a-z]+", re.sub(r"([a-z])\1+", r"\1", text))
    return " ".join(ALIASES.get(w, w) for w in words)


def corpus(rows):
    groups = defaultdict(set)
    skipped = total = 0
    for row in rows:
        total += 1
        if len(row) != 3 or row[1] not in LABELS or not clean(row[0]):
            skipped += 1
            continue
        groups[clean(row[0])].add(row[1])
    data = [(k, next(iter(v))) for k, v in groups.items() if len(v) == 1]
    return np.array(data).T, dict(raw=total, skipped=skipped, conflicts=len(groups)-len(data),
                                  unique=len(data))


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != '78e7cd1d7b0dc8e960a52c9151fc3114c70a3809111d3421581bbad931a6f5a8':
        raise ValueError("Unexpected UCI archive")
    with zipfile.ZipFile(path) as z, z.open("Roman Urdu DataSet.csv") as f:
        return corpus(csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig")))


def tune(scores, labels):
    # Minimum inbox size retaining at least 85% of validation negatives.
    pos = np.sort(scores[labels == "Negative"])[::-1]
    return float(pos[int(np.ceil(.85 * len(pos))) - 1])


def evaluate(p, y, cutoff):
    pred = np.array(LABELS)[p.argmax(1)]
    report = classification_report(y, pred, labels=LABELS, output_dict=True)
    mask = p[:, 0] >= cutoff
    return dict(n=len(y), macro_f1=report["macro avg"]["f1-score"],
                confusion=confusion_matrix(y, pred, labels=LABELS).tolist(),
                queued=int(mask.sum()), negatives=int(sum(y == "Negative")),
                caught=int(sum(y[mask] == "Negative")))


def run(path):
    (x, y), results = load(path)
    train, rest = train_test_split(np.arange(len(x)), test_size=.4, stratify=y, random_state=27)
    val, test = train_test_split(rest, test_size=.5, stratify=y[rest], random_state=27)
    results["train"] = len(train)
    for name in ["word", "hybrid"]:
        word = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)
        char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3)
        features = word if name == "word" else FeatureUnion([("word", word), ("char", char)])
        model = make_pipeline(features, LogisticRegression(C=3, max_iter=500))
        model.fit(x[train], y[train])
        if model.classes_.tolist() != LABELS:
            raise ValueError("Unexpected class order")
        p = model.predict_proba(x[val])
        cutoff = tune(p[:, 0], y[val])
        results[name] = dict(cutoff=cutoff, validation=evaluate(p, y[val], cutoff),
                             test=evaluate(model.predict_proba(x[test]), y[test], cutoff))
    return model, cutoff, results


def route(model, cutoff, text):
    normalized = clean(text)
    if not normalized or model[0].transform([normalized]).nnz == 0:
        return "manual", None
    score = float(model.predict_proba([normalized])[0, 0])
    return ("priority" if score >= cutoff else "standard"), round(score, 4)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        model, cutoff, results = run(sys.argv[1])
        print(json.dumps(results, indent=2))
        for i, line in enumerate(sys.stdin, 1):
            print(i, *route(model, cutoff, line))
