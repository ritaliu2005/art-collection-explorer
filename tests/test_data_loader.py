"""Test artwork validation and CSV loading."""

import csv

import pytest

from src.data_loader import clean_text, load_artworks, parse_artwork
from src.models import Artwork


FIELDS = ["Object ID", "Title", "Artist Display Name", "Classification",
          "Object Date", "Medium", "Culture", "Link Resource"]


def make_row(object_id="1", title=" Landscape ", category="Prints"):
    return dict(zip(FIELDS, [object_id, title, " Monet ", category,
                             " 1890 ", " Ink ", " French ", " https://example.org/1 "]))


def write_csv(path, rows, fields=FIELDS):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


@pytest.mark.parametrize("value, expected", [(None, ""), ("  ", ""), (" Monet ", "Monet")])
def test_clean_text(value, expected):
    assert clean_text(value) == expected


def test_parse_artwork_cleans_fields():
    assert parse_artwork(make_row()) == Artwork(
        1, "Landscape", "Monet", "Prints", "1890", "Ink", "French", "https://example.org/1")


def test_missing_text():
    artwork = parse_artwork({"Object ID": "2", "Classification": "Paintings"})
    assert artwork == Artwork(2, "Untitled", "", "Paintings")


@pytest.mark.parametrize("object_id, category", [("abc", "Prints"), ("0", "Prints"),
    ("-1", "Paintings"), ("", "Prints"), ("1", "Sculpture")])
def test_invalid_rows_are_skipped(object_id, category):
    assert parse_artwork(make_row(object_id, category=category)) is None


def test_load_filters_and_keeps_first_valid_record(tmp_path):
    path = tmp_path / "artworks.csv"
    write_csv(path, [make_row("9", category="Sculpture"), make_row("3", "First"),
                     make_row("3", "Duplicate"), make_row("bad"),
                     make_row("9", "Second", "Paintings")])
    artworks = load_artworks(path)
    assert [(a.object_id, a.title) for a in artworks] == [(3, "First"), (9, "Second")]


def test_missing_column(tmp_path):
    path = tmp_path / "incomplete.csv"
    write_csv(path, [], ["Object ID", "Title"])
    with pytest.raises(ValueError, match="missing required columns"):
        load_artworks(path)


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_artworks(tmp_path / "missing.csv")


@pytest.mark.parametrize("args", [(0, "Title", "Artist", "Prints"),
    (True, "Title", "Artist", "Prints"), (1, "", "Artist", "Prints"),
    (1, "Title", "Artist", "Sculpture"), (1, " Title ", "Artist", "Prints")])
def test_artwork_invariants(args):
    with pytest.raises(ValueError):
        Artwork(*args)
