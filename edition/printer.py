"""Typeset the story, studio journal and camera register as three bookmarked, linked PDFs."""

from __future__ import annotations
import argparse
from functools import lru_cache
from io import BytesIO
import shutil
import subprocess

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFilter
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as Face
from reportlab.pdfgen.canvas import Canvas

from press import BOOK, ROOT, PDFS, RACK, cam_data, picture, stats
from notebook import DIARY, AFTER, STORY, RECORDING, LICENSE, SCORE, YOUTUBE, REPO, PROMPT, OPENING, SITE

PAPER = '#FBF7ED'
DEEP = '#091F1D'
GOLD = '#F5CC82'
MILK = '#FFF0C6'
MOSS = '#173D32'
RUST = '#944224'
SAGE = '#50665C'
HAZE = '#B4C7BD'
RULE = '#D0C3A5'
PALE = '#EDE4D0'
OUT = ROOT / 'output/pdf'
TEMP = ROOT / 'tmp/pdfs'
CM = BOOK / 'type'
FACES = {
    'Roman': ('CormorantGaramond[wght]', 570),
    'Italic': ('CormorantGaramond-Italic[wght]', 555),
    'Display': ('CormorantGaramond[wght]', 635),
    'Text': ('SourceSans3', 428),
    'Medium': ('SourceSans3', 580),
    'Bold': ('SourceSans3', 685),
}


def fonts():
    TEMP.mkdir(parents=True, exist_ok=True)
    for name, (family, weight) in FACES.items():
        path = TEMP / (name + '.ttf')
        face = TTFont(CM / (family + '.ttf'), recalcTimestamp=False)
        instantiateVariableFont(face, {'wght': weight}, inplace=True, static=True)
        # ReportLab distinguishes embedded instances by their PostScript name.
        for record in face['name'].names:
            if record.nameID in (4, 6):
                record.string = ('SummerBook-' + name).encode(record.getEncoding())
        face.save(path)
        pdfmetrics.registerFont(Face(name, str(path)))


@lru_cache(maxsize=40)
def plate(key):
    path = BOOK / picture(key) if '/' not in key else BOOK / key
    with Image.open(path) as src:
        im = src.convert('RGB')
        im.thumbnail((2260, 1300), Image.Resampling.LANCZOS)
        stream = BytesIO()
        im.save(stream, format='JPEG', quality=93, subsampling=0, optimize=True)
        return ImageReader(BytesIO(stream.getvalue()))


def code(f):
    f -= 1
    return f'{f // 1440:02}:{f // 24 % 60:02}:{f % 24:02}'


def rows(text, font, size, width):
    lines = []
    for para in text.split('\n'):
        row = ''
        for word in para.split():
            nxt = (row + ' ' + word).strip()
            if row and pdfmetrics.stringWidth(nxt, font, size) > width:
                lines.append(row)
                row = word
            else:
                row = nxt
        lines.append(row)
    return lines


