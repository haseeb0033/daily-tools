# Recipe Scale

Turn a four-serving recipe into a shopping list for six. This local Python 3.8+ tool uses exact fractions and adds up repeated ingredients, including toppings. No packages to install.

## Try it

Run from this folder with the original serving count first and the desired count second.

```sh
python3 scale.py oats.txt 4 6
```

```text
2 1/4 cup rolled oats
3 cup milk
3/4 cup yogurt
3/4 cup blueberries
```

The [example](oats.txt) uses 1/3 cup of blueberries in the oats and 1/6 cup on top. Together that makes 1/2 cup for four people, or 3/4 cup for six.

## Use your own recipe

Create a UTF-8 text file with one quantity, unit and ingredient per line.

```text
1 1/2 | cup | flour
0.25 | tsp | salt
1/3 | cup | water
```

Use positive whole numbers for serving counts. Blank lines and comments starting with # are skipped. The tool combines only matching ingredient names and units after trimming spaces. Capitalization matters. Unit labels stay as written, so use the same label throughout.

Amounts scale linearly. Adjust indivisible items such as eggs by hand. The tool leaves the input file untouched.

Run `python3 -m unittest -v` to check the command, arithmetic and input validation.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-24-recipe-scale
```

## Visual walkthrough

![Recipe Scale: Recipe text, Exact fractions, Expected output](docs/workflow.svg)

*Illustration of documented CLI example, not a screenshot.*

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#recipe) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
