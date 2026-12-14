"""Typeset the film's publicity stills from an unlettered photograph and the closing engraving."""

from argparse import ArgumentParser
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from lettering import engraving  # noqa: E402

ART = ROOT / 'book/art'
TYPE = ROOT / 'book/type'
LAUNCH = ROOT / 'exports/Launch'
GOLD = '#ffdd95'


def face(size, weight=600, italic=False):
    style = '-Italic' if italic else ''
    font = ImageFont.truetype(str(TYPE / f'CormorantGaramond{style}[wght].ttf'), size)
    font.set_variation_by_axes([weight])
    return font


def mark():
    mask = engraving()
    return mask.crop(mask.getbbox())


def ink(mask, colour=GOLD):
    pic = Image.new('RGBA', mask.size, colour)
    pic.putalpha(mask)
    return pic


def letter(mask, text, width, x, y, weight=600, italic=False, track=0):
    # Use optical centres of the drawn ink, including the italic f's descender.
    font = face(430, weight, italic)
    row = Image.new('L', (2800, 700))
    draw = ImageDraw.Draw(row)
    pen = 100
    for c in text:
        draw.text((pen, 480), c, font=font, fill=255, anchor='ls')
        pen += font.getlength(c) + track
    row = row.crop(row.getbbox())
    row = row.resize((width, round(row.height * width / row.width)), Image.Resampling.LANCZOS)
    mask.paste(row, (x - width // 2, y - row.height // 2))


def card(photo, w, h, show_credit=False):
    """Assemble the original film frame, a printer's vignette and a foil title at two times size."""
    scale = 2
    width, height = w * scale, h * scale

    # The photograph has a 2.2:1 gate. Give the legend the space to the right of the antenna.
    def px(u):
        return round(u * width)

    def py(u):
        return round(u * height)

    aim = 0.277 if w / h < 2 else 0.304
    size = max(round(width * (1 - aim) / (1 - 0.343)) + 2, round(photo.width / photo.height * height))
    left = round(0.343 * size - width * aim)
    hh = round(size * photo.height / photo.width)
    dy = (hh - height) // 2
    source = photo.resize((size, hh), Image.Resampling.LANCZOS)
    source = source.crop((left, dy, left + width, dy + height))
    y, x = np.ogrid[:height, :width]
    y, x = y / height, x / width

    def ease(a, b, z):
        t = np.clip((z - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    shade = 0.92 * ease(0.397, 0.695, x + 0.034 * (y - 0.46))
    shade *= 0.62 + 0.38 * ease(0.10, 0.33, y)
    corner = np.clip(((x - 0.48) ** 2 + 0.73 * (y - 0.44) ** 2) * 0.85, 0, 0.57)
    falloff = 1 - (1 - shade) * (1 - corner)
    source.paste('#071b1a', (0, 0, width, height), Image.fromarray(np.uint8(255 * falloff)))
    layer = Image.new('L', (width, height))
    centre = px(0.751 if w / h < 2 else 0.762)
    top = 0.162 if show_credit else 0.237
    symbol = mark()
    symbol.thumbnail((px(0.118), py(0.156)), Image.Resampling.LANCZOS)
    layer.paste(symbol, (centre - symbol.width // 2, py(top) - symbol.height // 2))
    letter(layer, 'Six Feet', px(0.363), centre, py(top + 0.205), 630, track=2)
    letter(layer, 'of', py(0.082), centre, py(top + 0.351), 540, True)
    letter(layer, 'Summer', px(0.399), centre, py(top + 0.491), 630, track=-1)
    draw = ImageDraw.Draw(layer)
    for side in [-1, 1]:
        x0 = centre + side * px(0.060)
        x1 = centre + side * px(0.170)
        yy = py(top + 0.349)
        draw.line((x0, yy, x1, yy), fill=210, width=max(2, px(0.0009)))
        dx = px(0.004)
        draw.polygon([(x0, yy - dx), (x0 + dx, yy), (x0, yy + dx), (x0 - dx, yy)], fill=255)
    if show_credit:
        font = face(py(0.04), 600)
        draw.text((centre, py(0.865)), 'A   F I L M   B Y   A S T R A', font=font, fill=245, anchor='mm')
    shadow = layer.filter(ImageFilter.GaussianBlur(px(0.006)))
    shadow = shadow.point(lambda v: min(255, round(v * 2.8)))
    source.paste('#001012', (0, py(0.007)), shadow)
    foil = np.interp(y[:, 0], [0, 0.19, 0.37, 0.51, 0.62, 0.77, 1], [0.7, 0.8, 1, 0.55, 0.99, 0.58, 0.83])
    tone = np.uint8(np.array([244, 183, 90]) + foil[:, None] * [11, 64, 123])
    source.paste(Image.fromarray(tone[:, None, :]).resize(source.size), (0, 0), layer)
    return source.resize((w, h), Image.Resampling.LANCZOS)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--negative', type=Path, help='Use a fresh, unlettered Coronet frame 2627.')
    args = parser.parse_args()
    ART.mkdir(exist_ok=True, parents=True)
    LAUNCH.mkdir(exist_ok=True, parents=True)
    if args.negative:
        img = Image.open(args.negative).convert('RGB')
        if abs(img.width / img.height - 2.2) > 0.003:
            raise ValueError('Expected a full gate, without letterboxing')
        img.save(ART / 'coronet.webp', quality=95, method=6)
    photo = Image.open(ART / 'coronet.webp').convert('RGB')
    card(photo, 1280, 720).save(LAUNCH / 'Six Feet of Summer - Thumbnail.png', optimize=True)
    card(photo, 1760, 800, True).save(ART / 'cover.jpg', quality=93, subsampling=0, optimize=True)
    card(photo, 1200, 630).save(ART / 'share.jpg', quality=92, subsampling=0, optimize=True)
    symbol = mark()
    symbol.thumbnail((575, 384), Image.Resampling.LANCZOS)
    ink(symbol).save(ART / 'bee.png', optimize=True)
    page = Image.new('RGB', (128, 128), '#0c2420')
    icon = ink(symbol).resize((114, round(114 * symbol.height / symbol.width)), Image.Resampling.LANCZOS)
    page.paste(icon, (7, (128 - icon.height) // 2), icon)
    page.save(ART / 'icon.png')


if __name__ == '__main__':
    main()