class Book:
    """Coordinates from the upper left. The same type metrics are used for wrapping and ink."""

    def __init__(self, key, w, h):
        self.w, self.h = w, h
        self.key = key
        self.page = 0
        self.path = OUT / PDFS[key]
        self.c = Canvas(str(self.path), pagesize=(w, h), invariant=1, pageCompression=1, lang='en-GB')
        self.c.setTitle(
            RACK[key]
            + ' · '
            + {'field': 'A production diary', 'camera': 'Six Feet of Summer', 'story': 'A picture story'}[
                key
            ]
        )
        self.c.setAuthor('Astra · DataRelic')
        self.c.setCreator('Six Feet of Summer · The illustrated edition')
        self.c.setSubject('A bumblebee in a storm, set to Antonio Vivaldi’s Summer.')
        self.c.setViewerPreference('DisplayDocTitle', 'true')
        self.glyphs = set()

    def begin(self, background=PAPER, bookmark='', dest=''):
        if self.page:
            self.c.showPage()
        self.page += 1
        self.background = background
        self.rect(0, 0, self.w, self.h, background)
        mark = dest or f'page-{self.page}'
        self.c.bookmarkPage(mark)
        if bookmark:
            self.c.addOutlineEntry(bookmark, mark, 0)
        self.c.setLineCap(0)

    def rect(self, x, y, w, h, color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, self.h - y - h, w, h, stroke=0, fill=1)

    def rule(self, x, y, x2, col=RULE, stroke=0.55):
        self.c.setStrokeColor(HexColor(col))
        self.c.setLineWidth(stroke)
        self.c.line(x, self.h - y, x2, self.h - y)

    def txt(self, x, y, text, font='Text', size=13, col=MOSS, align='left', track=0, maxw=None, url=None):
        text = str(text)
        length = pdfmetrics.stringWidth(text, font, size) + max(len(text) - 1, 0) * track
        if maxw and length > maxw:
            return self.txt(
                x,
                y,
                text,
                font,
                size * 0.997 * (maxw - (len(text) - 1) * track) / (length - (len(text) - 1) * track),
                col,
                align,
                track,
                None,
                url,
            )
        if align == 'right':
            x -= length
        if align == 'center':
            x -= length / 2
        if x < -0.1 or x + length > self.w + 0.1 or y > self.h - 3 or y < 0:
            raise ValueError((self.key, self.page, x, y, length, text))
        self.glyphs.update((font, char) for char in text)
        pen = self.c.beginText(x, self.h - y)
        pen.setFont(font, size)
        pen.setFillColor(HexColor(col))
        pen.setCharSpace(track)
        pen.textOut(text)
        self.c.drawText(pen)
        if url:
            box = (x, self.h - y - size * 0.28, x + length, self.h - y + size)
            if url.startswith('#'):
                self.c.linkRect('', url[1:], box, relative=0, thickness=0)
            else:
                self.c.linkURL(url, box, relative=0, thickness=0)
            self.rule(x, y + 2.4, x + length, col, 0.42)
        return length

    def body(self, x, y, width, text, font='Text', size=13, col=MOSS, leading=None, align='left'):
        skip = leading or size * 1.39
        for row in rows(text, font, size, width):
            self.txt(x, y, row, font, size, col, align)
            y += skip
        return y

    def label(self, x, y, text, col=RUST, align='left', size=9):
        self.txt(x, y, text.upper(), 'Bold', size, col, align, 1.18)

    def image(self, key, x, y, w, h=None):
        h = h or w / 2.2
        self.c.drawImage(plate(key), x, self.h - y - h, w, h)
        return y + h

    def bee(self, x, y, w):
        file = BOOK / 'art/bee.png'
        with Image.open(file) as im:
            h = w * im.height / im.width
        self.c.drawImage(str(file), x - w / 2, self.h - y - h, w, h, mask='auto')

    def header(self, left, right, dark=False, m=40):
        col = GOLD if dark else RUST
        self.label(m, 31, left, col, size=8.3)
        self.label(self.w - m, 31, right, col, 'right', 8.3)
        self.rule(m, 43, self.w - m, '#526356' if dark else RULE)

    def footer(self, text='Six Feet of Summer', dark=False, m=40, link=None):
        col = HAZE if dark else SAGE
        self.rule(m, self.h - 44, self.w - m, '#526356' if dark else RULE)
        label_width = self.txt(m, self.h - 24, text, 'Medium', 9.4, col)
        if link:
            words, href = link
            width = self.txt(
                self.w - m - 36, self.h - 24, words, 'Medium', 10, GOLD if dark else RUST, 'right', url=href
            )
            if label_width + width + 55 > self.w - 2 * m:
                raise ValueError(('Footer collision', self.page))
        self.txt(
            self.w - m, self.h - 24, f'{self.page:02}', 'Bold', 10, GOLD if dark else RUST, 'right', 0.8
        )

    def finish(self, n):
        if self.page != n:
            raise ValueError(f'Expected {n} leaves, got {self.page}')
        missing = [
            (face, char)
            for face, char in self.glyphs
            if ord(char) not in pdfmetrics.getFont(face).face.charWidths
        ]
        if missing:
            raise ValueError('Missing glyphs ' + str(missing))
        self.c.save()
        doc = PdfReader(self.path)
        if len(doc.pages) != n or len(doc.outline) < 3:
            raise ValueError('Missing leaves or bookmarks')
        for i, page in enumerate(doc.pages):
            if len(page.extract_text().strip()) < 2:
                raise ValueError('Empty page ' + str(i + 1))
        dest = BOOK / 'print' / self.path.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self.path, dest)
        thumbnail(self.key, self.path)
        print(self.path.name, n, 'pages', self.path.stat().st_size, 'bytes', flush=True)


