"""Data model for artworks in the Met collection."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Artwork:
    """Represent one artwork from the collection.

    Invariants:
        object_id is a positive integer.
        classification is either Paintings or Prints.
        title is nonempty; missing titles use "Untitled".
        Optional text fields are stripped and use an empty string when missing.
    """

    object_id: int
    title: str
    artist: str
    classification: str
    object_date: str = ""
    medium: str = ""
    culture: str = ""
    object_url: str = ""

    def __post_init__(self):
        if type(self.object_id) is not int or self.object_id <= 0:
            raise ValueError("Object ID must be a positive integer.")
        if self.classification not in {"Paintings", "Prints"}:
            raise ValueError("Unsupported artwork classification.")
        if not self.title.strip():
            raise ValueError("Artwork title cannot be empty.")
        for value in (self.title, self.artist, self.object_date, self.medium,
                      self.culture, self.object_url):
            if value != value.strip():
                raise ValueError("Artwork text must not have surrounding whitespace.")
