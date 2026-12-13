"""Manage a personal exhibition and compare selected artworks."""

from collections import Counter

from .models import Artwork


class Exhibition:
    """Store selected artworks in insertion order without duplicate IDs.

    Invariant: every dictionary key equals its artwork's unique object ID.
    """

    def __init__(self):
        self._artworks: dict[int, Artwork] = {}

    def add(self, artwork: Artwork) -> bool:
        """Add an artwork; return False if it is already present."""
        if artwork.object_id in self._artworks:
            return False
        self._artworks[artwork.object_id] = artwork
        return True

    def remove(self, object_id: int) -> bool:
        """Remove an artwork; return False if the ID is absent."""
        return self._artworks.pop(object_id, None) is not None

    def artworks(self) -> list[Artwork]:
        """Return selected artworks in insertion order."""
        return list(self._artworks.values())

    def summary(self) -> dict:
        """Return collection size and counts by classification and artist."""
        return {
            "total": len(self._artworks),
            "classifications": dict(Counter(a.classification for a in self._artworks.values())),
            "artists": dict(Counter(a.artist or "Unknown artist" for a in self._artworks.values())),
        }


def compare_artworks(artworks: list[Artwork]) -> list[dict]:
    """Return comparable metadata for at least two distinct artworks."""
    if len({a.object_id for a in artworks}) != len(artworks) or len(artworks) < 2:
        raise ValueError("Select at least two distinct artworks.")
    return [{"Object ID": a.object_id, "Title": a.title,
             "Artist": a.artist or "Unknown artist",
             "Classification": a.classification,
             "Date": a.object_date, "Medium": a.medium,
             "Culture": a.culture, "URL": a.object_url} for a in artworks]
