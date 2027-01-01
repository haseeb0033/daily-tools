# Steel Defect Review Queue

**Which steel inspection records need a second look first?** This ANN study ranks records for human review using 27 measurements of already detected faults. A quality team evaluating inspection tools in Pakistan could use the workflow to prototype a review desk. The data does not establish performance in a Pakistani mill.

<img src="demo.png" width="320" alt="Three synthetic records in priority order, showing invalid steel flags, an uncertain prediction and a suggested label">

The [offline demo](queue.html) uses three invented records from [example.csv](example.csv). Download the HTML and open it locally. #002 has conflicting steel flags and never reaches the model. #001 has competing labels. #003 has a suggested label that still needs verification. Scores are uncalibrated. No record is cleared for production.

## What the experiment found

On the 389 held-out records, the random forest was stronger. The neural network missed the validation target on new data, with 38 wrong suggestions out of 222. That is why every suggestion stays visible to the reviewer.

| Model | Macro F1 | Accuracy | Suggested | Sent for manual classification | Correct among suggested |
|---|---:|---:|---:|---:|---:|
| MLP | 0.7053 | 70.95% | 222 (57.07%) | 167 | 184/222 (82.88%) |
| Random forest | 0.7560 | 74.81% | 236 (60.67%) | 153 | 210/236 (88.98%) |

The first two metrics cover **all** test rows, including abstentions. The ANN recovered 5 of 11 Dirtiness cases versus 8 for the forest. Such small counts make minority-class estimates unstable. [Raw results](metrics.json) include per-class recall, split counts and confusion matrices with true classes in rows and predictions in columns.

## Reproduce on CPU

Use Python 3.12 in this folder. The public archive is downloaded separately. No API key or GPU is needed.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
curl -fL https://archive.ics.uci.edu/static/public/198/steel+plates+faults.zip -o steel.zip
python -m unittest -v
python steel.py steel.zip example.csv
```

The rebuild test compares fresh predictions with the checked-in aggregate counts. Run tests before replacing those results. Each run retrains both models and overwrites metrics.json and queue.html. To evaluate your own batch, replace example.csv in the command with a local CSV using its exact header and feature definitions. Keep private inputs and outputs out of Git. A bad header stops processing. Malformed measurements go to the front of the queue. Structural checks cannot detect every physically implausible value.

## Evaluation design

1. Verify the archive digest and schema. Inspect all 1,941 rows for finite values, valid one-hot labels, steel flags and geometry. Reject repeated feature vectors even if labels disagree. The archive contained zero exact feature duplicates.
2. Only six label transitions occur in the entire file. A sequential split would isolate classes. Strip the seven target flags and shuffle with stratification and seed 42 into 1,164 training, 388 validation and 389 test rows. Row order and IDs never enter either model.
3. Fit a training-only standard scaler and a 64/32 ReLU MLP with Adam and internal early stopping. Compare with 300 random forest trees on the same training partition. The queue demonstrates the ANN regardless of which wins.
4. For each model, choose the lowest observed maximum score giving at least 90% validation accuracy among at least 30 suggestions, retaining ties. Otherwise abstain everywhere. The MLP cutoff was 0.70115 (190/211 correct), the forest cutoff 0.59333 (217/241). Freeze cutoffs before scoring the test set. Neither attained 90% there.

One split cannot establish reliability across mills or production lots. No coil grouping identifiers are provided, so correlated observations may cross partitions. There is no healthy class, raw imagery or severity label. Before any operational trial, collect local lot identifiers, evaluate on unseen lots, assess calibration and set error costs with inspectors.

## Source and authorship

M. Buscema, S. Terzi and W. Tastle (2010), [Steel Plates Faults](https://doi.org/10.24432/C5J88N), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The pipeline converts one-hot targets to indices and publishes aggregate results. The archive order is Pastry, Z_Scratch, K_Scatch, Stains, Dirtiness, Bumps, Other_Faults. K_Scatch follows the original archive spelling. Synthetic examples were excluded from training and evaluation.

OpenAI Codex assisted with implementation, documentation, testing and running the experiment. This is a reproducible portfolio study, with no claim of industrial deployment.

## Get started

Clone the collection and open this project folder before running the commands above:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-26-steel-review
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell instead: .venv\\Scripts\\Activate.ps1
```

Then follow the local installation and run instructions above. The existing image is part of the documented synthetic demonstration; the evaluation is not a field-performance guarantee.

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#steel) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
