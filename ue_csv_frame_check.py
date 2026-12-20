"""Check whether a plain Unreal CSV Profiler capture has enough frame rows."""
import argparse
import csv
from pathlib import Path
import sys


def count_frames(source):
    rows = csv.reader(source, strict=True)
    header = next(rows, [])
    if not header or header[0].casefold() != "events" or len(header) < 2:
        raise ValueError("expected an EVENTS header with at least one stat")
    count, repeated, metadata = 0, False, False
    width = len(header)
    for row in rows:
        if not row or not any(row):
            continue
        if metadata:
            raise ValueError(f"line {rows.line_num}: unexpected data after metadata")
        if row[0].startswith("[") and row[0].endswith("]") and len(row) % 2 == 0 and all(
            key.startswith("[") and key.endswith("]") for key in row[::2]
        ):
            tags = dict(zip(row[::2], row[1::2]))
            if tags.get("[HasHeaderRowAtEnd]") == "1" and not repeated:
                raise ValueError("metadata declares a trailing header, but none was found")
            metadata = True
            continue
        if repeated:
            raise ValueError(f"line {rows.line_num}: unexpected data after repeated header")
        if row[0].casefold() == "events" and row[:len(header)] == header:
            if len(row) != width:
                raise ValueError(f"line {rows.line_num}: final header does not match frame width")
            repeated = True
            continue
        if len(row) < width:
            raise ValueError(f"line {rows.line_num}: expected at least {width} cells, got {len(row)}")
        width = len(row)
        count += 1
    if width > len(header) and not repeated:
        raise ValueError("new stat columns require a matching final header")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--min-frames", type=int, required=True)
    args = parser.parse_args()
    if args.min_frames < 1:
        parser.error("--min-frames must be positive")
    try:
        with args.capture.open(encoding="utf-8-sig", newline="") as source:
            count = count_frames(source)
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        print(f"{args.capture}: {exc}", file=sys.stderr)
        return 2
    missing = max(0, args.min_frames - count)
    print(f"{count} frame rows; minimum {args.min_frames}; short by {missing}")
    return int(missing > 0)


if __name__ == "__main__":
    sys.exit(main())
