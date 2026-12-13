"""Test exhibition management and artwork comparison."""

import pytest

from src.exhibition import Exhibition, compare_artworks
from src.models import Artwork


@pytest.fixture
def artworks():
    return [Artwork(1, "Water Lilies", "Claude Monet", "Paintings", "1900", "Oil", "French"),
            Artwork(2, "Landscape", "", "Prints"),
            Artwork(3, "Garden", "Claude Monet", "Paintings")]


def test_empty_exhibition():
    exhibition = Exhibition()
    assert exhibition.artworks() == []
    assert exhibition.summary() == {"total": 0, "classifications": {}, "artists": {}}
    assert exhibition.remove(99) is False


def test_add_and_reject_duplicate(artworks):
    exhibition = Exhibition()
    assert exhibition.add(artworks[0]) is True
    assert exhibition.add(artworks[0]) is False
    assert exhibition.add(Artwork(1, "Different title", "", "Prints")) is False
    assert exhibition.artworks() == [artworks[0]]


def test_remove_and_preserve_order(artworks):
    exhibition = Exhibition()
    for artwork in artworks:
        exhibition.add(artwork)
    assert exhibition.remove(2) is True
    assert exhibition.remove(2) is False
    assert exhibition.artworks() == [artworks[0], artworks[2]]
    assert exhibition.add(artworks[1]) is True
    assert exhibition.artworks() == [artworks[0], artworks[2], artworks[1]]


def test_summary_updates_after_removal(artworks):
    exhibition = Exhibition()
    for artwork in artworks:
        exhibition.add(artwork)
    assert exhibition.summary() == {"total": 3, "classifications": {"Paintings": 2, "Prints": 1},
                                    "artists": {"Claude Monet": 2, "Unknown artist": 1}}
    exhibition.remove(2)
    assert exhibition.summary() == {"total": 2, "classifications": {"Paintings": 2},
                                    "artists": {"Claude Monet": 2}}


def test_compare_metadata(artworks):
    rows = compare_artworks(artworks)
    assert [row["Object ID"] for row in rows] == [1, 2, 3]
    assert rows[0] == {"Object ID": 1, "Title": "Water Lilies", "Artist": "Claude Monet",
                       "Classification": "Paintings", "Date": "1900", "Medium": "Oil",
                       "Culture": "French", "URL": ""}
    assert rows[1]["Artist"] == "Unknown artist"
    assert rows[1]["Date"] == ""


def test_compare_requires_distinct_artworks(artworks):
    for selection in ([], [artworks[0]], [artworks[0], artworks[0]]):
        with pytest.raises(ValueError, match="at least two distinct artworks"):
            compare_artworks(selection)
