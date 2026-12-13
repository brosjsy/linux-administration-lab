"""Measure request-based availability using a synthetic access log."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path


def measure(statuses, target):
    if not 0 < target <= 100:
        raise ValueError("Target must be above 0 and at most 100")
    total = errors = 0
    for status in statuses:
        if not 100 <= status <= 599:
            raise ValueError("Invalid HTTP status")
        total += 1
        errors += status >= 500
    if not total:
        raise ValueError("No requests in interval")
    allowed = int(total * (100 - target) / 100)
    availability = Decimal(100) * (total - errors) / total
    return total, errors, availability, allowed - errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Decimal, default=Decimal("99.9"))
    parser.add_argument("--csv", type=Path, help="Local CSV with a status column")
    parser.add_argument("--recovered", action="store_true", help="Use the clean fixture")
    args = parser.parse_args()
    if args.csv and args.recovered:
        parser.error("Choose a CSV or the recovered fixture")
    if args.csv:
        with args.csv.open(newline="") as log:
            result = measure((int(row["status"]) for row in csv.DictReader(log)), args.target)
    else:
        result = measure([200] * 998 + ([200, 200] if args.recovered else [503, 503]), args.target)
    total, errors, availability, remaining = result
    print(f"requests={total} failures={errors} availability={availability:.3f}% remaining={remaining}")
    print("HOLD" if remaining < 0 else "WITHIN BUDGET")
    return int(remaining < 0)


if __name__ == "__main__":
    raise SystemExit(main())
