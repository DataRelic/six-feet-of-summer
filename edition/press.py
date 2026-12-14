"""Bind the journal, picture story, camera book and listening room for web and disk."""

from __future__ import annotations

import csv
from collections import defaultdict
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import shutil

from jinja2 import Environment, FileSystemLoader, StrictUndefined
import markdown

from notebook import (
    AFTER,
    BYLINE,
    DATE,
    DIARY,
    LEDE,
    LICENSE,
    OPENING,
    PROMPT,
    RECORDING,
    REPO,
    SCORE,
    SITE,
    STORY,
    YOUTUBE,
)
from plates import PLATES

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'book'
JOURNAL = ROOT / 'journal'
TEMPLATES = Path(__file__).parent / 'templates'
RACK = {'field': 'A storm at wing height', 'story': 'Six Feet of Summer', 'camera': 'The camera book'}
PDFS = {
    'field': 'A-Storm-at-Wing-Height.pdf',
    'story': 'Six-Feet-of-Summer.pdf',
    'camera': 'The-Camera-Book.pdf',
}
PAGES = {
    '': 'Field journal',
    'watch': 'Watch the film',
    'camera-book': 'The camera book',
    'listen': 'Listening room',
    'story': 'Picture story',
    'screening-room': 'Screening room',
    'after': 'After the film',
    'production': 'Production notes',
    'brief': 'The original brief',
    'credits': 'Sources & credits',
}
SAMPLES = {'jewel': 'The world inside', 'lanterns': 'A dandelion clock', 'eclipse': 'The last eight notes'}
DAILIES = {
    'coronet': (
        'Coronet',
        '10:28',
        '0:07.67',
        'neck-first',
        'The first crossing. Look at the drop above the splash. In the finished film it hangs from a leaf until the impact shakes it free.',
    ),
    'flight': (
        'First Flight',
        '11:15',
        '0:20.42',
        'flight',
        'The first 490 frames. Listen for the silence the strings leave after the lavender. The bee has the garden to herself.',
    ),
    'passenger': (
        'The Passenger',
        '11:41',
        '0:15.04',
        'grain',
        'The whole detour on a grain of pollen. Watch the background when the grain gets small again. The next subject is already there.',
    ),
}
# Asset labels also supply accessible names in the magnifier and in the picture story.
ALT = {
    'invitation': 'Concept painting of the bee banking through a splash towards a drop full of purple lavender.',
    'worker': 'A side view on a plain grey stage, with the wings in motion and the hind leg loaded with pollen.',
    'clear': 'Amber light along the bee’s wing against the pale sky.',
    'spray': 'Cold highlights and bright blue spray in a bank of dark purple flowers.',
    'mist': 'Mist veils the bee and softens the sky to warm grey.',
    'stem': 'A flower hangs off the left edge of the glass bead.',
    'florets': 'The centre of the flower is now visible within the drop.',
    'soft': 'The passing drop is a wide blur with just a hint of a face.',
    'sharp': 'The bee’s head appears upside down inside the falling water.',
    'leaf-first': 'The bee is almost black against a very bright, even yellow-green ceiling.',
    'leaf-second': 'Blue-green pools of moving shadow between the raised veins of the leaf.',
    'pool-first': 'The bee is almost invisible in a wash of white-blue light.',
    'pool-second': 'The dark bee is legible beyond an uneven blue water surface.',
    'portrait-first': 'A smooth, dark forehead with wide highlights in the eyes.',
    'portrait-second': 'Fine brown hairs rise between the antennae above the newly faceted eyes.',
    'petals-first': 'Orange petals close around a bee washed in light.',
    'petals-second': 'A clear dark shape in a V-shaped opening between petals.',
    'fern': 'Dark, overlapping fronds fill the landing shot.',
    'clearing': 'A clear view of her feet on the soil, the dark entrance just beyond.',
    'door-first': 'A second face only just visible behind the earth at the edge of the tunnel.',
    'door-second': 'The second worker is in the light and two feelers touch.',
    'neck-first': 'A round drop already in flight in the first workprint of the splash.',
    'neck-second': 'A thin neck reaches from the upper edge of the frame into the hanging drop.',
    'impact': 'A ring of water opening around the bee on a leaf.',
    'view': 'Two antennae against the storm, with high grass to either side.',
    'fall': 'A broad blade of grass sweeps through a flash of lightning.',
    'flower': 'A marigold beside a dark green iron leg.',
    'face': 'Two shining eyes, orange pollen and fine tawny hairs seen head on.',
    'beat-1': 'First bend. Lavender at the left, with a gap beyond the worker.',
    'beat-2': 'Second bend. A bright opening between two tall stems.',
    'beat-3': 'Third bend. The bee banks into a line of wet purple blooms.',
    'beat-4': 'Fourth bend. A flower sweeps close to the camera.',
    'garden': 'A garden bench seen from the house, with a pot of lavender at one end and a marigold at the other.',
    'window': 'Sunlight broken up by the tiny facets on the surface of the bee’s eye.',
    'white': 'A bumblebee surrounded by drifting dandelion seeds.',
    'under': 'Underwater view of the bee passing overhead.',
    'cover': 'A bumblebee in a crown of water. Six Feet of Summer, a film by Astra.',
    'eye': 'A shining eye under a peaked yellow brow.',
    'basket': 'Her antennae reach forward as the camera drops towards the basket of pollen.',
    'waterfall': 'The bee about to thread a narrow waterfall.',
    'descent': 'A view up through blue water to the underside of a bee.',
}
ALT.update({slug: alt for slug, _, alt in STORY})


