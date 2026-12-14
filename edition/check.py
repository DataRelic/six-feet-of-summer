"""Audit the portable book and the original evidence without needing Blender or the production drives."""

from collections import Counter
import csv
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
import re
import subprocess
from urllib.parse import unquote, urlsplit

from PIL import Image
import soundfile as sf
from pypdf import PdfReader

from links import check_destination
from notebook import REPO, SITE, YOUTUBE
from press import PDFS, cam_data, stats
from web.build import BOOK, JOURNAL, ROOT, ROUTES, contents, read_roll, pictures

PCM = 'c420ff4f636f7e131f30082dd1a82678f29a8e54374b048341b5a3190145ec4c'
CLOCK = json.loads((JOURNAL / 'performance.json').read_text(encoding='utf8'))


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.file = file
        self.ids = set()
        self.links = []
        self.heads = 0
        self.feature = False
        self.feed(file.read_text(encoding='utf8'))
        self.close()
        assert self.heads == 1 and self.feature, file

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if tag == 'img':
            assert 'alt' in info and 'width' in info and 'height' in info, info
        if tag == 'h1':
            self.heads += 1
        if tag == 'body':
            assert info['data-video'] == YOUTUBE.split('/')[-1]
        if info.get('data-film') == 'feature' and 'data-local' not in info:
            self.feature = True
        if tag in ('video', 'iframe', 'audio'):
            raise ValueError('Media must be requested by the reader')
        if 'id' in info:
            assert info['id'] not in self.ids, (self.file, info['id'])
            self.ids.add(info['id'])
        for k in ['src', 'href']:
            if k in info:
                if info[k].startswith('http'):
                    assert tag == 'a'
                self.links.append(info[k])
        if 'srcset' in info:
            self.links.extend(v.strip().split()[0] for v in info['srcset'].split(','))
        if info.get('property') == 'og:image':
            self.links.append(info['content'])


def links(folder):
    pages = {p.resolve(): Page(p) for p in folder.rglob('index.html')}
    assert {str(p.parent.relative_to(folder)).replace('.', '') for p in pages} == ROUTES
    for p, page in pages.items():
        if p.parent.name == 'camera-book':
            page.ids.update(c['slug'] for c in cam_data())
        if p.parent.name == 'listen':
            page.ids.update(c['slug'] for c in CLOCK['sections'])
    for p, page in pages.items():
        for a in page.links:
            url = urlsplit(a)
            if url.scheme:
                assert url.scheme == 'https', a
                if a.startswith((REPO + '/blob/main/', REPO + '/tree/main/')):
                    assert (ROOT / a.split('/main/')[1].split('#')[0]).exists(), a
                continue
            assert not url.netloc, a
            dest = (p.parent / unquote(url.path)).resolve() if url.path else p
            if dest.is_dir():
                dest = dest / 'index.html'
            assert dest.is_relative_to(folder) and dest.is_file(), (p, a)
            if url.fragment:
                assert url.fragment in pages[dest].ids, (p, a)
    for name in re.findall(r'url\("([^"]+)"\)', (folder / 'ui/summer.css').read_text()):
        assert (folder / 'ui' / name).is_file()
    # Resolve release addresses against the actual pages before the owner opens the site.
    addresses = set()
    for text in (ROOT / 'README.md', JOURNAL / 'README.md', JOURNAL / 'After-the-film.md'):
        md = text.read_text(encoding='utf8')
        assert SITE in md and YOUTUBE in md and '@@' not in md
        for ref in re.findall(r'\]\(([^)]+)\)|(?:href|src)="([^"]+)"', md):
            addr = ref[0] or ref[1]
            if urlsplit(addr).scheme or urlsplit(addr).netloc:
                check_destination(addr)
                if addr.startswith(SITE):
                    addresses.add(addr)
            else:
                assert (text.parent / unquote(urlsplit(addr).path)).resolve().exists(), (text, addr)
    for filename in PDFS.values():
        doc = PdfReader(BOOK / 'print' / filename)
        for page in doc.pages:
            for annotation in page.get('/Annots', []):
                uri = annotation.get_object().get('/A', {}).get('/URI', '')
                if uri:
                    check_destination(uri)
                if uri.startswith(SITE):
                    addresses.add(uri)
    for url in addresses:
        relative = urlsplit(url.removeprefix(SITE))
        target = folder / relative.path / 'index.html'
        assert target in pages and (not relative.fragment or relative.fragment in pages[target].ids), url
    print(len(addresses), 'unique release links from GitHub and PDF files matched to the web book')
    print(
        len(pages), 'routes ·', sum(len(p.links) for p in pages.values()), 'link, anchor and asset checks'
    )


