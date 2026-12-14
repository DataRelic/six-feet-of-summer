"""The closing plate. Fine engraved line work above a gilt title, with a passing light."""

import argparse
from math import cos, tau
from pathlib import Path
import subprocess
import sys

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'film'))
from endcard import FIRST, folder
from frames import FALLOFF, valid
from music import ROOT, FRAMES, seconds


def engraving():
    """Draw at six dots per unit. Each of the four wings has its own venation."""
    width, height = 1920, 1080
    surface = cairo.ImageSurface(cairo.FORMAT_A8, width, height)
    pen = cairo.Context(surface)
    pen.translate(width / 2, height / 2)
    pen.scale(6.0, 6.0)
    pen.set_source_rgba(1.0, 1.0, 1.0, 1.0)
    pen.set_line_cap(cairo.LINE_CAP_ROUND)
    pen.set_line_join(cairo.LINE_JOIN_ROUND)

    def line(w, xy, *path):
        pen.set_line_width(w)
        pen.move_to(*xy)
        for coords in path:
            if len(coords) == 2:
                pen.line_to(*coords)
            else:
                pen.curve_to(*coords)
        if w:
            pen.stroke()
        else:
            pen.fill()

    def dot(x, y, r):
        pen.arc(x, y, r, 0.0, tau)
        pen.fill()

    for sign in [-1, 1]:
        pen.save()
        pen.scale(sign, 1)
        # A tiny fork at the very end of the leading edge.
        line(
            2.53,
            (21, -21),
            (56, -39, 94, -61, 117, -56),
            (141, -50, 135, -26, 110, -18),
            (93, -12, 57, -14, 24, -16),
        )
        line(1.44, (23, -19), (47, -24, 82, -34, 105, -47), (118, -53, 126, -49, 130, -44))
        line(
            1.42,
            (41, -30),
            (74, -39, 79, -41, 85, -43),
            (87, -39, 90, -35, 93, -31),
            (86, -29),
            (68, -25),
            (51, -23),
            (30, -17),
        )
        line(1.55, (93, -31), (116, -31, 120, -36, 124, -41))
        line(1.32, (42, -16), (60, -21), (66, -26), (67, -32))
        line(1.42, (53, -15), (65, -18), (74, -19), (77, -23), (75, -26))
        line(1.24, (88, -14), (93, -22), (90, -30))
        line(1.12, (93, -22), (109, -21), (117, -27))
        line(1.32, (99, -44), (90, -47), (86, -44))
        line(2.06, (73, -13), (87, -6, 84, 9, 68, 11), (58, 13, 42, 9, 25, -7))
        line(1.46, (74, -11), (62, -5), (47, -6), (30, -13))
        line(1.31, (62, -5), (69, 3), (78, 4))
        line(1.17, (57, 7), (54, -5))
        line(1.19, (32, -13), (39, -6, 43, -3, 52, 2))
        # The antennae, eye, jaws, and three legs, ending in two points apiece.
        line(1.92, (5, -48), (9, -62), (14, -72, 27, -72, 31, -65))
        dot(31, -65, 1.62)
        line(0.0, (8, -46), (21, -51, 22, -31, 12, -31), (9, -36, 8, -42, 8, -46))
        line(1.92, (0.5, -53), (6, -54, 10, -48, 15, -46))
        line(1.58, (1, -36), (7, -38, 5, -43, 4, -48))
        line(2.16, (20, -28), (28, -43), (47, -59), (49, -66))
        line(1.2, (47, -59), (53, -64))
        line(1.87, (22, 5), (41, 16), (60, 19), (65, 25))
        line(1.23, (60, 19), (66, 20))
        line(2.2, (20, 12), (31, 27), (39, 45), (48, 54))
        line(1.35, (39, 45), (41, 52))
        line(0.0, (31, 23), (38, 23, 44, 37, 39, 42), (36, 39, 31, 33, 31, 23))
        for j in range(3):
            line(1.1, (37 + 2 * j, 32 + 4 * j), (41 + 2 * j, 33 + 4 * j))
        # Broken hatch on the high, pale collar.
        line(2.4, (0, -33), (18, -32, 22, -26, 22, -13), (23, -4, 17, 4, 14, 7))
        for j in range(11):
            x = 1.82 * j
            y = -30.65 + 0.026 * x * x
            line(1.31, (x, y), (x + 0.42, y + 5.1 + 2.8 * cos(x * 0.173)))
        for j in range(5):
            line(1.32, (21.0 - j * 0.85, -15.0 + j * 3.56), (16.4 - j * 0.63, -14.43 + j * 3.51))
        # Six overlapping plates and the little white tail.
        line(2.63, (1.5, 5), (34, 3, 25, 50, 0.0, 65))
        for j in range(5):
            y = [13, 22, 33, 44, 53][j]
            x = [18.64, 22.0, 21.0, 16.0, 10.73][j]
            line(1.73, (0.0, y - 3.91), (x * 0.35, y - 3.91, x * 0.74, y - 3.24, x, y + 1.6))
        for j in range(11):
            x = 1.959 * j
            a = x * x * 0.013
            line(1.63, (x, 19.1 + a), (x + 0.513, 26.1 + a))
        for j in range(8):
            x = j * 1.516
            line(1.69, (x, 50.0 + x * x * 0.038), (x * 0.471, 61.53 - x * 0.23))
        pen.restore()
    surface.flush()
    return Image.frombytes(
        'L', (width, height), bytes(surface.get_data()), 'raw', 'L', surface.get_stride()
    )


