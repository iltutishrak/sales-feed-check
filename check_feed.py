"""Compare a store's expected daily record counts with its received sales feed."""
import argparse
import csv
import sys
from collections import Counter
from datetime import date
from pathlib import Path


def read_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: expected columns {', '.join(required)}")
        for row in reader:
            values = [str(row.get(field) or "").strip() for field in required]
            if not all(values):
                raise ValueError(f"{path}:{reader.line_num}: empty required field")
            store, day, value = values
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError(f"{path}:{reader.line_num}: use YYYY-MM-DD")
            yield (store, day), value


def audit(manifest, feed):
    expected = {}
    for key, value in read_rows(manifest, ("store", "date", "expected_records")):
        count = int(value)
        if count < 0 or key in expected:
            raise ValueError(f"Invalid or duplicate manifest entry: {key}")
        expected[key] = count

    received = Counter()
    seen = set()
    for key, sale_id in read_rows(feed, ("store", "date", "sale_id")):
        if (key, sale_id) in seen:
            raise ValueError(f"Duplicate sale ID {sale_id} for {key}")
        seen.add((key, sale_id))
        received[key] += 1

    for key in sorted(expected.keys() | received.keys()):
        actual = received[key]
        target = expected.get(key)
        if target is None:
            status = "UNEXPECTED"
        elif actual == target:
            status = "OK"
        elif actual == 0:
            status = "MISSING"
        elif actual < target:
            status = "PARTIAL"
        else:
            status = "EXCESS"
        yield (*key, target, actual, status)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("feed", type=Path)
    args = parser.parse_args()
    try:
        rows = list(audit(args.manifest, args.feed))
    except (ValueError, OSError, csv.Error) as error:
        parser.exit(2, f"Input error: {error}\n")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("store", "date", "expected", "received", "status"))
    writer.writerows(rows)
    return int(any(row[-1] != "OK" for row in rows))


if __name__ == "__main__":
    sys.exit(main())
