"""A completed negative is a fully written, CRC-checked RGB frame."""

from pathlib import Path
from struct import unpack
from zlib import crc32

from music import ROOT


FALLOFF = 'PI/7.1'
SATURATION = 1.045
HEAD_FADE = 20


def frame_path(reel, number):
    return ROOT / 'renders' / reel / f'{number:05}.png'


def valid(path, width=0, height=0, *, alpha=False):
    try:
        with Path(path).open('rb') as f:
            if f.read(8) != b'\x89PNG\r\n\x1a\n':
                return False
            pixels = False
            first = True
            while header := f.read(8):
                if len(header) != 8:
                    return False
                size, kind = unpack('>I4s', header)
                if size > 128 * 1024 * 1024:
                    return False
                chunk = f.read(size)
                check = f.read(4)
                if len(chunk) != size or len(check) != 4:
                    return False
                if unpack('>I', check)[0] != crc32(chunk, crc32(kind)):
                    return False
                if first:
                    if kind != b'IHDR' or len(chunk) != 13:
                        return False
                    w, h, bits, color = unpack('>IIBB', chunk[:10])
                    if (width and w != width) or (height and h != height):
                        return False
                    if min(w, h) == 0 or (bits, color) != (8, 6 if alpha else 2):
                        return False
                    first = False
                if kind == b'IDAT' and size:
                    pixels = True
                if kind == b'IEND':
                    return not size and pixels and not f.read(1)
    except OSError:
        return False
    return False
