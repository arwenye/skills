"""Compare the number of trial JSON files with the protocol's expected total."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("protocol", type=Path)
    parser.add_argument("cells", type=Path)
    args = parser.parse_args()

    try:
        protocol = json.loads(args.protocol.read_text(encoding="utf-8"))
        expected = protocol["design"]["expected_cells"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(f"cannot read design.expected_cells: {exc}")
    if type(expected) is not int or expected <= 0:
        parser.error("design.expected_cells must be a positive integer")
    if not args.cells.is_dir():
        parser.error(f"trial directory does not exist: {args.cells}")

    actual = sum(path.is_file() for path in args.cells.rglob("*.json"))
    complete = actual == expected
    status = "OK" if complete else "MISMATCH"
    print(f"{status}: expected {expected} trial JSON files, found {actual}")
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
