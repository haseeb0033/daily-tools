"""Resize a recipe using exact fractions."""
import argparse
import re
from fractions import Fraction
from pathlib import Path


def amount(text):
    if not re.fullmatch(r"(?:[0-9]+ )?[0-9]+/[0-9]+|[0-9]+(?:\.[0-9]+)?", text):
        raise ValueError("expected a number, fraction or mixed number")
    try:
        value = sum(Fraction(part) for part in text.split())
    except ZeroDivisionError:
        raise ValueError("zero denominator") from None
    if value <= 0:
        raise ValueError("quantities must be positive")
    return value


def display(value):
    whole, remainder = divmod(value.numerator, value.denominator)
    if whole and remainder:
        return f"{whole} {remainder}/{value.denominator}"
    return str(value)


def scale(recipe, original, target):
    if original <= 0 or target <= 0:
        raise ValueError("serving counts must be positive")
    ratio = Fraction(target, original)
    totals = {}
    for line_no, line in enumerate(recipe.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = [part.strip() for part in line.split("|")]
        if len(fields) != 3 or not all(fields):
            raise ValueError(f"line {line_no} needs quantity | unit | ingredient")
        quantity, unit, name = fields
        try:
            scaled = amount(quantity) * ratio
        except ValueError as error:
            raise ValueError(f"line {line_no}: {error}") from None
        key = (unit, name)
        totals[key] = totals.get(key, 0) + scaled
    if not totals:
        raise ValueError("no ingredients found")
    return [f"{display(qty)} {unit} {name}" for (unit, name), qty in totals.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe", type=Path)
    parser.add_argument("original", type=int)
    parser.add_argument("target", type=int)
    args = parser.parse_args()
    try:
        lines = scale(args.recipe.read_text(encoding="utf-8-sig"), args.original, args.target)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(*lines, sep="\n")


if __name__ == "__main__":
    main()
