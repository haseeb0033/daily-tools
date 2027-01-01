# Contrast Pick

Choose a readable text color for a button, label or page. This offline Python 3.8+ utility ranks your palette by [WCAG 2.2 contrast](https://www.w3.org/TR/WCAG22/#contrast-minimum). It uses only the standard library.

## Try two close grays

Pass the background first, followed by candidate text colors.

```sh
python3 contrast.py fff 777 767676
```

```text
#767676  4.54:1  PASS
#777777  4.48:1  FAIL
```

Darkening each channel by one step brings this label above the 4.5 minimum for normal AA text. Decisions use the unrounded ratio.

## Check a button

```sh
python3 contrast.py 145642
python3 contrast.py 145642 fff eee --aaa
```

Omit the candidates to compare black and white. Use three or six hex digits. Quote any leading hash in a shell.

| Text | AA | AAA with `--aaa` |
| --- | --- | --- |
| Normal | 4.5 | 7 |
| Large with `--large` | 3 | 4.5 |

Large means at least 18 pt regular or 14 pt bold. Use opaque sRGB colors on solid backgrounds. This checks a color pair only. Images, transparency and other accessibility requirements need separate review.

Exit status 0 means at least one candidate passes, 1 means none pass and 2 indicates invalid input. To check a required pair in CI, supply exactly one candidate.

Run `python3 -m unittest -v` from this directory.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-25-contrast-pick
```

## Visual walkthrough

![Contrast Pick: Colors, Compute WCAG ratio, Expected output](docs/workflow.svg)

*Illustration of documented CLI example, not full accessibility audit.*

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#contrast) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
