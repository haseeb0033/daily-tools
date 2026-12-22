"""Move SubRip subtitles by a signed number of milliseconds."""
import argparse
import re
from pathlib import Path

STAMP = r"[0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
TIMING = re.compile(rf"({STAMP})[ \t]+-->[ \t]+({STAMP})([ \t].*)?")


def milliseconds(stamp):
    hours, minutes, seconds, ms = map(int, re.split("[:,]", stamp))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + ms


def timestamp(value):
    seconds, ms = divmod(value, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def shift(text, offset):
    blocks = re.split(r"\n(?:[ \t]*\n)+", text.replace("\r\n", "\n").strip("\n"))
    result = []
    for n, block in enumerate(blocks, 1):
        lines = block.split("\n")
        if len(lines) < 3 or not lines[0].strip().isdigit():
            raise ValueError(f"Cue {n} needs a number, timing line and caption")
        match = TIMING.fullmatch(lines[1])
        if not match:
            raise ValueError(f"Invalid timing in cue {n}")
        start, end = (milliseconds(t) + offset for t in match.groups()[:2])
        if end <= start:
            raise ValueError(f"Nonpositive duration in cue {n}")
        if end <= 0:
            continue
        timing = f"{timestamp(max(0, start))} --> {timestamp(end)}{match[3] or ''}"
        result.append("\n".join([str(len(result) + 1), timing, *lines[2:]]))
    if not result:
        raise ValueError("All captions would disappear. Check the offset.")
    return "\n\n".join(result) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("offset_ms", type=int, help="Positive delays, negative advances")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = shift(args.source.read_text(encoding="utf-8-sig"), args.offset_ms)
        with args.output.open("x", encoding="utf-8", newline="\n") as output:
            output.write(result)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
