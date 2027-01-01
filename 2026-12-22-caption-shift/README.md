# Caption Shift

Fix subtitles that appear consistently early or late. This local Python 3.8+ tool shifts every cue in a numbered UTF-8 SubRip file. It needs no video file or third-party packages.

## Try it

If speech starts 750 milliseconds before the captions, move the captions earlier.

```sh
python3 shift.py example.srt -750 earlier.srt
```

The first caption now starts at zero because its adjusted start would be negative.

```text
1
00:00:00,000 --> 00:00:01,250
Welcome to the workshop.
```

If captions appear half a second too early, delay them instead.

```sh
python3 shift.py example.srt 500 later.srt
```

Use a new output filename each time. Existing files are never overwritten. Cues ending at or before zero are dropped and remaining cues are renumbered. Invalid timing or an offset that removes every cue stops the command before output is created.

This corrects a constant offset. If the gap grows throughout playback, check the video and subtitle frame rates. Output uses UTF-8 and LF line endings.

Run `python3 -m unittest -v` from this directory to test timing, multilingual text and file protection.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-22-caption-shift
```

## Visual walkthrough

![Caption Shift: SRT input, Shift timestamps, Expected output](docs/workflow.svg)

*Illustration of documented CLI example, not a screenshot.*

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#caption) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