def sources():
    for key, expected in [('story', 16), ('field', 28), ('camera', 36)]:
        pdf = PdfReader(BOOK / 'print' / PDFS[key], strict=True)
        assert len(pdf.pages) == expected and len(pdf.outline) > 2
        links = [
            a.get_object().get('/A', {}).get('/URI') for page in pdf.pages for a in page.get('/Annots', [])
        ]
        assert YOUTUBE in links
    stats_copy = stats()
    assert [stats_copy[k] for k in ('total', 'final', 'milliseconds', 'all_ms')] == [
        6410,
        4320,
        4438463,
        6819925,
    ]
    with (JOURNAL / 'exposures.csv').open(encoding='utf8') as h:
        kept = Counter(int(x['frame']) for x in csv.DictReader(h) if int(x['in_cut']))
    assert kept == Counter(range(1, 4321))
    with (JOURNAL / 'archive.csv').open(encoding='utf8') as h:
        for row in csv.DictReader(h):
            item = ROOT / row['file']
            assert (
                item.stat().st_size == int(row['bytes'])
                and sha256(item.read_bytes()).hexdigest() == row['sha256']
            )
    shots = cam_data()
    assert [f for c in shots for f in range(c['first'], c['last'] + 1)] == list(range(1, 4321))
    for s in shots:
        for path in ('camera/{slug}.webp', 'camera/{slug}-model.webp', 'thumbs/{slug}.webp'):
            assert (BOOK / path.format(**s)).is_file()
        assert s['first'] <= s['frame'] <= s['last'] and (ROOT / f'film/{s["module"]}.py').exists()
    for p in BOOK.rglob('*'):
        if p.suffix in ('.jpg', '.png', '.webp'):
            with Image.open(p) as im:
                im.load()
    for f in (BOOK / 'records').iterdir():
        source = ROOT / 'score' if f.name == 'harrison.csv' else JOURNAL
        assert f.read_bytes() == (source / f.name).read_bytes()
    print(
        f'{len(shots)} cameras · 80 PDF pages · {len(kept)} retained frames · all credited images readable'
    )


def soundtrack():
    mix = sha256()
    frames = 0
    for index, s in enumerate([*CLOCK['sections'], CLOCK['duet']]):
        tracks = read_roll(BOOK / f'reels/{index:02d}.js', index, s['sha256'])
        if 'samples' in s:
            n = s['samples']
        else:
            assert s['start'] == frames
            frames = s['end']
            n = 2000 * (frames - s['start'])
        decoded = []
        for data in tracks:
            f = BytesIO(data)
            assert sf.info(f).subtype == 'PCM_24'
            f.seek(0)
            samples, rate = sf.read(f, dtype='int32')
            assert rate == 48000 and samples.shape == (n, 2)
            decoded.append(samples)
        if 'samples' not in s:
            mix.update((decoded[0] + decoded[1]).astype('<i4').tobytes())
    assert mix.hexdigest() == PCM and frames == 4320
    for notes in (CLOCK['time'][0:48:12], [t for t, _ in CLOCK['tea']]):
        assert [round(t - notes[0] + 0.25, 6) for t in notes] == CLOCK['duet']['attacks']
    print(
        '34 lossless tracks · four matched attacks · 8,640,000 stereo sample pairs sum to the original mix'
    )
    for key in ('mix', 'strings', 'rain', 'opening', 'china', 'both'):
        src = BOOK / 'audio' / (key + '.m4a')
        length = 180 if key in ('mix', 'strings', 'rain') else 4.5
        audio = json.loads(
            subprocess.check_output(
                ['ffprobe', '-loglevel', 'error', '-of', 'json', '-show_streams', '-show_format', str(src)]
            )
        )
        (stream,) = audio['streams']
        assert (stream['codec_name'], stream['channels'], stream['sample_rate']) == ('aac', 2, '48000')
        assert abs(float(stream['duration']) - length) < 0.001
        if key not in ('rain', 'china'):
            assert 'CC BY-SA 4.0' in audio['format']['tags']['comment']
        subprocess.run(
            ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(src), '-f', 'null', '-'], check=True
        )
    print('Six native audio editions decoded and checked for length, format and attribution')


def tc(t):
    h, m, s = t.split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def screenings():
    total = 0
    for key, n in {'SixFeetOfSummer': 4320, 'coronet': 184, 'flight': 490, 'passenger': 361}.items():
        src = BOOK / f'media/{key}.mp4'
        assert len(pictures(src)) == n
        vtt = src.with_suffix('.en.vtt').read_text(encoding='utf8')
        assert vtt.startswith('WEBVTT\n\n')
        cues = vtt.strip().split('\n\n')[1:]
        assert len(cues) > 0 and (n != 4320 or len(cues) == 39)
        last = 0
        for c in cues:
            stamp, words = c.split('\n', 1)
            a, b = map(tc, stamp.split(' --> '))
            assert last <= a < b <= n / 24 + 0.001 and words.strip(), (key, stamp)
            total += 1
            last = b
        subprocess.run(
            [
                'ffmpeg',
                '-nostdin',
                '-loglevel',
                'error',
                '-xerror',
                '-threads',
                '4',
                '-i',
                str(src),
                '-map',
                '0:v:0',
                '-map',
                '0:a:0',
                '-f',
                'null',
                '-',
            ],
            check=True,
        )
    print(f'4 complete screening files · {total} timed sound captions')


if __name__ == '__main__':
    print(len(contents()), 'checksums passed')
    links(BOOK)
    sources()
    soundtrack()
    screenings()
