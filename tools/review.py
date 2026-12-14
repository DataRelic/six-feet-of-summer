"""Check a finished 180-second print, including every decoded frame and audio sync."""

import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'film'))
from cut import CUT
from endcard import FIRST as TITLE
from music import ROOT, FPS, FRAMES, END, MUSIC_IN

RATE = 48000
DECODE = ['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-threads', '5', '-i']
SW, SH = 264, 120


def require(test, message):
    if not test:
        raise ValueError(message)


def inspect(movie):
    info = subprocess.check_output(
        ['ffprobe', '-v', 'error', '-of', 'json', '-show_streams', '-show_format', movie]
    )
    streams = json.loads(info)['streams']
    v, a = streams
    require(v['codec_type'] == 'video' and a['codec_type'] == 'audio', 'Missing streams')
    require(v['r_frame_rate'] == v['avg_frame_rate'] == f'{FPS}/1', 'Frame rate changed')
    require(int(v['nb_frames']) == FRAMES and float(v['duration']) == END, 'Picture duration')
    require(a['channels'] == 2 and int(a['sample_rate']) == RATE, 'Expected stereo at 48 kHz')
    require(abs(float(a['duration']) - END) < 0.001, 'Sound duration')
    require(float(a['start_time']) == float(v['start_time']) == 0.0, 'Stream origins')
    require(v['color_range'] == 'tv' and v['pix_fmt'] == 'yuv420p', 'Viewing format')
    require(v['color_transfer'] == 'iec61966-2-1', 'Expected the sRGB transfer curve')
    require(v['color_space'] == v['color_primaries'] == 'bt709', 'Primaries and YUV conversion')
    print(
        f"{movie.name} | {v['width']} × {v['height']} | {v['codec_name']} + "
        f"{a['codec_name']} | {v['duration']} s",
        flush=True,
    )


def check_stems(master):
    """The image edit and print must share the same sound, right down to the sample."""
    stems = ROOT / 'local-media'
    garden, r1 = sf.read(stems / 'garden.wav', dtype='float32')
    music, r2 = sf.read(stems / 'presto.wav', dtype='float32')
    require(r1 == r2 == RATE and garden.shape == master.shape, 'Edit stem format')
    offset = round(MUSIC_IN * RATE)
    garden[offset : offset + len(music)] += music
    require(np.array_equal(master, garden), 'The edit stems differ from the stereo master')
    print(f'Garden + orchestra | exact PCM match | music at sample {offset}', flush=True)


def sound(movie):
    """Compare both ears to the conformed PCM master in every second of the file."""
    source, rate = sf.read(ROOT / 'local-media/summer.wav', dtype='float32')
    require(rate == RATE and source.shape == (END * RATE, 2), 'Mix length')
    check_stems(source)
    data = subprocess.check_output(
        [*DECODE, movie, '-map', '0:a:0', '-c:a', 'pcm_f32le', '-f', 'f32le', '-']
    )
    heard = np.frombuffer(data, dtype='<f4').reshape(-1, 2)
    require(0 <= len(heard) - len(source) < 1024, 'Unexpected AAC padding')
    heard = heard[: len(source)]
    peak = 20 * np.log10(np.max(np.abs(heard)))
    require(peak < 0.0, f'Clipping risk, {peak:.2f} dBFS')

    def energy(arr):
        return arr.reshape(END, RATE, 2).sum(axis=1, dtype='float64')

    corr = energy(source * heard) / np.sqrt(energy(source**2) * energy(heard**2))
    worst = np.unravel_index(corr.argmin(), corr.shape)
    print(
        f'Peak {peak:.2f} dBFS | weakest zero-lag correlation {corr.min():.6f} '
        f'at second {worst[0]} in {"LR"[worst[1]]}',
        flush=True,
    )
    require(corr.min() > 0.96, 'Check sync, channel order or changed audio')


def projection(movie):
    """Measure brightness, focus and movement. Seek isolated discontinuities by eye."""
    shape = (SH, SW)
    rows = []
    previous = before = None
    flat, duplicates = [], []
    sequence = [shot for shot in CUT for _ in shot.frames()]
    require(len(sequence) == FRAMES, 'Edit length')
    cmd = [
        *DECODE,
        movie,
        '-map',
        '0:v:0',
        '-filter_threads',
        '3',
        '-vf',
        f'scale={SW}:{SH}:flags=area:in_range=tv:out_range=full,format=gray',
        '-fps_mode',
        'passthrough',
        '-f',
        'rawvideo',
        '-',
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as process:
        try:
            for number, shot in enumerate(sequence, 1):
                pixels = process.stdout.read(SW * SH)
                require(len(pixels) == SW * SH, f'Truncated frame {number}')
                lum = np.frombuffer(pixels, dtype='uint8').reshape(shape).astype('float32')
                gradient = 0.5 * (abs(np.diff(lum, axis=1)).mean() + abs(np.diff(lum, axis=0)).mean())
                delta = 0.0 if previous is None else abs(lum - previous).mean()
                if number == shot.first:
                    before = None
                if before is not None:
                    # A one-frame jump surrounded by similar images has a large
                    # A-B/B-C distance and a small A-C distance.
                    rows[-1][-1] = min(rows[-1][-2], delta) - abs(lum - before).mean() * 0.5
                rows.append([number, shot.slug, lum.mean(), lum.std(), gradient, delta, 0.0])
                if 21 <= number < TITLE:
                    if lum.std() < 1.0:
                        flat.append(number)
                    if not delta:
                        duplicates.append(number)
                before, previous = previous, lum
            require(process.stdout.read(1) == b'', 'More frames than the cut')
        finally:
            process.stdout.close()
        require(process.wait() == 0, 'Error decoding picture')
    path = ROOT / 'scratch' / f'{movie.stem}-review.csv'
    path.parent.mkdir(exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as out:
        writer = csv.writer(out)
        writer.writerow(['frame', 'shot', 'mean', 'sd', 'detail', 'motion', 'jump'])
        for row in rows:
            writer.writerow(row[:2] + [round(float(x), 4) for x in row[2:]])
    print(f'{len(rows)} frames decoded | {len(flat)} flat, {len(duplicates)} repeated in action')
    candidates = sorted(rows, key=lambda row: row[-1], reverse=True)[:12]
    print('Review high motion or flashes near', ', '.join(str(row[0]) for row in candidates))
    require(not (flat or duplicates), f'Inspect flat frames {flat[:10]} or repeats {duplicates[:10]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('movie', type=Path, help='Full film in exports, including its extension')
    args = parser.parse_args()
    inspect(args.movie)
    sound(args.movie)
    projection(args.movie)
