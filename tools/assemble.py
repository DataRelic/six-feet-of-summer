"""Conform a checked frame range to the corresponding interval of the sound master."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'film'))
from cut import CUT, select
import endcard
from frames import frame_path, valid, FALLOFF, SATURATION, HEAD_FADE
from music import ROOT, FPS, FRAMES, verify_audio


def inspect(reel, first, last):
    if not 1 <= first <= last <= FRAMES:
        raise ValueError('Expected a range within the film')
    folder = frame_path(reel, first).parent
    dims = set()
    for shot in CUT:
        if shot.last < first or shot.first > last:
            continue
        m = json.loads((folder / f'{shot.slug}.json').read_text())
        if (m['start'], m['end']) != (shot.first, shot.last):
            raise ValueError(f'Edit changed for {shot.slug}')
        dims.add((m['width'], m['height']))
    if len(dims) != 1:
        raise ValueError(f'Need one resolution throughout the selected range. Found {dims}')
    width, height = dims.pop()
    bad = []
    size = 0
    for n in range(first, last + 1):
        path = frame_path(reel, n)
        if not valid(path, width, height):
            bad.append(n)
        else:
            size += path.stat().st_size
    if bad:
        sys.exit(f'{len(bad)} missing or invalid frames. First failures {bad[:14]}')
    print(
        f'{first}–{last} | {width}x{height} | {size / 1024**2:.2f} MiB | '
        f'{size / (last - first + 1):,.0f} bytes/frame',
        flush=True,
    )
    return width, height


def overlay(first, last, width, height):
    """Offset the RGBA sequence on the same 24 fps clock as the photography."""
    start = max(first, endcard.FIRST)
    source = endcard.folder(width)
    for n in range(start, last + 1):
        if not valid(source / f'{n:05}.png', width, height, alpha=True):
            raise ValueError(f'Rebuild titles with python tools/lettering.py --width {width}')
    files = ['-framerate', str(FPS), '-start_number', str(start), '-i', str(source / '%05d.png')]
    chain = (
        f'[2:v]setpts=PTS-STARTPTS+{start - first},'
        'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuva444p[gold];'
        '[negative][gold]overlay=eof_action=pass:format=yuv444'
    )
    return files, chain


def conform(reel, first, last, name, crf, clean=False, uhd=False):
    width, height = inspect(reel, first, last)
    if uhd and (width, height) != (3840, 1746):
        raise ValueError('A UHD print needs the 3840-wide camera originals. No resizing is performed.')
    if not name:
        return
    verify_audio()
    dest = ROOT / 'exports' / f'{name}.mp4'
    dest.parent.mkdir(exist_ok=True)
    stage = dest.with_suffix('.part.mp4')
    count = last - first + 1
    sample = (first - 1) * 48000 // FPS
    until = last * 48000 // FPS
    audio = f'atrim=start_sample={sample}:end_sample={until},asetpts=PTS-STARTPTS'
    if count != FRAMES:
        audio += f',afade=in:d=0.048,afade=out:st={max(0, count / FPS - 0.14)}:d=0.14'
    picture = (
        'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv444p,'
        f'vignette={FALLOFF},eq=saturation={SATURATION}'
    )
    if first == 1:
        picture += f',fade=t=in:s=0:n={HEAD_FADE}'
    src = frame_path(reel, first).parent / '%05d.png'
    inputs = [
        '-framerate',
        str(FPS),
        '-start_number',
        str(first),
        '-i',
        str(src),
        '-i',
        str(ROOT / 'local-media/summer.wav'),
    ]
    if not clean and last >= endcard.FIRST:
        files, composite = overlay(first, last, width, height)
        inputs.extend(files)
        picture = f'[0:v]{picture}[negative];' + composite
    else:
        picture = f'[0:v]{picture}'
    if uhd:
        # Pad before chroma subsampling so the two mattes can each be 207 pixels.
        picture += ',pad=3840:2160:0:207:color=black'
        height = 2160
    picture += ',format=yuv420p[picture]'
    cmd = [
        'ffmpeg',
        '-v',
        'warning',
        '-nostdin',
        '-y',
        '-filter_complex_threads',
        '4',
        *inputs,
        '-filter_complex',
        picture,
        '-map',
        '[picture]',
        '-map',
        '1:a:0',
        '-t',
        f'{count / FPS:.9f}',
        '-af',
        audio,
        '-c:v',
        'libx264',
        '-crf',
        str(crf),
        '-preset',
        'slow',
        '-threads',
        '10',
        '-pix_fmt',
        'yuv420p',
        '-color_primaries',
        'bt709',
        # Keep the display transfer curve of the AgX PNGs. The YUV matrix and
        # primaries are Rec. 709, and the graded RGB values are sRGB.
        '-color_trc',
        'iec61966-2-1',
        '-colorspace',
        'bt709',
        '-color_range',
        'tv',
        '-c:a',
        'aac',
        '-b:a',
        '320k',
        '-ar',
        '48000',
        '-movflags',
        '+faststart',
        '-metadata',
        'title=Six Feet of Summer',
        '-metadata',
        'composer=Antonio Vivaldi',
        '-metadata',
        'artist=John Harrison, Robert Turizziani, Wichita State University Chamber Players',
        '-metadata',
        'comment=Summer RV 315, III. Presto. Recording © John Harrison. '
        'CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ '
        'Synchronized with original animation, garden sound and a fade on audience noise. '
        'https://commons.wikimedia.org/wiki/File:Vivaldi_-_Four_Seasons_2_Summer_mvt_3_Presto_-_John_Harrison_violin.oga',
        str(stage),
    ]
    subprocess.run(cmd, check=True)
    probe = json.loads(
        subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(stage)])
    )
    video, sound = probe['streams']
    assert video['r_frame_rate'] == f'{FPS}/1' and int(video['nb_frames']) == count
    assert (video['width'], video['height']) == (width, height)
    assert sound['channels'] == 2 and sound['sample_rate'] == '48000'
    assert abs(float(sound['duration']) - count / FPS) < 0.025
    subprocess.run(
        [
            'ffmpeg',
            '-v',
            'error',
            '-xerror',
            '-nostdin',
            '-threads',
            '6',
            '-i',
            str(stage),
            '-f',
            'null',
            '-',
        ],
        check=True,
    )
    stage.replace(dest)
    print(f'{dest.name} | {count} frames | {count / FPS:.3f} seconds | {dest.stat().st_size / 1e6:.2f} MB')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('reel')
    p.add_argument('--first', type=int, default=1)
    p.add_argument('--last', type=int, default=FRAMES)
    p.add_argument('--shot', choices=[s.slug for s in CUT])
    p.add_argument('--output', help='File stem in exports. Omit to check frames only.')
    p.add_argument('--crf', type=int, default=15, choices=range(0, 52))
    p.add_argument('--clean', action='store_true', help='Leave the end title off the garden')
    p.add_argument(
        '--uhd', action='store_true', help='Centre the 3840-wide negative in a 3840 × 2160 frame'
    )
    a = p.parse_args()
    for path in (a.reel, a.output):
        if path and (Path(path).name != path or path in ('.', '..')):
            p.error('Use a file name without folders')
    if a.shot:
        shot = select(a.shot)
        a.first, a.last = shot.first, shot.last
    conform(a.reel, a.first, a.last, a.output, a.crf, a.clean, a.uhd)
