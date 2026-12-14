"""Make responsive cover encodings and small, self-hosted reading fonts from the book."""

from pathlib import Path
import logging

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

BOOK = Path(__file__).resolve().parents[1] / 'book'
FONTS = {
    'CormorantGaramond[wght]': 'SummerTitle',
    'CormorantGaramond-Italic[wght]': 'SummerItalic',
    'SourceSans3': 'SummerText',
}


def save_face(src, name):
    # Keep Western and Central European text, Vietnamese names, punctuation and music signs.
    settings = subset.Options()
    settings.layout_features = ['*']
    settings.name_IDs = ['*']
    settings.recalc_timestamp = False
    settings.hinting = True
    face = TTFont(src, recalcTimestamp=False)
    ranges = [(0x20, 0x250), (0x300, 0x370), (0x1E00, 0x2000), (0x2000, 0x2300), (0x2500, 0x2700)]
    selected = {n for a, b in ranges for n in range(a, b)}
    cut = subset.Subsetter(options=settings)
    cut.populate(unicodes=selected)
    cut.subset(face)
    # Rename the subsets, keeping the original author and licence records.
    for entry in face['name'].names:
        if entry.nameID in (1, 3, 4, 6, 16, 18, 21, 25):
            entry.string = name.encode(entry.getEncoding())
    face.flavor = 'woff2'
    face.save(src.parent / (name + '.woff2'))


if __name__ == '__main__':
    logging.getLogger('fontTools.subset').setLevel(logging.ERROR)
    for family, name in FONTS.items():
        save_face(BOOK / 'type' / (family + '.ttf'), name)
    with Image.open(BOOK / 'art/coronet.webp') as cover:
        for w in (960, 1920):
            im = cover.resize((w, round(cover.height * w / cover.width)), Image.Resampling.LANCZOS)
            im.save(BOOK / f'art/coronet-{w}.webp', quality=90, method=6)
