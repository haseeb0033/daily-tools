# Form Deskew

Straighten text on a tilted stock receipt before OCR. A shop digitizing PKR inventory sheets can keep the original, inspect the corrected PNG and set uncertain pages aside. This is a classical computer vision preprocessing milestone.

![Synthetic shaded stock receipt with tilted lines and the corrected result](comparison.png)

## Run locally

Use Python 3.12 in a fresh virtual environment. The first three commands need no external data. The final command accepts your own single-page scan and a fresh output filename.

```sh
python -m pip install -r requirements.txt
python benchmark.py
python -m unittest -v
python deskew.py receipt.jpg straight.png
```

The benchmark regenerates the comparison image. To try the CLI with an invented input, first run `python -c "from benchmark import form; form(9.8, 2).save('receipt.jpg')"`. A weak or inconsistent estimate exits with code 2 and writes nothing. Existing output files are protected.

## Why measure text lines separately?

The principal axis of ink can follow the layout of a tall table. Instead, estimate local background with Gaussian smoothing, threshold dark strokes and suppress dense horizontal and vertical rules. Divide the image into thirds. In each band, project ink coordinates onto candidate row axes and maximize the sum of squared row counts. Aligned text concentrates ink into fewer rows.

Search ±15° in 1° steps, refine around the best angle at 0.1° intervals and discard weak or boundary peaks. Require two or more votes within a 1.5° total spread. Apply their median to the full-resolution EXIF-oriented image with bicubic interpolation and an expanded white canvas.

## Synthetic geometry check

Nine known angles from −12° to +12° across plain, ruled and shaded noisy versions of one generated receipt. Seed 27. All 27 cases received estimates. Mean absolute residual angle on these same cases was measured as follows.

| Method | Mean absolute error |
|---|---:|
| Leave unchanged | 6.133° |
| Principal component of ink, modulo 90° | 2.323° |
| Three-band projection | 0.019° |

The error is the absolute sum of injected rotation and proposed correction. Five tests cover blank pages, excessive tilt, conflicting bands, correction and file handling. All fixtures come from the original generator with Pillow’s built-in font. No customer documents, training or external dataset.

**Limits** — Repeated layout and digitally rotated text make this a controlled check. It establishes neither real camera accuracy nor OCR improvement. Curved receipts, perspective, handwriting, mixed orientations and decorative lines can fool consensus. Check results manually. A field evaluation would need varied devices and stores, labeled angles and OCR transcripts.

**Demo** — Show the shaded receipt beside its correction. Explain how three bands vote. Run the conflicting-band test to show why a page can go to manual inspection. OpenAI Codex assisted the implementation, tests and documentation.

## Get started

Clone the collection and open this project folder before running the commands above:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-27-form-deskew
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell instead: .venv\\Scripts\\Activate.ps1
```

Then follow the local installation and run instructions above. The existing image is part of the documented synthetic demonstration; the evaluation is not a field-performance guarantee.

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#deskew) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
