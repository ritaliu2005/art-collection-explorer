"""Search artworks using linear scanning or dictionary-based indexes."""

import re
from collections import defaultdict

from .models import Artwork


def tokenize(text: str) -> set[str]:
    """Return distinct case-insensitive words from text."""
    return set(re.findall(r"\w+", text.casefold()))


def linear_search(artworks: list[Artwork], artist: str = "",
                  title: str = "", classification: str = "") -> list[Artwork]:
    """Scan all records; require every query word and an exact category match."""
    artist_words = tokenize(artist)
    title_words = tokenize(title)
    category = classification.strip().casefold()
    return [artwork for artwork in artworks
            if (not category or artwork.classification.casefold() == category)
            and (not artist_words or artist_words <= tokenize(artwork.artist))
            and (not title_words or title_words <= tokenize(artwork.title))]


class ArtworkIndex:
    """Index artwork IDs by artist words, title words and classification.

    Invariants: IDs are unique, each posting contains only matching IDs,
    and search results follow the original collection order.
    """

    def __init__(self, artworks: list[Artwork]):
        self._artworks = {}
        self._positions = {}
        self._artists = defaultdict(set)
        self._titles = defaultdict(set)
        self._categories = defaultdict(set)
        for position, artwork in enumerate(artworks):
            object_id = artwork.object_id
            if object_id in self._artworks:
                raise ValueError("Duplicate artwork ID.")
            self._artworks[object_id] = artwork
            self._positions[object_id] = position
            for word in tokenize(artwork.artist):
                self._artists[word].add(object_id)
            for word in tokenize(artwork.title):
                self._titles[word].add(object_id)
            self._categories[artwork.classification.casefold()].add(object_id)

    def search(self, artist: str = "", title: str = "",
               classification: str = "") -> list[Artwork]:
        """Intersect matching ID sets, starting with the smallest set."""
        postings = []
        for word in tokenize(artist):
            postings.append(self._artists.get(word, set()))
        for word in tokenize(title):
            postings.append(self._titles.get(word, set()))
        category = classification.strip().casefold()
        if category:
            postings.append(self._categories.get(category, set()))
        if not postings:
            return list(self._artworks.values())
        postings.sort(key=len)
        matches = postings[0].copy()
        for posting in postings[1:]:
            matches.intersection_update(posting)
            if not matches:
                break
        return [self._artworks[i] for i in sorted(matches, key=self._positions.__getitem__)]
