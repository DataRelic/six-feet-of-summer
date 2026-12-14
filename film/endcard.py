"""Time and storage shared by the end-title artist, conform and Blender timeline."""

from music import frame, ROOT


FIRST = frame(173.5)


def folder(width):
    return ROOT / "renders" / "lettering" / str(width)