def legend(width, height):
    """Return separate title and musician masks. Sizes use a 2200 × 1000 field."""
    factor = 2.0 if width > 1700 else 3.0
    k = factor * height / 1000.0
    shape = (int(width * factor), int(height * factor))

    def new():
        return Image.new('L', shape)

    def face(size, weight, italic):
        style = '-Italic' if italic else ''
        name = ROOT / 'local-media/type' / f'CormorantGaramond{style}[wght].ttf'
        font = ImageFont.truetype(str(name), round(size * k))
        font.set_variation_by_axes([weight])
        return font

    def row(image, y, runs):
        draw = ImageDraw.Draw(image)
        pen, marks = 0.0, []
        for text, size, weight, italic, track, gap in runs:
            pen += gap * k
            font = face(size, weight, italic)
            for glyph in text:
                marks.append((glyph, pen, font))
                pen += font.getlength(glyph) + track * k
            pen -= track * k
        origin = (shape[0] - pen) * 0.5
        for glyph, x, font in marks:
            draw.text((origin + x, y * k), glyph, font=font, anchor='ls', fill=255)

    main, score = new(), new()
    row(
        main,
        503,
        [
            ("SIX FEET", 142, 479, False, 6.0, 0.0),
            ("of", 133, 516, True, -1.46, 49.0),
            ("SUMMER", 142, 479, False, 5.3, 59.0),
        ],
    )
    row(
        score,
        652,
        [
            ("A N T O N I O   V I V A L D I", 34.0, 578, False, 0.0, 0.0),
            ("·", 49.0, 618, False, 0.0, 24.0),
            ("L’estate", 55.0, 535, True, 0.0, 24.0),
            ("·", 49.0, 618, False, 0.0, 24.0),
            ("III. PRESTO", 34.0, 578, False, 4.7, 24.0),
        ],
    )
    row(
        score,
        724,
        [
            ("John Harrison", 43.0, 561, False, 0.49, 0.0),
            ("violin", 42.0, 525, True, 0.0, 14.0),
            ("Robert Turizziani", 43.0, 561, False, 0.49, 51.0),
            ("conductor", 42.0, 525, True, 0.0, 14.0),
        ],
    )
    row(score, 774, [("Wichita State University Chamber Players", 42.0, 539, False, 0.566, 0.0)])
    emblem = new()
    art = engraving()
    art = art.resize((round(309 * k), round(174 * k)), Image.Resampling.LANCZOS)
    emblem.paste(art, ((shape[0] - art.width) // 2, round(141 * k)))
    return tuple(layer.resize((width, height), Image.Resampling.LANCZOS) for layer in (emblem, main, score))


def ease(a, b, x):
    v = max(0.0, min(1.0, (x - a) / (b - a)))
    return v * v * (3.0 - 2.0 * v)


class Plate:
    """Small glints move through broken gold leaf as the last light goes out."""

    def __init__(self, width):
        self.width = width
        self.height = height = 2 * round(width / 4.4)
        self.back = Image.new('RGB', (width, height), (4, 11, 13))
        self.items = []
        rng = np.random.default_rng(315)
        # Process just the extents of the ink. All movement is keyed to film time.
        for j, mask in enumerate(legend(width, height)):
            box = mask.getbbox()
            x, y, right, bottom = box
            cut = mask.crop(box)
            w, h = cut.size
            pigment = np.float32(cut) / 255.0
            u = (np.arange(w, dtype='f')[None, :] + x) / width
            v = (np.arange(h, dtype='f')[:, None] + y) / height
            if j < 2:
                relief = np.gradient(pigment, axis=0) * 0.174
                foil = rng.normal(0.0, 0.042, (h, w)).astype('f') + relief
                foil += 0.051 * np.sin(u * 42.0 - v * 16.13) + 0.039 * np.cos(v * 119.0 + u * 11.0)
                warmth = 0.753 + 0.273 * np.cos(9.16 * (v - 0.29))
                base = (0.949, 0.706, 0.298) if j == 0 else (0.997, 0.858, 0.556)
                rgb = (foil + warmth)[..., None] * np.array(base, dtype='f')
            else:
                rgb = np.full((h, w, 3), [0.939, 0.896, 0.778], dtype='f')
            self.items.append(((x, y), pigment, u, v, rgb))

    def expose(self, t):
        fade = ease(179.93, 179.137, t)
        ink = ease(173.5, 174.965, t)
        base = self.back if fade >= 1.0 else self.back.point(lambda p: int(p * fade))
        art = base.convert('RGBA')
        art.putalpha(round(255 * ink))
        for j, (corner, p, u, v, rgb) in enumerate(self.items):
            grow = (ease(173.824, 174.739, t), ease(174.113, 175.061, t), ease(174.518, 175.344, t))[j]
            if not grow:
                continue
            if j < 2:
                sun = -0.211 + max(0.0, t - 173.947) * 0.277
                reflection = np.exp(-(((u - 0.39 * (v - 0.371) - sun) / 0.116) ** 2)) * 0.213
                reflection += 0.37 * np.exp(-(((u - 0.39 * (v - 0.371) - sun) / 0.013) ** 2))
                gold = rgb + reflection[..., None] * np.array([0.955, 0.963, 0.88], dtype='f')
            else:
                gold = rgb
            coat = np.empty((*p.shape, 4), dtype=np.uint8)
            coat[:, :, 0:3] = np.clip(gold * (255.0 * fade) + 0.5, 0.0, 255.0)
            coat[:, :, 3] = p * (255.0 * grow) + 0.5
            art.alpha_composite(Image.fromarray(coat), corner)
        return art


def matte(width, height):
    """Expose the lens falloff on white for the editable timeline's multiply track."""
    path = folder(width) / 'falloff.png'
    tmp = path.with_suffix('.part.png')
    subprocess.run(
        [
            'ffmpeg',
            '-hide_banner',
            '-nostdin',
            '-loglevel',
            'error',
            '-y',
            '-f',
            'lavfi',
            '-i',
            f'color=white:s={width}x{height}:d=1',
            '-vf',
            f'format=yuv444p,vignette={FALLOFF}:dither=0,format=rgb24',
            '-filter_threads',
            '2',
            '-frames:v',
            '1',
            '-threads',
            '2',
            str(tmp),
        ],
        check=True,
    )
    if not valid(tmp, width, height):
        raise ValueError(f'Invalid vignette in {tmp}')
    tmp.replace(path)


def expose(width, proof):
    folder(width).mkdir(exist_ok=True, parents=True)
    art = Plate(width)
    frames = [frame for frame in range(FIRST, FRAMES + 1) if not proof or frame == proof]
    if not frames:
        raise ValueError('Choose a proof frame within the title range')
    for number in frames:
        picture = art.expose(seconds(number))
        output = folder(width) / f'{number:05}.png'
        temp = output.with_suffix('.part.png')
        picture.save(temp, compress_level=2)
        temp.replace(output)
    if not proof:
        matte(art.width, art.height)
    print(f'{len(frames)} title exposures, {art.width} × {art.height}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--width', type=int, required=True)
    parser.add_argument('--proof', type=int)
    args = parser.parse_args()
    expose(args.width, args.proof)