def write(path, txt):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (txt.rstrip() + '\n').encode()
    if not path.is_file() or path.read_bytes() != data:
        path.write_bytes(data)


def picture(slug):
    if slug in ('cover', 'share'):
        return f'art/{slug}.jpg'
    if slug == 'coronet':
        return 'art/coronet.webp'
    for d in ('studies', 'stills', 'camera'):
        if (BOOK / d / f'{slug}.webp').is_file():
            return f'{d}/{slug}.webp'
    raise ValueError('Missing picture ' + slug)


def cam_data():
    cameras = json.loads((JOURNAL / 'cameras.json').read_text(encoding='utf8'))
    timings = defaultdict(int)
    with (JOURNAL / 'exposures.csv').open(encoding='utf8') as fh:
        for r in csv.DictReader(fh):
            if int(r['in_cut']):
                timings[r['shot']] += int(r['milliseconds'])
    for i, c in enumerate(cameras):
        f, c['alt'], c['note'] = PLATES[c['slug']]
        if f != c['frame'] or c['number'] != i + 1:
            raise ValueError('Wrong edition of the plates')
        c['duration'] = round((c['last'] - c['first'] + 1) / 24, 2)
        c['render_ms'] = timings[c['slug']]
    return cameras


def stats():
    with (JOURNAL / 'exposures.csv').open(encoding='utf8') as fh:
        rows = list(csv.DictReader(fh))
    kept = [r for r in rows if int(r['in_cut'])]
    return dict(
        total=len(rows),
        final=len(kept),
        milliseconds=sum(int(r['milliseconds']) for r in kept),
        all_ms=sum(int(r['milliseconds']) for r in rows),
        size=sum(int(r['bytes']) for r in kept),
    )


def source_text(path):
    """Typeset only repository documents. Local source links open their actual GitHub targets."""
    text = (ROOT / path).read_text(encoding='utf8')
    if path == 'HANDOFF.md':
        text = text.replace(
            '[Open the image that sold the idea.](references/bumblebee.png) Spend a minute with it before reading on.',
            'The original pitch painting is reproduced above.',
        )
    if path == 'PRODUCTION.md':
        text = re.sub('^# [^\\n]+\\n', '', text, count=1)
    html = markdown.markdown(text, extensions=['fenced_code', 'tables', 'sane_lists', 'toc'])

    def target(m):
        p = m.group(1)
        if p.startswith(('https://', 'http://', '#')):
            return m.group(0)
        if p == 'references/bumblebee.png':
            return 'href="../studies/invitation.webp"'
        if p.startswith(('book/sets/', 'book/media/', 'book/print/')):
            return f'href="../{p[5:]}"'
        if p in (
            'score/harrison.csv',
            'journal/exposures.csv',
            'journal/cameras.json',
            'journal/archive.csv',
        ):
            return f'href="../records/{p.split("/")[-1]}"'
        if p == 'CREDITS.md':
            return 'href="../credits/index.html"'
        if p == 'PRODUCTION.md':
            return 'href="../production/index.html"'
        if p == 'HANDOFF.md':
            return 'href="../brief/index.html"'
        return f'href="{REPO}/{"tree" if p.endswith("/") else "blob"}/main/{p}"'

    return re.sub(r'href="([^"]+)"', target, html)


def file_size(name):
    n = (BOOK / name).stat().st_size
    return f'{n / 1e6:.1f} MB' if n >= 10**6 else f'{max(1, round(n / 1000))} kB'


def img_desc(key):
    return ALT[key]


