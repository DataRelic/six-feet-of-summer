"""Check every page, then make contact sheets and full-size pages for visual inspection."""

from pathlib import Path
from hashlib import file_digest
import subprocess
from PIL import Image, ImageDraw
from pypdf import PdfReader
from links import check_destination
from notebook import SITE, YOUTUBE

ROOT = Path(__file__).resolve().parents[1]
TEMP = ROOT / 'tmp/pdfs'
DOCS = {
    'story': ('Six-Feet-of-Summer', 16, 4, 276),
    'field': ('A-Storm-at-Wing-Height', 28, 7, 174),
    'camera': ('The-Camera-Book', 36, 8, 146),
}


def inspect(key, name, pages, columns, width):
    src = ROOT / 'output/pdf' / (name + '.pdf')
    dest = ROOT / 'book/print' / src.name
    with src.open('rb') as a, dest.open('rb') as b:
        assert file_digest(a, 'sha256').digest() == file_digest(b, 'sha256').digest()
    doc = PdfReader(src, strict=True)
    assert len(doc.pages) == pages
    for n, p in enumerate(doc.pages):
        txt = p.extract_text()
        if any(x in txt for x in ('\ufffd', '\0', '@SITE', 'PLACEHOLDER', 'Users\\')):
            raise ValueError(f'Invalid text in {name} on page {n + 1}')
    links = [link.get_object() for p in doc.pages for link in p.get('/Annots', [])]
    links_out = [link.get('/A', {}).get('/URI', '') for link in links]
    assert YOUTUBE in links_out and SITE in links_out
    assert (
        sum(x.startswith(SITE) and '#' in x for x in links_out)
        == {'story': 0, 'camera': 31, 'field': 21}[key]
    )
    for address in links_out:
        if address:
            check_destination(address)
    d = TEMP / key
    d.mkdir(exist_ok=True, parents=True)
    subprocess.run(['pdftoppm', '-scale-to', '1060', '-png', str(src), str(d / 'proof')], check=True)
    height = round(float(doc.pages[0].mediabox.height) / float(doc.pages[0].mediabox.width) * width)
    out = Image.new(
        'RGB', ((width + 7) * columns, (height + 19) * ((pages + columns - 1) // columns)), '#565b57'
    )
    pen = ImageDraw.Draw(out)
    for i in range(pages):
        p = d / f'proof-{i + 1:02}.png'
        with Image.open(p) as page:
            page.thumbnail((width, height), Image.Resampling.LANCZOS)
            x = (i % columns) * (width + 7)
            y = (i // columns) * (height + 19)
            out.paste(page, (x, y))
            pen.text((x, y + height + 1), str(i + 1), fill='white')
    out.save(TEMP / f'{key}-proof.jpg', quality=94)
    print(key, pages, len(links), 'links', flush=True)


if __name__ == '__main__':
    for key, data in DOCS.items():
        inspect(key, *data)