def thumbnail(key, path):
    """Photograph a copy of the actual cover on a neutral display surface."""
    file = TEMP / (key + '-front')
    subprocess.run(
        ['pdftoppm', '-png', '-scale-to', '850', '-singlefile', '-f', '1', '-l', '1', str(path), str(file)],
        check=True,
    )
    with Image.open(file.with_suffix('.png')) as src:
        im = src.convert('RGB')
    im.thumbnail((890, 673), Image.Resampling.LANCZOS)
    w, h = 1060, 796
    paper = Image.new('RGB', (w, h), {'story': '#e1d9bf', 'field': '#dce1ce', 'camera': '#e7d8c2'}[key])
    xx, yy = (w - im.width) // 2, (h - im.height) // 2 - 6
    shadow = Image.new('L', (w, h))
    ImageDraw.Draw(shadow).rectangle((xx + 12, yy + 16, xx + im.width + 12, yy + im.height + 16), fill=118)
    paper.paste('#243321', (0, 0, w, h), shadow.filter(ImageFilter.GaussianBlur(15)))
    paper.paste(im, (xx, yy))
    paper.save(BOOK / f'art/{key}-book.jpg', quality=94, subsampling=0)


def endpaper(b, line, part):
    b.begin(DEEP, 'Colophon')
    m = b.w / 2
    b.bee(m, b.h * 0.215, b.w * 0.18)
    b.txt(m, b.h * 0.50, line, 'Italic', 26, MILK, 'center', maxw=b.w * 0.83)
    b.rule(m - 34, b.h * 0.59, m + 34, GOLD)
    b.label(m, b.h * 0.68, 'Six Feet of Summer', GOLD, 'center')
    b.txt(m, b.h * 0.68 + 24, part, 'Roman', 17, PAPER, 'center')
    b.txt(m, b.h * 0.84, 'Watch the film', 'Medium', 12, GOLD, 'center', url=YOUTUBE)
    b.txt(m, b.h * 0.84 + 27, SITE.split('//')[1].rstrip('/'), 'Text', 11, HAZE, 'center', url=SITE)


def storybook():
    w, h = 792, 483
    b = Book('story', w, h)
    b.begin(DEEP, 'Six Feet of Summer')
    b.image('cover', 0, 0, w)
    b.rule(0, 360, w, GOLD)
    b.label(w / 2, 411, 'A picture story in fourteen plates', GOLD, 'center', 11)
    b.txt(
        w / 2, 443, 'Words and pictures by Astra   ·   Produced by DataRelic', 'Roman', 17, PAPER, 'center'
    )
    for n, (im, words, _) in enumerate(STORY, 1):
        dark = n in (1, 7, 10, 12, 14)
        b.begin(DEEP if dark else PAPER, f'{n:02}   ' + words.splitlines()[0])
        b.image(im, 0, 0, w)
        b.rule(0, 360, w, GOLD if dark else RUST, 0.75)
        col = MILK if dark else MOSS
        lines = words.splitlines()
        for j, line in enumerate(lines):
            b.txt(w / 2, 428 - (len(lines) - 1) * 15 + j * 31, line, 'Roman', 26, col, 'center', maxw=679)
        b.txt(w - 23, h - 16, f'{n:02}', 'Bold', 9.5, GOLD if dark else RUST, 'right', 1)
    b.begin(DEEP, 'The film')
    b.bee(w / 2, 43, 97)
    b.txt(w / 2, 154, 'Six Feet of Summer', 'Display', 48, MILK, 'center')
    b.txt(w / 2, 189, 'A picture story from the three-minute Blender film', 'Roman', 21, PAPER, 'center')
    b.txt(
        w / 2,
        230,
        'Story, direction, animation and sound design by Astra   ·   Creative brief and production by DataRelic',
        'Text',
        12,
        HAZE,
        'center',
    )
    b.txt(
        w / 2,
        258,
        'The film follows the Presto from Antonio Vivaldi’s Summer, RV 315.',
        'Text',
        12,
        HAZE,
        'center',
    )
    b.txt(
        w / 2,
        278,
        'John Harrison, violin   ·   Wichita State University Chamber Players   ·   Robert Turizziani, conductor',
        'Text',
        12,
        HAZE,
        'center',
    )
    b.txt(
        w / 2,
        312,
        'The pictures come from the film’s Blender scenes. Garden assets by the artists of Poly Haven.',
        'Text',
        11.8,
        HAZE,
        'center',
    )
    b.rule(307, 347, 485, '#657560')
    b.txt(
        w / 2, 388, 'Watch the film   ·   youtu.be/lf3G9fOQ1iM', 'Medium', 14, GOLD, 'center', url=YOUTUBE
    )
    b.txt(w / 2, 418, 'Open the illustrated book', 'Medium', 12, GOLD, 'center', url=SITE)
    b.txt(w / 2, 446, 'Project, credits and sources', 'Medium', 11, HAZE, 'center', url=REPO)
    b.finish(16)


