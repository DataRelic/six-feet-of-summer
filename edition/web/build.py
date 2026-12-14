"""Bind a verified static web tree from the committed offline book. Requires FFmpeg and Python."""

from __future__ import annotations

import argparse
from base64 import b64decode
from hashlib import file_digest, sha256
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / 'book'
JOURNAL = ROOT / 'journal'
ROUTES = {
    '',
    'after',
    'brief',
    'credits',
    'production',
    'listen',
    'camera-book',
    'watch',
    'screening-room',
    'story',
}
ALLOWED = {
    'art': {'.jpg', '.png', '.webp'},
    'audio': {'.m4a'},
    'camera': {'.webp'},
    'thumbs': {'.webp'},
    'stills': {'.webp'},
    'studies': {'.webp'},
    'media': {'.mp4', '.vtt'},
    'print': {'.pdf'},
    'sets': {'.blend'},
    'records': {'.csv', '.json'},
    'type': {'.ttf', '.woff2', '.txt'},
    'ui': {'.css', '.js'},
    'reels': {'.js'},
}


def contents():
    inventory = {}
    for line in (BOOK / 'SHA256SUMS').read_text(encoding='utf8').splitlines():
        expected, name = line.split('  ', 1)
        if name in inventory or not re.fullmatch('[a-zA-Z0-9][-a-zA-Z0-9_./\\[\\]]*', name) or '..' in name:
            raise ValueError(f'Bad inventory entry {name}')
        file = BOOK / name
        if file.is_symlink() or not file.resolve().is_relative_to(BOOK):
            raise ValueError(name)
        folder = file.parent.relative_to(BOOK).as_posix()
        if file.name == 'index.html' and (folder == '.' or folder in ROUTES):
            pass
        elif file.suffix not in ALLOWED.get(folder, set()):
            raise ValueError(f'Unexpected document in book {name}')
        with file.open('rb') as source:
            if file_digest(source, 'sha256').hexdigest() != expected:
                raise ValueError('Book checksum mismatch for ' + name)
        inventory[name] = file
    actual = {p.relative_to(BOOK).as_posix() for p in BOOK.rglob('*') if p.is_file()}
    if actual != set(inventory) | {'SHA256SUMS'}:
        raise ValueError('Unregistered or missing book files')
    return inventory


def read_roll(path, i, expected):
    payload = path.read_text(encoding='ascii').strip()
    prefix = f'window.summerReel({i},'
    if not payload.startswith(prefix) or not payload.endswith(');'):
        raise ValueError(path.name)
    pair = [b64decode(encoded, validate=True) for encoded in json.loads(payload[len(prefix) : -2])]
    if (
        len(pair) != 2
        or any(track[:4] != b'fLaC' for track in pair)
        or [sha256(track).hexdigest() for track in pair] != expected
    ):
        raise ValueError('Damaged listening copy ' + path.name)
    return pair


def sound_files(destination):
    clock = json.loads((JOURNAL / 'performance.json').read_text(encoding='utf8'))
    destination.mkdir()
    for i, section in enumerate([*clock['sections'], clock['duet']]):
        tracks = read_roll(BOOK / f'reels/{i:02d}.js', i, section['sha256'])
        for j, track in enumerate(tracks):
            (destination / f'{i:02d}-{j}.flac').write_bytes(track)


def pictures(path):
    """Return the compressed video samples in decoding order, checking the frame clock."""
    data = subprocess.check_output(
        [
            'ffprobe',
            '-v',
            'error',
            '-select_streams',
            'v:0',
            '-show_packets',
            '-show_entries',
            'packet=pts_time,data_hash,flags',
            '-show_data_hash',
            'sha256',
            '-of',
            'json',
            str(path),
        ]
    )
    rows = json.loads(data)['packets']
    if 'K' not in rows[0]['flags'] or any(
        abs(t - i / 24) > 0.00001 for i, t in enumerate(sorted(float(r['pts_time']) for r in rows))
    ):
        raise ValueError(f'Missing keyframe or irregular time in {path}')
    return [r['data_hash'] for r in rows]