def moments(cameras):
    """Give each selected diary entry a little lead-in to its moment in the finished film."""
    starts = {c['slug']: (c['first'] - 1) // 24 for c in cameras}
    cuts = {
        'crossing': 'coronet',
        'four': 'towers',
        'second-lens': 'headwind',
        'vault': 'vault',
        'passenger': 'passenger',
        'claw': 'lee',
        'pond': 'below',
        'storm': 'ocelli',
        'portrait': 'ladder',
        'orange': 'detonation',
        'repairs': 'coronet',
        'print': 'eclipse',
    }
    cues = {name: starts[shot] for name, shot in cuts.items()}
    # The afterword follows four moments within the single closing camera move.
    cues.update(fern=159, answer=162, distance=165, tea=169)
    return {name: (t, f'{t // 60}:{t % 60:02d}') for name, t in cues.items()}


def bind():
    records = BOOK / 'records'
    records.mkdir(exist_ok=True)
    for name in ('harrison.csv', 'cameras.json', 'archive.csv', 'exposures.csv'):
        shutil.copyfile((ROOT / 'score' if name == 'harrison.csv' else JOURNAL) / name, records / name)
    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    cameras = cam_data()
    clock = json.loads((JOURNAL / 'performance.json').read_text(encoding='utf8'))
    env.globals.update(
        picture=picture,
        alt=img_desc,
        repo=REPO,
        recording=RECORDING,
        score=SCORE,
        license=LICENSE,
        youtube=YOUTUBE,
        youtube_id=YOUTUBE.rsplit('/', 1)[-1],
        byline=BYLINE,
        lede=LEDE,
        opening=OPENING,
        prompt=PROMPT,
        date=DATE,
        diary=DIARY,
        after=AFTER,
        story=STORY,
        cameras=cameras,
        clock=clock,
        pdfs=PDFS,
        rack=RACK,
        source=source_text,
        filesize=file_size,
        dailies=DAILIES,
        samples=SAMPLES,
        moments=moments(cameras),
    )
    for slug, title in PAGES.items():
        template = (
            'journal'
            if slug in ('', 'after')
            else 'document'
            if slug in ('brief', 'credits', 'production')
            else slug
        )
        html = env.get_template(template + '.html').render(
            slug=slug, title=title, root='../' if slug else './'
        )
        write(BOOK / slug / 'index.html', html)
    data = {p.stem.split('.')[0]: p.read_text(encoding='utf8') for p in (BOOK / 'media').glob('*.en.vtt')}

    def module(path, key, obj):
        write(
            BOOK / 'ui' / path,
            'window.' + key + ' = ' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + ';',
        )

    module('captions.js', 'summerCaptions', data)
    module('plates.js', 'summerPlates', cameras)
    module('music.js', 'summerMusic', clock)
    module('answer.js', 'summerAnswer', clock['duet'])


def markdown_edition():
    """Make the web book and the browsable GitHub journal follow the same text and plate choices."""

    def folio(entries, name, headline):
        desk = f'[Illustrated book]({SITE}) · [Camera book]({SITE}camera-book/) · [Listening room]({SITE}listen/)'
        lines = [
            f'[Film]({YOUTUBE}) · {desk} · [Project](../README.md)',
            '# ' + headline,
            '*' + BYLINE + '*',
        ]
        if entries is DIARY:
            lines += [OPENING, '> ' + PROMPT, '*From DataRelic’s brief*']
        for e in entries:
            lines += [f'<a id="{e.slug}"></a>', '## ' + e.time + '　' + e.title]
            n = len(e.photos)
            photos = []
            for slug in e.photos:
                path = '../book/' + picture(slug)
                photos.append(
                    f'<a href="{path}"><img src="{path}" width="{round(98 / n)}%" alt="{escape(ALT[slug])}"></a>'
                )
            lines += [e.paragraphs[0], '\n'.join(photos), '*' + e.caption + '*', *e.paragraphs[1:]]
            if e.cue:
                url = cue_link(e.cue)
                kind = e.cue.split('/')[0]
                label = dict(
                    camera='Compare model and photograph',
                    listen='Hear this passage',
                    media='Play the original workprint',
                    watch='Watch the film',
                )[kind]
                lines.append(f'[{label}]({url})')
        if entries is DIARY:
            lines += [
                '[Watch the film](' + YOUTUBE + ') · [After the film, with spoilers](After-the-film.md)'
            ]
        lines += [
            '[Archive register](archive.csv) · [Exposure log](exposures.csv) · [Lens data](cameras.json) · [Credits](../CREDITS.md)'
        ]
        write(JOURNAL / name, '\n\n'.join(lines))

    folio(DIARY, 'README.md', 'A storm at wing height')
    folio(AFTER, 'After-the-film.md', 'After the film')
    template = (TEMPLATES / 'readme.md').read_text(encoding='utf8')
    write(
        ROOT / 'README.md',
        template.replace('@@VIDEO@@', YOUTUBE).replace('@@SITE@@', SITE).replace('@@REPO@@', REPO),
    )


def cue_link(cue):
    kind, _, topic = cue.partition('/')
    if kind == 'camera':
        return SITE + 'camera-book/#' + topic
    if kind == 'listen':
        return SITE + 'listen/#' + topic
    if kind == 'media':
        return SITE + 'screening-room/#' + topic
    return YOUTUBE


def inventory():
    lines = []
    for p in sorted(BOOK.rglob('*')):
        if not p.is_file() or p.name == 'SHA256SUMS':
            continue
        lines.append(sha256(p.read_bytes()).hexdigest() + '  ' + p.relative_to(BOOK).as_posix())
    write(BOOK / 'SHA256SUMS', '\n'.join(lines))


if __name__ == '__main__':
    bind()
    markdown_edition()
    inventory()
    print('Bound', len(PAGES), 'pages and', len(PLATES), 'camera plates.')
