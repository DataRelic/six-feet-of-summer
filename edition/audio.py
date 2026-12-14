"""Master standalone stereo listening copies for native media players using the verified book rolls."""

from io import BytesIO
import json
import subprocess

import numpy as np
import soundfile as sf

from notebook import RECORDING, LICENSE
from web.build import BOOK, JOURNAL, read_roll

RATE = 48000
DEST = BOOK / 'audio'


def encode(slug, title, pcm, orchestra):
    path = DEST / (slug + '.m4a')
    artist = (
        'John Harrison, Wichita State University Chamber Players, Robert Turizziani, Astra'
        if orchestra
        else 'Astra'
    )
    credit = (
        (
            f'Vivaldi, Summer III, Presto. Recording © John Harrison. Live, 6 February 2000. {RECORDING} '
            f'Resampled and level adjusted for Six Feet of Summer. CC BY-SA 4.0 {LICENSE}'
        )
        if orchestra
        else 'Original garden sound by Astra for Six Feet of Summer. Produced by DataRelic.'
    )
    if slug in ('mix', 'both'):
        credit += ' Mixed with new garden sounds.'
    if slug in ('opening', 'both'):
        credit += ' Short extract with edge fades.'
    if np.abs(pcm).max() > 1:
        raise ValueError('Overload ' + slug)
    args = [
        'ffmpeg',
        '-nostdin',
        '-loglevel',
        'error',
        '-xerror',
        '-y',
        '-f',
        'f32le',
        '-ar',
        str(RATE),
        '-ac',
        '2',
        '-i',
        'pipe:0',
        '-vn',
        '-c:a',
        'aac',
        '-b:a',
        '256k',
        '-threads',
        '2',
        '-movflags',
        '+faststart',
        '-metadata',
        'title=' + title,
        '-metadata',
        'artist=' + artist,
        '-metadata',
        'album=Six Feet of Summer',
        '-metadata',
        'comment=' + credit,
        str(path),
    ]
    subprocess.run(args, input=np.ascontiguousarray(pcm, dtype='<f4').tobytes(), check=True)
    print(path.name, len(pcm) / RATE, path.stat().st_size, flush=True)


def rolls(part, index):
    tracks = read_roll(BOOK / f'reels/{index:02d}.js', index, part['sha256'])
    return [sf.read(BytesIO(track), dtype='float32')[0] for track in tracks]


def build():
    DEST.mkdir(exist_ok=True)
    clock = json.loads((JOURNAL / 'performance.json').read_text(encoding='utf8'))
    score = np.zeros((180 * RATE, 2), dtype=np.float32)
    garden = np.zeros_like(score)
    for i, s in enumerate(clock['sections']):
        window = slice(s['start'] * 2000, s['end'] * 2000)
        score[window], garden[window] = rolls(s, i)
    encode('mix', 'The complete film mix', score + garden, True)
    encode('strings', 'Summer III · Orchestra on the film clock', score, True)
    encode('rain', 'The garden alone', garden, False)
    duet = clock['duet']
    a, b = rolls(duet, duet['roll'])
    t = np.arange(len(a)) / RATE
    fade = np.minimum(1, np.minimum(t / 0.015, (len(a) / RATE - t) / 0.23)).astype('float32')[:, None]
    a *= 0.65 * fade
    b *= 6 * fade
    encode('opening', 'Four notes · Strings', a, True)
    encode('china', 'Four notes · Raindrops', b, False)
    encode('both', 'Four notes · Together', a + b, True)


if __name__ == '__main__':
    build()
