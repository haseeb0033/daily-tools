# CSV Check

Catch broken exports before importing data into a database. This local Python 3.8+ command checks headers and field counts. Supply a key to catch blank and repeated identifiers.

    python3 check.py example.csv --key id

    Record 3 repeats a key
    Record 4 has field count 1, expected 2
    2 issues

Use UTF-8 comma-separated files. Quoted commas and multiline values work. Record numbers include the header. Key comparison trims surrounding whitespace and preserves case and leading zeros. Key checks store unique keys in memory.

Exit codes are 0 for clean data, 1 for validation issues and 2 for read, parsing or argument errors. Run tests with `python3 -m unittest`.

Header checks flag names that differ only by surrounding whitespace. Use the exact header spelling for `--key`.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-21-csv-check
```

## Visual walkthrough

![CSV Check: CSV file, Validate input, Expected terminal output](docs/workflow.svg)

*Illustration of documented CLI example, not a screenshot.*

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#csv) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
