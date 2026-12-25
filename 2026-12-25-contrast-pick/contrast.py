"""Rank text colors against a solid background using WCAG 2.2 contrast."""
import argparse
import re


def normalize(color):
    if not re.fullmatch(r"#?(?:[a-fA-F0-9]{3}|[a-fA-F0-9]{6})", color):
        raise ValueError("Expected an opaque RGB hex color such as #145 or #114455")
    digits = color.lstrip("#").upper()
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return "#" + digits


def luminance(color):
    def linear(channel):
        x = channel / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    rgb = bytes.fromhex(normalize(color)[1:])
    return sum(linear(c) * w for c, w in zip(rgb, (0.2126, 0.7152, 0.0722)))


def rank(background, colors):
    base = luminance(background)
    scores = []
    for color in dict.fromkeys(map(normalize, colors)):
        other = luminance(color)
        ratio = (max(base, other) + 0.05) / (min(base, other) + 0.05)
        scores.append((color, ratio))
    return sorted(scores, key=lambda pair: pair[1], reverse=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("background")
    parser.add_argument("colors", nargs="*", help="Defaults to black and white")
    parser.add_argument("--large", action="store_true", help="Use large text thresholds")
    parser.add_argument("--aaa", action="store_true", help="Require AAA instead of AA")
    args = parser.parse_args()
    threshold = (4.5 if args.large else 7) if args.aaa else (3 if args.large else 4.5)
    try:
        scores = rank(args.background, args.colors or ["000", "fff"])
    except ValueError as error:
        parser.error(str(error))
    for color, ratio in scores:
        verdict = "PASS" if ratio >= threshold else "FAIL"
        print(f"{color}  {ratio:.2f}:1  {verdict}")
    return int(scores[0][1] < threshold)


if __name__ == "__main__":
    raise SystemExit(main())