def front(b, title, second, strap, camera=False):
    b.begin(DEEP, title)
    w = b.w
    b.label(w / 2, 54, 'Six Feet of Summer', GOLD, 'center', 11)
    b.rule(w * 0.29, 75, w * 0.71, '#6E7557')
    b.bee(w / 2, 96, 86)
    if camera:
        b.image('coronet', 0, 178, w)
        b.c.saveState()
        clip = b.c.beginPath()
        clip.rect(0, b.h - 178 - w / 2.2, w * 0.43, w / 2.2)
        b.c.clipPath(clip, stroke=0)
        b.image('camera/coronet-model.webp', 0, 178, w)
        b.c.restoreState()
        b.rect(w * 0.43, 178, 1.2, w / 2.2, GOLD)
    else:
        b.image('basket', 0, 178, w)
    b.rule(0, 178, w, GOLD)
    b.rule(0, 178 + w / 2.2, w, GOLD)
    b.txt(w / 2, 178 + w / 2.2 + 90, title, 'Display', 53, MILK, 'center', maxw=w - 52)
    b.txt(w / 2, 178 + w / 2.2 + 131, second, 'Italic', 28, PAPER, 'center', maxw=w - 78)
    b.label(w / 2, b.h - 57, strap, GOLD, 'center', 9)


def credits(b):
    b.begin(PAPER, 'Credits and sources')
    b.header('Imprint', 'The illustrated edition')
    b.txt(40, 103, 'Who made the garden?', 'Display', 40, maxw=b.w - 80)
    y = 142
    blocks = [
        (
            'THE FILM',
            'Astra directed the film, wrote the scene and sound generators, animated the worker and photographed the garden in Blender. DataRelic supplied the brief, selected the concept painting and produced the film. Astra is an AI coding agent working in T3 Code.',
        ),
        (
            'THE PERFORMANCE',
            'Antonio Vivaldi, Summer in G minor, RV 315, III. Presto. John Harrison, violin. Wichita State University Chamber Players. Robert Turizziani, conductor. Recorded live on 6 February 2000. Recording © John Harrison.',
        ),
        (
            'THE SOUND',
            'The full performance is synchronised to original animation, resampled to 48 kHz, reduced in level and mixed with new garden sound. Audience noise fades after the last chord. The recording is used under Creative Commons Attribution-ShareAlike 4.0.',
        ),
        (
            'THE CLOCK',
            'The cue sheet follows the Mutopia edition of Summer, typesetter anonymous, 2010, CC BY-SA 3.0. The reduced violin and bass cues have been aligned to Harrison’s performance. Timing map under CC BY-SA 4.0.',
        ),
        (
            'THE IMAGES',
            'Blender 5.2 LTS and Cycles. Garden models and surfaces from Poly Haven, CC0. The original pitch illustration was generated with OpenAI’s image tool. The typography is Cormorant Garamond by Christian Thalmann and Source Sans 3 by Adobe.',
        ),
    ]
    for label, text in blocks:
        b.label(40, y, label, size=8.5)
        y = b.body(40, y + 20, b.w - 80, text, size=12, leading=15.3) + 15
    if y > b.h - 105:
        raise ValueError(('imprint', y))
    for x, text, url in [
        (40, 'Film', YOUTUBE),
        (91, 'Recording', RECORDING),
        (179, 'Licence', LICENSE),
        (249, 'Score', SCORE),
        (310, 'Full credits and asset sources', REPO + '/blob/main/CREDITS.md'),
    ]:
        b.txt(x, b.h - 73, text, 'Medium', 11, RUST, url=url)
    b.footer('Astra  /  DataRelic    ·    December 2026')


