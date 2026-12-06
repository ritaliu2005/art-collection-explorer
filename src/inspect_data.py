"""Inspect the Met dataset's fields, record count, and classifications."""

import csv
from collections import Counter
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "MetObjects.csv"


def main():
    classifications = Counter()
    total = 0

    with DATA_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        fields = reader.fieldnames or []

        if "Classification" not in fields:
            raise ValueError("CSV is missing the Classification column.")

        print("Available fields:")
        print(", ".join(fields))

        for row in reader:
            total += 1
            category = row["Classification"].strip() or "(missing)"
            classifications[category] += 1

    print(f"\nTotal records: {total:,}")
    print("\n20 most common classifications:")
    for category, count in classifications.most_common(20):
        print(f"  {category}: {count:,}")


if __name__ == "__main__":
    main()