def split_shots(dest):
    """Only on the web. The local book already has random access to the full print."""
    source = BOOK / 'media/SixFeetOfSummer.mp4'
    shots = json.loads((BOOK / 'records/cameras.json').read_text(encoding='utf8'))
    master = pictures(source)
    if len(master) != 4320 or len(shots) != 31:
        raise ValueError('Wrong cut')
    dest.mkdir()
    boundaries = ','.join(str(s['first'] - 1) for s in shots[1:])
    ff = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror']
    # Cut on closed GOPs so the first displayed picture of each clip stands alone.
    with TemporaryDirectory() as work:
        subprocess.run(
            ff
            + [
                '-i',
                str(source),
                '-map',
                '0:v:0',
                '-c',
                'copy',
                '-f',
                'segment',
                '-segment_frames',
                boundaries,
                '-reset_timestamps',
                '1',
                '-avoid_negative_ts',
                'disabled',
                str(Path(work) / '%02d.mp4'),
            ],
            check=True,
        )
        for number, s in enumerate(shots):
            first, last = s['first'] - 1, s['last']
            if not re.fullmatch('[a-z]+', s['slug']):
                raise ValueError(s['slug'])
            clip = dest / (s['slug'] + '.mp4')
            # A separate AAC edit list trims encoder priming and pre-roll at each cut.
            subprocess.run(
                ff
                + [
                    '-i',
                    str(Path(work) / f'{number:02d}.mp4'),
                    '-ss',
                    f'{first / 24:.8f}',
                    '-t',
                    f'{(last - first) / 24:.8f}',
                    '-i',
                    str(source),
                    '-map',
                    '0:v:0',
                    '-map',
                    '1:a:0',
                    '-c',
                    'copy',
                    '-map_metadata',
                    '1',
                    '-movflags',
                    '+faststart',
                    str(clip),
                ],
                check=True,
            )
            if pictures(clip) != master[first:last]:
                raise ValueError(f'Video changed in {clip.name}')
    print(f'{len(shots)} independent loops · {len(master)} identical video samples', flush=True)


def for_web(path, origin):
    text = path.read_text(encoding='utf8')
    text = text.replace('/index.html', '/')
    if path.name == 'index.html':
        folder = path.parent.relative_to(BOOK).as_posix()
        here = origin + ('' if folder == '.' else folder + '/')
        head = (
            f'<link rel="canonical" href="{escape(here)}">\n'
            f'  <meta property="og:url" content="{escape(here)}">\n  '
        )
        text = text.replace('<title>', head + '<title>', 1).replace('<body ', '<body data-stream ', 1)
        text = re.sub(
            r'(<meta property="og:image" content=")[^"]+', r'\g<1>' + escape(origin) + 'art/share.jpg', text
        )
    return text


def build(dest, origin, env):
    parsed = urlsplit(origin)
    if (
        parsed.scheme != 'https'
        or not parsed.hostname
        or parsed.netloc != parsed.hostname
        or parsed.path not in ('', '/')
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError('Set the website origin to its HTTPS root')
    origin = origin.rstrip('/') + '/'
    inventory = contents()
    dest = dest.resolve()
    if dest == BOOK or dest.is_relative_to(BOOK):
        raise ValueError('Choose an empty directory outside the book')
    dest.mkdir(exist_ok=True, parents=True)
    if any(dest.iterdir()):
        raise ValueError('Output directory must be empty')
    for name, path in inventory.items():
        if path.parent.name == 'reels' or path.suffix == '.ttf':
            continue
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix in ('.html', '.js'):
            target.write_text(for_web(path, origin), encoding='utf8', newline='\n')
        else:
            shutil.copyfile(path, target)
    sound_files(dest / 'reels')
    split_shots(dest / 'cuts')
    robots = 'User-agent: *\n'
    if env == 'dev':
        robots += 'Disallow: /\n'
    else:
        robots += 'Allow: /\nSitemap: ' + origin + 'sitemap.xml\n'
        xml = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        ]
        for folder in sorted(ROUTES):
            xml.append('<url><loc>' + escape(origin + (folder + '/' if folder else '')) + '</loc></url>')
        (dest / 'sitemap.xml').write_text('\n'.join(xml + ['</urlset>', '']), encoding='utf8', newline='\n')
    (dest / 'robots.txt').write_text(robots, encoding='utf8', newline='\n')
    print(
        f'Checked {len(inventory)} offline files · staged {len(ROUTES)} routes and 17 pairs of stereo tracks'
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('environment', choices=['dev', 'main'])
    parser.add_argument('destination', type=Path)
    parser.add_argument('--origin', required=True)
    args = parser.parse_args()
    build(args.destination, args.origin, args.environment)