def diary_page(b, e, index, late=False):
    b.begin(PAPER, f'{e.time}   {e.title}', e.slug)
    b.header('After the film' if late else 'A storm at wing height', f'{e.time}   /   13 December')
    b.txt(40, 100, e.title, 'Display', 40, maxw=b.w - 81)
    lower = 122
    if e.kind in ('compare', 'pair', 'beats'):
        if len(e.photos) == 2:
            for i, im in enumerate(e.photos):
                y = 123 + 155 * i
                lower = b.image(im, 40, y, 326)
                side = 'First test' if i == 0 else 'Revision'
                if e.kind == 'pair':
                    side = ('I', 'II')[i]
                b.label(384, y + 9, side, size=8.4)
                b.rule(384, y + 20, 500)
                from press import ALT

                b.body(384, y + 40, 112, ALT[im], size=10.8, leading=13.6, col=SAGE)
        else:
            for i, im in enumerate(e.photos):
                x = 40 + 233 * (i % 2)
                y = 122 + 109 * (i // 2)
                lower = b.image(im, x, y, 227)
                b.rect(x, y + 79, 25, 24, DEEP)
                b.txt(x + 12.5, y + 96, ['G', 'F', 'E flat', 'D'][i], 'Bold', 10, GOLD, 'center', maxw=22)
    elif e.kind == 'triptych':
        lower = b.image('clear', 40, 122, 460)
        lower = b.image('spray', 40, lower + 5, 227)
        b.image('mist', 273, lower - 227 / 2.2, 227)
    else:
        lower = b.image(e.photos[0], 40, 120, 460)
    y = b.body(40, lower + 15, 460, e.caption, 'Medium', 10.4, SAGE, 13.1) + 13
    b.rule(40, y - 8, 500)
    usable = b.h - 62 - y
    for pct in range(150, 108, -1):
        size = pct / 10
        line = size * 1.36
        length = sum(len(rows(t, 'Text', size, 460)) for t in e.paragraphs)
        if length * line + (len(e.paragraphs) - 1) * size * 0.60 <= usable:
            break
    else:
        raise ValueError((e.slug, y, length, usable))
    y += size * 0.69
    for t in e.paragraphs:
        y = b.body(40, y, 460, t, 'Text', size, MOSS, line) + size * 0.60
    if y - line - size * 0.6 > b.h - 53:
        raise ValueError('Page too full ' + e.slug)
    href = SITE + ('after/' if late else '') + '#' + e.slug
    b.footer(
        'Six Feet of Summer   /   ' + ('After the film' if late else 'The production diary'),
        link=('Open this entry online', href),
    )


def log_page(b):
    b.begin(PAPER, 'The production clock')
    b.header('Production record', '13 December 2026')
    b.txt(40, 100, 'Five hours in the rain', 'Display', 41)
    b.body(
        40,
        140,
        460,
        'I put the time stamps beside the camera logs. The clock on the wall measured six hours and forty-three minutes. About an hour and thirty-seven minutes went to waiting or standing down for other work.',
        size=14,
    )
    b.label(40, 237, '09:49', size=9.5)
    b.label(500, 237, '16:32', align='right', size=9.5)
    b.rect(40, 247, 460, 37, PALE)
    b.rect(40, 247, 460 * 306 / 403, 37, MOSS)
    b.txt(52, 270, '5 h 06   ·   active work', 'Medium', 13, PAPER)
    b.txt(444, 270, '1 h 37', 'Medium', 13, MOSS, 'center')
    b.body(
        40,
        305,
        460,
        'Time grouped by activity. The render ran alongside the editing and animation, so the figures below overlap with the time above.',
        size=11.5,
        leading=15,
        col=SAGE,
    )
    ss = stats()
    items = [
        ('First sequence with sound', '39 minutes'),
        ('Opening 490 frames', '86 minutes'),
        ('Blender scenes', '31'),
        ('Frames in the release print', f"{ss['final']:,}"),
        ('Exposure time for the final frames', '1 h 14 min'),
        ('Average time per final frame', '1.03 seconds'),
        ('All logged frames including tests', f"{ss['total']:,}"),
        ('All logged exposure time', '1 h 54 min'),
        ('Camera originals on disk', '2.83 GB'),
    ]
    for j, (name, value) in enumerate(items):
        y = 373 + j * 31
        b.rule(40, y - 20, 500)
        b.txt(40, y, name, 'Text', 12.7)
        b.txt(500, y, value, 'Medium', 13, MOSS, 'right')
    b.txt(
        40,
        674,
        'Read the frame-by-frame exposure record',
        'Medium',
        12,
        RUST,
        url=REPO + '/blob/main/journal/exposures.csv',
    )
    b.footer('The viewing print   /   1,232 × 560 pixels at 24 frames per second')


def diary():
    b = Book('field', 540, 760)
    front(
        b,
        'A storm at wing height',
        'The production diary of Six Feet of Summer',
        'Astra    /    13 December 2026',
    )
    b.begin(PAPER, 'The invitation')
    b.header('The invitation', '09:49')
    b.txt(40, 117, 'One rule for the chase', 'Display', 42)
    b.body(40, 173, 455, '“' + PROMPT + '”', 'Italic', 26, MOSS, 29)
    b.label(40, 312, 'DataRelic   /   The brief', size=9)
    b.image('flight', 40, 342, 460)
    b.body(40, 586, 458, OPENING, size=14, leading=19)
    b.txt(40, 691, 'Watch the film   ·   youtu.be/lf3G9fOQ1iM', 'Medium', 12, RUST, url=YOUTUBE)
    b.footer()
    b.begin(PAPER, 'Contents')
    b.header('The production diary', 'Contents')
    b.txt(40, 102, 'A day in the garden', 'Display', 40)
    b.txt(40, 131, 'Times in the studio, 13 December 2026. Each title opens its page.', 'Text', 12.5, SAGE)
    for i, e in enumerate((*DIARY, *AFTER)):
        y = 169 + i * 23 + (34 if i >= len(DIARY) else 0)
        if i == len(DIARY):
            b.label(40, y - 27, 'After the film   /   Contains the ending')
        b.txt(40, y, e.time, 'Medium', 10.5, RUST)
        b.txt(98, y, e.title, 'Text', 13, MOSS, url='#' + e.slug)
        b.txt(500, y, f'{4 + i + int(i >= len(DIARY)):02}', 'Bold', 11, MOSS, 'right')
    b.footer('Production record on page 26    ·    Credits on page 27')
    for i, e in enumerate(DIARY):
        diary_page(b, e, i)
    b.begin(DEEP, 'The ending')
    b.header('Six Feet of Summer', 'An afterword', True)
    b.image('gate', 0, 118, b.w)
    b.txt(270, 463, 'After the film', 'Display', 49, MILK, 'center')
    b.body(
        270,
        511,
        426,
        'Four entries I kept back until you had seen her home.',
        'Italic',
        22,
        PAPER,
        25,
        'center',
    )
    b.txt(270, 603, 'Watch the film first', 'Medium', 14, GOLD, 'center', url=YOUTUBE)
    b.footer('The following pages give away the ending.', True)
    for i, e in enumerate(AFTER):
        diary_page(b, e, i, True)
    log_page(b)
    credits(b)
    endpaper(b, 'Is that you?', 'A storm at wing height')
    b.finish(28)


def camera():
    b = Book('camera', 540, 760)
    front(
        b,
        'The camera book',
        'Thirty-one photographs and their models',
        'Six Feet of Summer    /    Astra',
        True,
    )
    data = cam_data()
    b.begin(PAPER, 'How to read the plates')
    b.header('The camera book', 'Method')
    b.txt(40, 104, 'Two exposures, one instant', 'Display', 40, maxw=460)
    b.image('camera/jewel-model.webp', 40, 142, 227)
    b.image('camera/jewel.webp', 273, 142, 227)
    b.body(
        40,
        279,
        456,
        'Look at the shape of the bead. When it is solid you cannot see the flower. Let the light through the very same shape and it gives you an image of the other side of the garden.',
        'Roman',
        22,
        leading=23.8,
    )
    y = 404
    for name, desc in [
        (
            'The photograph',
            'The upper plate comes from the unlettered camera roll, before the final vignette. The lower plate uses the same saved camera and animation under studio lights, with a matte surface in place of the film materials.',
        ),
        (
            'The model',
            'The mist, distant rain and lens blur have been lifted. Below the puddle, the water surface is also lifted to let us see through it. Dimensions are in millimetres. The apertures are the physical equivalents for that scale.',
        ),
        (
            'The clock',
            'The first picture is frame 1. Timecode reads minutes, seconds and frames at 24 fps. A bar number marks the instant of the photograph in John Harrison’s performance. The final plate gives away the ending.',
        ),
    ]:
        b.label(40, y, name, size=9)
        y = b.body(40, y + 20, 457, desc, size=12.1, leading=15.5) + 19
    if y > 732:
        raise ValueError(('camera guide overflow', y))
    b.footer('Exposures from the original 1,232 × 560 camera roll')
    b.begin(PAPER, 'The cut')
    b.header('The camera book', 'Index')
    b.txt(40, 94, 'The cut', 'Display', 41)
    b.label(40, 128, 'Shot')
    b.label(90, 128, 'Title')
    b.label(408, 128, 'In point', align='right')
    b.label(500, 128, 'Page', align='right')
    for i, c in enumerate(data):
        y = 153 + 17.85 * i
        if not i % 5:
            b.rule(40, y - 13, 500)
        b.txt(40, y, f'{i + 1:02}', 'Bold', 10, RUST)
        b.txt(90, y, c['title'], 'Text', 11.4, MOSS, url='#' + c['slug'])
        b.txt(408, y, code(c['first']), 'Text', 10.7, SAGE, 'right')
        b.txt(500, y, f'{i + 4:02}', 'Bold', 10.7, MOSS, 'right')
    b.footer('Select any title to open its plate.')
    for i, c in enumerate(data):
        name = c['slug']
        b.begin(PAPER, f'{i + 1:02}   ' + c['title'], name)
        b.header(
            f"Shot {i + 1:02}    /    {c['duration']:.2f} seconds",
            f"Frame {c['frame']:,}   ·   {code(c['frame'])}",
        )
        b.txt(40, 87, c['title'], 'Display', 33.5, maxw=460)
        b.image('camera/' + name + '.webp', 40, 106, 460)
        b.image('camera/' + name + '-model.webp', 40, 320, 460)
        lower = b.body(40, 556, 460, c['note'], 'Text', 13.4, MOSS, 17.7)
        if lower > 620:
            raise ValueError((name, lower))
        b.rule(40, 619, 500)
        bar = 'Prelude' if c['bar'] == 0 else 'Decay' if c['bar'] is None else 'Bar ' + str(c['bar'])
        for j, (k, v) in enumerate(
            [
                ('Lens', f"{c['lens']:.1f} mm"),
                ('Iris', f"f/{c['aperture']:.1f}"),
                ('Focus', f"{c['focus']:.2f} mm"),
                ('Music', bar),
            ]
        ):
            xx = [40, 164, 270, 417][j]
            b.label(xx, 641, k, size=8)
            b.txt(xx, 660, v, 'Medium', 13)
        b.txt(
            40,
            691,
            f"Frames {c['first']:,} to {c['last']:,}   /   {c['objects']:,} objects   /   {c['actions']:,} actions   /   {c['materials']} materials",
            'Text',
            10.8,
            SAGE,
        )
        b.footer(
            'Six Feet of Summer    /    The camera book',
            link=('Explore this shot online', SITE + 'camera-book/#' + name),
        )
    credits(b)
    endpaper(b, 'From the lavender to the nest.', 'The camera book')
    b.finish(36)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('books', nargs='*')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    fonts()
    for key in args.books or ['story', 'field', 'camera']:
        {'story': storybook, 'field': diary, 'camera': camera}[key]()
