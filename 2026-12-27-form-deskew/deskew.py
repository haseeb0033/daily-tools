"""Conservative small-angle correction for single-page form scans."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, ImageFilter


def ink(image):
    im = ImageOps.exif_transpose(image).convert("L")
    im.thumbnail((1000, 1000))
    bg = im.filter(ImageFilter.GaussianBlur(10))
    mask = np.asarray(bg, dtype=float) - np.asarray(im) > 32
    # Remove long form rules and border bands.
    mask[mask.mean(1) > .55, :] = False
    mask[:, mask.mean(0) > .55] = False
    return mask


def vote(mask):
    y, x = np.nonzero(mask)
    if len(x) < 250 or np.ptp(x) < mask.shape[1] * .35:
        return None
    stride = max(1, len(x) // 15000)
    x, y = x[::stride], y[::stride]

    def energy(angle):
        a = np.radians(angle)
        bins = np.rint(y * np.cos(a) - x * np.sin(a)).astype(int)
        profile = np.bincount(bins - bins.min()).astype(float)
        return profile @ profile

    coarse = np.arange(-15, 16)
    scores = np.array([energy(a) for a in coarse])
    peak = coarse[scores.argmax()]
    if abs(peak) == 15 or scores.max() < 1.18 * np.median(scores):
        return None
    return float(max(np.linspace(peak - 1, peak + 1, 21), key=energy))


def estimate(image):
    mask = ink(image)
    angles = [a for band in np.array_split(mask, 3) if (a := vote(band)) is not None]
    if len(angles) < 2 or np.ptp(angles) > 1.5:
        return None
    return round(float(np.median(angles)), 2)


def correct(image, angle):
    return ImageOps.exif_transpose(image).convert("RGB").rotate(
        angle, resample=Image.Resampling.BICUBIC, expand=True, fillcolor="white")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with Image.open(args.source) as image:
        angle = estimate(image)
        if angle is None:
            cli.exit(2, "Manual review required. No file written.\n")
        with args.output.open("xb") as out:
            correct(image, angle).save(out, format="PNG")
        print(f"Applied {angle:+.2f} degrees")


if __name__ == "__main__":
    main()
