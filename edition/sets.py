"""Make three portable Blender studies from the locked cut, with separate packed sound rolls."""

from hashlib import file_digest
import io
import json
from pathlib import Path
import sys
import wave

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'film'))
from cut import select  # noqa: E402
from music import FPS, MUSIC_IN  # noqa: E402

SETS = ('jewel', 'lanterns', 'eclipse')
HERE = ROOT / 'book/sets'
STAGE = ROOT / 'scratch/portable'
INFO = ROOT / 'journal/cameras.json'
STREAMS = [('garden', 'Garden', 0), ('presto', 'Harrison', round(48000 * MUSIC_IN))]


def clip(shot, source, offset):
    """Pad silence to the actual first exposure and keep the PCM samples unaltered."""
    path = ROOT / f'local-media/{source}.wav'
    data = io.BytesIO()
    with wave.open(str(path), 'rb') as src, wave.open(data, 'wb') as dest:
        if (src.getframerate(), src.getsampwidth(), src.getnchannels()) != (48000, 3, 2):
            raise ValueError('Expected 24-bit stereo')
        at = (shot.first - 1) * 48000 // FPS - offset
        length = len(shot.frames()) * 48000 // FPS
        src.setpos(max(0, at))
        pad = max(0, -at)
        dest.setparams(src.getparams())
        dest.writeframes(bytes(pad * 6) + src.readframes(length - pad))
    return data.getvalue()


def pack(data):
    shot = select(data['slug'])
    src = ROOT / f'exports/Shots/{shot.first:04}-{shot.slug}.blend'
    with src.open('rb') as fh:
        if file_digest(fh, 'sha256').hexdigest() != data['original']:
            raise ValueError('Original differs from the documented print')
    bpy.ops.wm.open_mainfile(filepath=str(src), use_scripts=False, load_ui=True)
    bpy.context.preferences.filepaths.save_version = 0
    # Omit the workstation's start directory in every saved File Browser, including
    # the unused tail of its fixed-size directory buffer.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    space.params.directory = b'/' * 512
                    space.params.directory = b'//'
    s = bpy.context.scene
    s.frame_set(data['frame'])
    s.sync_mode = 'AUDIO_SYNC'
    s.use_audio = True
    s.use_audio_scrub = True
    s.render.use_sequencer = False
    s.render.filepath = '//proofs/' + shot.slug + '/#####'
    s.cycles.device = 'CPU'
    s.cycles.denoising_use_gpu = False
    s.render.compositor_device = 'CPU'
    s['Production'] = 'Six Feet of Summer · DataRelic / Astra'
    s['Viewing'] = 'Space plays this take. Mute either track in the Video Sequencer. Both are packed.'
    s['Sound'] = (
        'Vivaldi · Summer III. John Harrison, violin. Wichita State University Chamber Players, Robert Turizziani. Recording © John Harrison. Extract synchronised to animation with garden sound.'
    )
    s['Recording'] = (
        'https://commons.wikimedia.org/wiki/File:Vivaldi_-_Four_Seasons_2_Summer_mvt_3_Presto_-_John_Harrison_violin.oga'
    )
    s['Recording licence'] = 'CC BY-SA 4.0 · https://creativecommons.org/licenses/by-sa/4.0/'
    seq = s.sequence_editor_create()
    bpy.ops.wm.save_as_mainfile(filepath=str(STAGE / 'Set.blend'), compress=True, relative_remap=False)
    for i, (source, name, offset) in enumerate(STREAMS, 1):
        file = f'{shot.slug}-{source}.wav'
        (STAGE / file).write_bytes(clip(shot, source, offset))
        strip = seq.strips.new_sound(name, '//' + file, i, shot.first)
        strip.sound.pack()
        strip.show_waveform = True
        strip.color_tag = 'COLOR_04' if i == 1 else 'COLOR_02'
        strip.select = False
    out = HERE / f'{shot.slug}.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
    check(out, data)


def check(out, data):
    bpy.ops.wm.open_mainfile(filepath=str(out), use_scripts=False, load_ui=True)
    s = bpy.context.scene
    if not s or s.name != data['title'] or not s.camera or len(s.objects) != data['objects']:
        raise ValueError('Camera or geometry missing')
    if (s.frame_start, s.frame_end, s.render.fps, s.frame_current) != (
        data['first'],
        data['last'],
        FPS,
        data['frame'],
    ):
        raise ValueError('Shot range changed')
    tracks = s.sequence_editor.strips
    if len(tracks) != 2 or s.render.use_sequencer:
        raise ValueError('Expected two tracks and camera view')
    for source, name, offset in STREAMS:
        tr = tracks[name]
        if (tr.left_handle, tr.right_handle) != (s.frame_start, s.frame_end + 1):
            raise ValueError('Incorrect sound length')
        packed = tr.sound.packed_file
        if not packed or bytes(packed.data) != clip(select(data['slug']), source, offset):
            raise ValueError('Incomplete soundtrack')
    if any(not p.startswith('//') for p in bpy.utils.blend_paths(packed=True)) or any(
        d for d in bpy.data.texts if d.use_module
    ):
        raise ValueError('Absolute dependency or autorun script')
    for f in (s.frame_start, data['frame'], s.frame_end):
        s.frame_set(f)
        bpy.context.view_layer.update()
        if f == data['frame'] and round(s.camera.data.lens, 2) != data['lens']:
            raise ValueError('Lens mismatch')
    print('CHECKED', out.name, len(s.objects), 'objects', len(bpy.data.actions), 'actions', flush=True)


if __name__ == '__main__':
    HERE.mkdir(parents=True, exist_ok=True)
    STAGE.mkdir(parents=True, exist_ok=True)
    for item in json.loads(INFO.read_text(encoding='utf8')):
        if item['slug'] in SETS:
            if '--check' in sys.argv:
                check(HERE / (item['slug'] + '.blend'), item)
            else:
                pack(item)
