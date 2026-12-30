"""Prepare Spoolstead label-generation requests locally. No network or credentials."""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
COLUMNS = ("request_id", "part_number", "serial_number", "revision")
# Conservative bounds for the fixed 3 x 2 example layout.
FORMAT = {
    "request_id": r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}",
    "part_number": r"[A-Za-z0-9._-]{1,12}",
    "serial_number": r"[A-Za-z0-9._-]{1,16}",
    "revision": r"[A-Za-z0-9._-]{1,2}",
}


def prepare(stream):
    rows = csv.DictReader(stream, strict=True)
    headers = rows.fieldnames or []
    if sorted(headers) != sorted(COLUMNS):
        raise ValueError("Expected exactly these columns: " + ", ".join(COLUMNS))
    unique = {}
    skipped = 0
    for row in rows:
        if None in row:
            raise ValueError(f"Line {rows.line_num} has extra values")
        for column in COLUMNS:
            if not re.fullmatch(FORMAT[column], row[column] or ""):
                raise ValueError(f"Line {rows.line_num} has an invalid {column}")
        key = row["request_id"]
        body = {
            "template": "product-identification",
            "version": 1,
            "printer": "proof-bench",
            "fields": {field: row[field] for field in COLUMNS[1:]},
        }
        if key in unique:
            if unique[key]["body"] != body:
                raise ValueError(
                    f"Line {rows.line_num} changes data for an existing request_id"
                )
            skipped += 1
            continue
        unique[key] = {
            "method": "POST",
            "path": "/v1/labels",
            "headers": {"Idempotency-Key": key, "Content-Type": "application/json"},
            "body": body,
        }
    if not unique:
        raise ValueError("The CSV contains no work orders")
    return {"requests": list(unique.values()), "duplicate_rows_skipped": skipped}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv", type=Path, nargs="?", default=ASSETS / "work-orders.csv")
    args = cli.parse_args()
    try:
        with args.csv.open("r", encoding="utf-8-sig", newline="") as stream:
            batch = prepare(stream)
    except (csv.Error, OSError, ValueError) as exc:
        print(f"No requests prepared. {exc}", file=sys.stderr)
        return 1
    print(json.dumps(batch, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
