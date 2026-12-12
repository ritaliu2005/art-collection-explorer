"""Load and clean paintings and prints from the Met Open Access CSV."""

from __future__ import annotations

import csv
from pathlib import Path

from .models import Artwork


DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "MetObjects.csv"
CLASSIFICATIONS = {"Paintings", "Prints"}
REQUIRED_FIELDS = {
    "Object ID", "Title", "Artist Display Name", "Classification",
    "Object Date", "Medium", "Culture", "Link Resource",
}


def clean_text(value: str | None) -> str:
    """Strip surrounding whitespace and normalize missing text to an empty string."""
    return value.strip() if value else ""


def parse_artwork(row: dict[str, str]) -> Artwork | None:
    """Convert an eligible row to an Artwork, or skip unsupported/invalid rows."""
    classification = clean_text(row.get("Classification"))
    if classification not in CLASSIFICATIONS:
        return None

    try:
        object_id = int(clean_text(row.get("Object ID")))
    except ValueError:
        return None
    if object_id <= 0:
        return None

    return Artwork(
        object_id=object_id,
        title=clean_text(row.get("Title")) or "Untitled",
        artist=clean_text(row.get("Artist Display Name")),
        classification=classification,
        object_date=clean_text(row.get("Object Date")),
        medium=clean_text(row.get("Medium")),
        culture=clean_text(row.get("Culture")),
        object_url=clean_text(row.get("Link Resource")),
    )


def load_artworks(path: str | Path = DATA_PATH) -> list[Artwork]:
    """Read the CSV and return unique, eligible artworks in source order.

    Keep the first valid record for each object ID. Skip records with invalid
    IDs or unsupported classifications. Missing optional text remains empty.
    Raise an error if the file is missing or its required columns are absent.
    """
    artworks = []
    seen_ids = set()

    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing = REQUIRED_FIELDS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

        for row in reader:
            artwork = parse_artwork(row)
            if artwork is None or artwork.object_id in seen_ids:
                continue
            artworks.append(artwork)
            seen_ids.add(artwork.object_id)

    return artworks


def main():
    """Print a brief summary to verify that the dataset loads correctly."""
    artworks = load_artworks()
    print(f"Total artworks loaded: {len(artworks):,}")
    for classification in sorted(CLASSIFICATIONS):
        count = sum(artwork.classification == classification for artwork in artworks)
        print(f"{classification}: {count:,}")
    if artworks:
        example = artworks[0]
        print(f"Example: {example.title} by {example.artist or 'Unknown artist'}")


if __name__ == "__main__":
    main()
