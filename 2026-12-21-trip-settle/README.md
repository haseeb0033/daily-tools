# Trip Settle

Work out who owes whom after a group trip, even when only some travelers shared each purchase. Runs locally with Python 3.8+ and the standard library. No accounts or payment services are involved.

## Try the example

Noor paid 30.00 for a ride shared by three friends. Ali paid 12.00 for lunch with Sam. Run this command from the project folder.

```sh
python3 settle.py trip.json
```

```text
Sam -> Noor  16.00
Ali -> Noor  4.00
```

Ali owes 10.00 for the ride and gets 6.00 back for Sam’s lunch. The tool combines those amounts into one payment of 4.00.

## Enter your expenses

Copy [trip.json](trip.json) and edit the list. Each entry represents one purchase.

```json
{"payer": "Noor", "amount": "10.00", "for": ["Ali", "Sam", "Noor"]}
```

- Use one currency per file and quote positive amounts with exactly two decimal places. Calculations use integer cents.
- List each beneficiary once. Include the payer only if they took a share. Names are case-sensitive.
- Shares are equal. Any remaining cents go to the first names in list order, so Ali pays 3.34 in the example above.
- The output is one valid settlement plan. It may take more transfers than the theoretical minimum. The tool never moves money.

Run `python3 -m unittest -v` to verify the example, rounding, cancellation, split payments and input validation.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-21-trip-settle
```

## Visual walkthrough

![Trip Settle: Expense JSON, Split in integer cents, Expected settlement](docs/workflow.svg)

*Illustration of documented CLI example • no payment is made.*

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#trip) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
