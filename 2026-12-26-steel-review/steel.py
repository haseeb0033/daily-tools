"""Rebuild the benchmark and render a local inspector queue."""
import argparse
import csv
import hashlib
import html
import json
import zipfile
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

SEED = 42
LABELS = "Pastry Z_Scratch K_Scatch Stains Dirtiness Bumps Other_Faults".split()
DIGEST = "cb8eb9859198b63f053e443513036b401746fa517ef58bd17c846c6741c93919"


def audit(data):
    if data.shape != (1941, 34) or not np.isfinite(data).all():
        raise ValueError("Unexpected shape or nonfinite values")
    x, labels = data[:, :27], data[:, 27:]
    if not (np.isin(labels, [0, 1]).all() and (labels.sum(1) == 1).all()):
        raise ValueError("Invalid one-hot target")
    if len(np.unique(x, axis=0)) != len(x):
        raise ValueError("Repeated features, including possible conflicting labels")
    return x, labels.argmax(1)


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected UCI archive")
    with zipfile.ZipFile(path) as archive:
        names = archive.read("Faults27x7_var").decode().split()
        if names[27:] != LABELS or len(set(names)) != 34:
            raise ValueError("Schema changed")
        x, y = audit(np.loadtxt(archive.open("Faults.NNA")))
    return names[:27], x, y


def split(y):
    train, rest = train_test_split(np.arange(len(y)), test_size=.4,
                                   random_state=SEED, stratify=y)
    val, test = train_test_split(rest, test_size=.5, random_state=SEED, stratify=y[rest])
    return train, val, test


def threshold(prob, truth):
    # Maximize coverage subject to 90% empirical correctness and >=30 suggestions.
    scores = prob.max(1)
    correct = prob.argmax(1) == truth
    for t in np.unique(scores):
        mask = scores >= t
        if mask.sum() >= 30 and correct[mask].mean() >= .90:
            return float(t)
    return 1.01


def metrics(p, y, cutoff):
    pred = p.argmax(1)
    keep = p.max(1) >= cutoff
    report = classification_report(y, pred, labels=range(7), target_names=LABELS,
                                   output_dict=True, zero_division=0)
    return dict(n=len(y), macro_f1=report["macro avg"]["f1-score"], accuracy=report["accuracy"],
                suggested=int(keep.sum()), coverage=float(keep.mean()),
                mistakes=int((keep & (pred != y)).sum()),
                selective_accuracy=float((pred[keep] == y[keep]).mean()) if keep.any() else None,
                recall={k: report[k]["recall"] for k in LABELS},
                confusion=confusion_matrix(y, pred, labels=range(7)).tolist())


def fit(x, y):
    tr, va, te = split(y)
    models = {
        "MLP": make_pipeline(StandardScaler(), MLPClassifier(
            hidden_layer_sizes=(64, 32), early_stopping=True, n_iter_no_change=25,
            max_iter=500, random_state=SEED)),
        "Forest": RandomForestClassifier(n_estimators=300, random_state=SEED)
    }
    results = {}
    for name, model in models.items():
        model.fit(x[tr], y[tr])
        p = model.predict_proba(x[va])
        cutoff = threshold(p, y[va])
        results[name] = dict(cutoff=cutoff, validation=metrics(p, y[va], cutoff))
    for name, model in models.items():
        results[name]["test"] = metrics(model.predict_proba(x[te]), y[te], results[name]["cutoff"])
    return models["MLP"], results, te


def parse(row):
    if len(row) != 27:
        raise ValueError("Expected 27 measurements")
    a = np.asarray(row, dtype=float)
    if not np.isfinite(a).all():
        raise ValueError("Missing or nonfinite value")
    if tuple(a[11:13]) not in [(1, 0), (0, 1)]:
        raise ValueError("Invalid steel flags")
    if a[0] >= a[1] or a[2] >= a[3] or a[8] > a[9] or a[4] <= 0:
        raise ValueError("Check geometry or brightness")
    return a


def route(rows, model, cutoff):
    cards = []
    for i, row in enumerate(rows, 1):
        try:
            a = parse(row)
        except ValueError:
            cards.append((0, 0, i, "Invalid · inspect source", "Check fields, flags and bounds"))
            continue
        p = model.predict_proba([a])[0]
        best, second = p.argsort()[-2:][::-1]
        suggest = int(p[best] >= cutoff)
        status = "Suggested · verify" if suggest else "Uncertain · manual review"
        detail = " / ".join(f"{LABELS[j]} {p[j]:.1%}" for j in [best, second])
        cards.append((1 + suggest, float(p[best]), i, status, detail))
    return sorted(cards)


def render(cards):
    body = []
    for kind, _, i, status, detail in cards:
        body.append(f'<article class="c{kind}"><small>#{i:03} · {status}</small>'
                    f'<p>{html.escape(detail)}</p></article>')
    return """<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Steel defect review</title>
<style>body{margin:24px auto;padding:0 16px;max-width:550px;background:#102331;
color:#f4fafc;font:16px/1.5 system-ui}article{padding:14px;margin:12px 0;
border-left:4px solid #ffbe61;background:#1b3749;border-radius:6px}
.c0{border-color:#ff8087}.c2{border-color:#64e7c5}small{color:#d7e6f1}
p{margin:4px 0}h1{line-height:1.1}</style>
<small>QUALITY LAB / ANN</small><h1>Steel defect review</h1>
<p>Check every record. Scores rank candidates. No clearance decisions.</p>
<p>Data row numbers exclude the header. Invalid rows appear first.</p>""" + "".join(body)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    cli.add_argument("batch")
    args = cli.parse_args()
    names, x, y = load(args.archive)
    for row in x:
        parse(row)
    with open(args.batch, encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != names:
            cli.error("Use the exact feature-only header in example.csv")
        rows = list(reader)
    if not rows:
        cli.error("Empty batch")
    with threadpool_limits(limits=1):
        model, results, test = fit(x, y)
        cards = route(rows, model, results["MLP"]["cutoff"])
    report = dict(counts=np.bincount(y).tolist(), transitions=int((np.diff(y) != 0).sum()),
                  split_counts=[np.bincount(y[idx]).tolist() for idx in split(y)], models=results)
    Path("metrics.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    Path("queue.html").write_text(render(cards), encoding="utf-8")


if __name__ == "__main__":
    main()
