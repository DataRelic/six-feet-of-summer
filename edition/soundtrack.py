"""Cut the two original 24-bit stereo tracks into synchronized, addressable listening passages."""

import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'film'))
from music import MUSIC_IN, TIMES, VIOLIN, BASS, TEA, END, FPS  # noqa: E402
from cut import CUT  # noqa: E402

RATE = 48000
N = END * RATE
BOOK = ROOT / 'book'
OUT = BOOK / 'reels'
PARTS = [
    (
        'jewel',
        'The first plink',
        'The room is already open when the players arrive. Turn up the garden and listen for the wings under the rain.',
    ),
    (
        'towers',
        'Four towers',
        'Listen above the repeated low G. The high notes come down one at a time. After the fourth, listen to the air between phrases.',
    ),
    (
        'stairs',
        'A falling scale',
        'The bass puts a floor under each run. A splash knocks it away. Follow the small marks below the violin line.',
    ),
    (
        'gossamer',
        'Under cover',
        'The wind shifts across the stereo field. As the light turns green, the first of six drops lands on the roof of a leaf.',
    ),
    (
        'passenger',
        'A grain breaks loose',
        'At 0:56 a sticky thread stretches to breaking point. Try the garden alone for the sound of the pollen striking the hairs.',
    ),
    (
        'lee',
        'One claw',
        'There are three scuffs in quick succession just before the wet slap. Then the buzz moves across your head.',
    ),
    (
        'below',
        'The waterline',
        'At 1:18 the garden loses its high frequencies. The musicians are still sitting in a recital hall in Kansas. Listen as the surface breaks again.',
    ),
    (
        'ocelli',
        'Four blades',
        'Three thunderclaps follow the light. Listen low for a creak under each of the four descending notes. The pitches are different this time.',
    ),
    (
        'lanterns',
        'A missed beat',
        'After the dry sound of the seeds, listen for the wingbeat dropping out at the impact. It takes a few attempts to start again.',
    ),
    (
        'coronet',
        'The coronet',
        'The full ensemble returns at bar 85. The first splash lands with it. The very high ping a second later belongs to another drop breaking loose.',
    ),
    (
        'brink',
        'The curtain',
        'The sound of the waterfall grows from almost nothing. A dozen high, quiet drips will pick out the climbing line.',
    ),
    (
        'ladder',
        'Two sides of a gap',
        'Follow the held D below the climb. Two separate masses of water go by the listener, then a single metal note rings inside the splash.',
    ),
    (
        'sidewind',
        'Flying paper',
        'There is a run of twelve soft breaths from one side of the picture to the other. The violin is much easier to follow with the garden turned down.',
    ),
    (
        'eclipse',
        'In the sun',
        'The weather draws back for the last exposed notes. The next strong entry starts a long unbroken camera move.',
    ),
    (
        'haven',
        'The last chord',
        'The last notes of the concerto have room to ring. Listen for the delicate patter of feet beneath the decay and the two small buzzes that answer.',
    ),
    (
        'tea',
        'Four drops',
        'The china rings at the same pitch every time. Four different bubbles carry the opening notes two octaves higher. One final drop lands in metal.',
    ),
]


def b64(arr):
    buf = BytesIO()
    sf.write(buf, arr, RATE, subtype='PCM_24', format='FLAC')
    # Verify the stored bit depth on both tracks before the book gets them.
    decoded, rate = sf.read(BytesIO(buf.getvalue()), dtype='int32')
    if rate != RATE or not np.array_equal(arr, decoded):
        raise ValueError('Loss in the sample archive')
    return base64.b64encode(buf.getvalue()).decode('ascii')


def pcm(name):
    a, r = sf.read(ROOT / f'local-media/{name}.wav', dtype='int32')
    if r != RATE or a.shape[1] != 2:
        raise ValueError(name)
    return a


def peaks(x):
    ampl = np.max(abs(x.astype('float32').reshape(1440, -1)), axis=1)
    return np.round(255 * np.sqrt(ampl / ampl.max())).astype('int32').tolist()


def store(index, audio):
    tracks = [b64(track) for track in audio]
    # A single script per passage on disk. HTTPS serves the extracted FLAC bytes.
    (OUT / f'{index:02d}.js').write_text(
        'window.summerReel(' + str(index) + ',' + json.dumps(tracks, separators=(',', ':')) + ');\n',
        encoding='ascii',
        newline='\n',
    )
    return [sha256(base64.b64decode(x)).hexdigest() for x in tracks]


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    a = round(MUSIC_IN * RATE)
    musicians = pcm('presto')
    garden = pcm('garden')
    score = np.zeros_like(garden)
    score[a : a + len(musicians)] = musicians
    if garden.shape != (N, 2) or not np.array_equal((score + garden), pcm('summer')):
        raise ValueError('The rolls do not sum to the issued print')
    rows = {s.slug: s.first - 1 for s in CUT}
    rows['tea'] = 166 * FPS
    rows['end'] = END * FPS
    sections = []
    for i, (slug, title, note) in enumerate(PARTS):
        start = rows[slug]
        end = rows[PARTS[i + 1][0]] if i + 1 < len(PARTS) else rows['end']
        window = slice(start * 2000, end * 2000)
        digests = store(i, [track[window] for track in [score, garden]])
        sections.append(dict(slug=slug, title=title, note=note, start=start, end=end, sha256=digests))
    offsets = [round((t - 0.25) * RATE) for t in (TIMES[0], TEA[0][0])]
    length = round(4.5 * RATE)
    duet = store(
        len(PARTS), [track[start : start + length] for track, start in zip([score, garden], offsets)]
    )
    attacks = [(round(t * RATE) - offsets[1]) / RATE for t, _ in TEA]
    assert attacks == [(round(t * RATE) - offsets[0]) / RATE for t in TIMES[0:48:12]]
    clock = dict(
        rate=RATE,
        fps=FPS,
        sections=sections,
        peaks=[peaks(score), peaks(garden)],
        duet=dict(roll=len(PARTS), sha256=duet, attacks=attacks, samples=length),
        time=[round(t, 6) for t in TIMES],
        violin=VIOLIN,
        bass=list(map(int, BASS)),
        tea=[[round(t, 6), v] for t, v in TEA],
    )
    (ROOT / 'journal/performance.json').write_text(
        json.dumps(clock, separators=(',', ':'), ensure_ascii=False) + '\n', encoding='utf8', newline='\n'
    )
    print(f'{len(sections)} paired passages · {N:,} stereo samples · exact sum')


if __name__ == '__main__':
    build()
