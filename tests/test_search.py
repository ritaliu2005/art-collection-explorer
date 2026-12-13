"""Test linear and indexed search against independently expected results."""

import pytest

from src.models import Artwork
from src.search import ArtworkIndex, linear_search, tokenize


@pytest.fixture
def artworks():
    return [Artwork(30, "River Landscape", "Claude Monet", "Paintings"),
            Artwork(10, "River Landscape", "Claude Monet", "Prints"),
            Artwork(40, "River", "Claude Monet", "Prints"),
            Artwork(20, "River Landscape", "Edouard Manet", "Prints"),
            Artwork(50, "Riverside Landscape", "Monetson", "Prints"),
            Artwork(60, "Untitled", "", "Prints")]


def test_tokenize():
    assert tokenize("River, RIVER! Café") == {"river", "café"}


@pytest.mark.parametrize("query, expected", [
    ({}, [30, 10, 40, 20, 50, 60]),
    ({"artist": " MONET "}, [30, 10, 40]),
    ({"artist": "mon"}, []),
    ({"title": "landscape river"}, [30, 10, 20]),
    ({"classification": " prints "}, [10, 40, 20, 50, 60]),
    ({"artist": "claude monet", "title": "river landscape", "classification": "Prints"}, [10]),
    ({"title": "river absent"}, []),
    ({"classification": "Sculpture"}, []),
    ({"artist": "   "}, [30, 10, 40, 20, 50, 60]),
])
def test_search_matches_expected(artworks, query, expected):
    scan = linear_search(artworks, **query)
    indexed = ArtworkIndex(artworks).search(**query)
    assert [a.object_id for a in scan] == expected
    assert [a.object_id for a in indexed] == expected
    assert indexed == scan


def test_repeated_queries_do_not_change_index(artworks):
    index = ArtworkIndex(artworks)
    assert [a.object_id for a in index.search(artist="Monet", title="Landscape")] == [30, 10]
    assert [a.object_id for a in index.search(artist="Monet")] == [30, 10, 40]


def test_empty_collection():
    assert linear_search([], title="river") == []
    assert ArtworkIndex([]).search(title="river") == []
    assert ArtworkIndex([]).search() == []


def test_duplicate_ids_rejected(artworks):
    with pytest.raises(ValueError, match="Duplicate artwork ID"):
        ArtworkIndex([artworks[0], artworks[0]])
