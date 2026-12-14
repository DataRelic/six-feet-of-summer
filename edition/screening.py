"""Make the repository screening print, sharing original AAC packets and exact shot boundaries."""

from hashlib import file_digest
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'film'))
from cut import CUT  # noqa: E402
from music import END, FPS, FRAMES  # noqa: E402

MASTER = ROOT / 'exports/SixFeetOfSummer.mp4'
OUTPUT = ROOT / 'book/media/SixFeetOfSummer.mp4'


def probe(path):
    info = subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)])
    video, audio = json.loads(info)['streams']
    if (
        (video['width'], video['height']) != (1232, 560)
        or int(video['nb_frames']) != FRAMES
        or video['r_frame_rate'] != '24/1'
        or audio['sample_rate'] != '48000'
        or audio['channels'] != 2
        or abs(float(audio['duration']) - END) > 0.001
        or abs(float(video['duration']) - END) > 0.001
    ):
        raise ValueError(f'Unexpected print {path}')
    return subprocess.check_output(
        [
            'ffmpeg',
            '-nostdin',
            '-loglevel',
            'error',
            '-i',
            str(path),
            '-map',
            '0:a',
            '-c',
            'copy',
            '-f',
            'hash',
            '-hash',
            'sha256',
            '-',
        ]
    ).strip()


def encode():
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    audio = probe(MASTER)
    with TemporaryDirectory(dir=ROOT / 'scratch') as tmp:
        target = Path(tmp) / OUTPUT.name
        beats = ','.join(f'{(s.first - 1) / FPS:.7f}' for s in CUT)
        cmd = [
            'ffmpeg',
            '-nostdin',
            '-v',
            'error',
            '-xerror',
            '-y',
            '-threads',
            '3',
            '-i',
            str(MASTER),
            '-map_metadata',
            '0',
            '-map',
            '0:v',
            '-c:v',
            'libx264',
            '-pix_fmt',
            'yuv420p',
            '-b:v',
            '3980k',
            '-color_primaries',
            'bt709',
            '-color_trc',
            'iec61966-2-1',
            '-colorspace',
            'bt709',
            '-color_range',
            'tv',
            '-g',
            '48',
            '-force_key_frames',
            beats,
            '-preset',
            'slow',
            '-threads',
            '6',
            '-passlogfile',
            tmp + '/pass',
        ]
        subprocess.run(cmd + ['-pass', '1', '-an', '-f', 'null', '-'], check=True)
        subprocess.run(
            cmd + ['-pass', '2', '-map', '0:a', '-c:a', 'copy', '-movflags', '+faststart', str(target)],
            check=True,
        )
        if probe(target) != audio or target.stat().st_size >= 100_000_000:
            raise ValueError('Unexpected audio change or oversized print')
        subprocess.run(
            [
                'ffmpeg',
                '-nostdin',
                '-v',
                'error',
                '-xerror',
                '-threads',
                '4',
                '-i',
                str(target),
                '-f',
                'null',
                '-',
            ],
            check=True,
        )
        target.replace(OUTPUT)
        with OUTPUT.open('rb') as fh:
            print(OUTPUT.name, OUTPUT.stat().st_size, file_digest(fh, 'sha256').hexdigest())


if __name__ == '__main__':
    encode()
