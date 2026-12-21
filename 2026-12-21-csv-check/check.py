"""Validate CSV exports without printing potentially sensitive field values."""
import argparse
import csv
import sys


def audit(stream, key=None):
    rows = csv.reader(stream, strict=True)
    header = next(rows, [])
    if not header or any(not name.strip() for name in header):
        yield "Missing or empty column name"
        return
    if len({name.strip() for name in header}) != len(header):
        yield "Duplicate column name"
        return
    if key is not None and key not in header:
        yield "Key column missing"
        return
    index = header.index(key) if key is not None else None
    seen = set()
    for number, row in enumerate(rows, 2):
        if len(row) != len(header):
            yield f"Record {number} has field count {len(row)}, expected {len(header)}"
            continue
        if index is not None:
            value = row[index].strip()
            if not value:
                yield f"Record {number} has an empty key"
            elif value in seen:
                yield f"Record {number} repeats a key"
            seen.add(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--key", help="Column requiring unique nonblank values")
    args = parser.parse_args()
    errors = 0
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            for issue in audit(stream, args.key):
                print(issue)
                errors += 1
    except (OSError, UnicodeError, csv.Error) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(f"{errors} issues")
    return int(errors > 0)


if __name__ == "__main__":
    sys.exit(main())
