"""Make a two-scene Blender edit from the print and its individual picture and sound rolls."""

import argparse
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'film'))
from assemble import inspect, overlay
from cut import CUT
import endcard
from frames import frame_path, valid, SATURATION, HEAD_FADE
from music import ROOT, FPS, FRAMES, MUSIC_IN, frame, bar

EDIT = "01   Picture & sound"
PRINT = "02   Screening room"
SOUND = ROOT / 'local-media'
EXPORTS = ROOT / 'exports'


def settings(scene, width, height):
    scene.frame_start = 1
    scene.frame_end = FRAMES
    scene.sync_mode = 'AUDIO_SYNC'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.sequencer_colorspace_settings.name = 'sRGB'
    r = scene.render
    r.use_sequencer = True
    r.use_compositing = False
    r.fps = FPS
    r.fps_base = 1.0
    r.resolution_percentage = 100
    r.resolution_x, r.resolution_y = width, height
    r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'
    r.ffmpeg.audio_codec = 'AAC'
    r.ffmpeg.audio_mixrate = 48000
    r.ffmpeg.audio_channels = 'STEREO'
    r.ffmpeg.audio_bitrate = 320
    r.ffmpeg.gopsize = FPS
    r.filepath = '//Revisions/' + ('Edit' if scene.name == EDIT else 'Screening') + '-'
    q = scene.sequence_editor_create()
    q.use_prefetch = False
    return q


def color(strip, number):
    strip.color_tag = f'COLOR_{number:02}'
    strip.select = False
    return strip


def sound(q, name, file, number, offset, tag):
    path = SOUND / file
    if not path.is_file():
        raise FileNotFoundError('Run python tools/sound.py to restore the sound rolls')
    strip = q.strips.new_sound(name, str(path), number, offset)
    strip.show_waveform = True
    return color(strip, tag)


def roll(q, name, source, channel, first, last):
    image = q.strips.new_image(name, str(source / f'{first:05}.png'), channel, first)
    for f in range(first + 1, last + 1):
        image.elements.append(f'{f:05}.png')
    if image.left_handle != first or image.right_handle != last + 1:
        raise ValueError(f'Incorrect handles on {name}')
    image.colorspace_settings.name = 'sRGB'
    return image


def cut(scene, reel, width, height):
    q = settings(scene, width, height)
    for channel, name in enumerate(
        ('01   Garden', '02   Vivaldi', '03   Camera', '04   Lens', '05   Opening', '06   Gilt title'), 1
    ):
        q.channels[channel].name = name
    sound(q, 'Garden   •   wings, air, rain & thunder', 'garden.wav', 1, 1, 4)
    sound(q, 'L’estate   •   III. Presto   /   Harrison', 'presto.wav', 2, frame(MUSIC_IN), 2)
    source = frame_path(reel, 1).parent
    for i, shot in enumerate(CUT, 1):
        strip = roll(q, f'{i:02}   {shot.name}', source, 3, shot.first, shot.last)
        strip.blend_type = 'REPLACE'
        strip.color_saturation = SATURATION
        strip['scene_file'] = f'//Shots/{shot.first:04}-{shot.slug}.blend'
        color(
            strip,
            next(
                tag
                for until, tag in [(4, 7), (9, 5), (12, 3), (16, 6), (20, 8), (26, 5), (30, 2), (31, 4)]
                if i <= until
            ),
        )
    folder = endcard.folder(width)
    matte = folder / 'falloff.png'
    if not valid(matte, width, height):
        raise ValueError('Restore the lens matte with tools/lettering.py')
    falloff = q.strips.new_image('Peripheral falloff', str(matte), 4, 1)
    falloff.right_handle = FRAMES + 1
    falloff.blend_type = 'MULTIPLY'
    color(falloff, 9)
    black = q.strips.new_effect('Out of black', 'COLOR', 5, 1, length=HEAD_FADE + 1)
    # A colour strip created through the Blender 5.2 API starts at one pixel.
    black.width, black.height = width, height
    black.color = (0.0, 0.0, 0.0)
    black.blend_type = 'ALPHA_OVER'
    for f in range(HEAD_FADE + 1):
        black.blend_alpha = 1.0 - f / HEAD_FADE
        black.keyframe_insert(data_path='blend_alpha', frame=f + 1)
    color(black, 9)
    title = roll(q, 'Six Feet of Summer   /   title & players', folder, 6, endcard.FIRST, FRAMES)
    title.alpha_mode = 'STRAIGHT'
    title.blend_type = 'ALPHA_OVER'
    color(title, 3)
    for b in (1, 10, 21, 32, 38, 51, 60, 70, 80, 85, 89, 97, 105, 113, 120, 130):
        scene.timeline_markers.new(f'III  ·  {b}', frame=frame(bar(b)))
    scene.timeline_markers.new('Title', frame=endcard.FIRST)
    q.active_strip = None
    scene.frame_set(frame(bar(85) + 1.0))


def screening(scene, path, width, height):
    q = settings(scene, width, height)
    q.channels[1].name = 'Stereo'
    q.channels[2].name = 'Print'
    sound(q, 'Stereo master   •   48 kHz', 'summer.wav', 1, 1, 4)
    movie = q.strips.new_movie('Six Feet of Summer   /   print', str(path), 2, 1)
    movie.blend_type = 'REPLACE'
    color(movie, 3)
    scene.frame_set(1)


def layout(scene):
    window = bpy.context.window
    window.scene = scene
    for area in window.screen.areas:
        if area.type != 'SEQUENCE_EDITOR':
            continue
        sp = area.spaces.active
        sp.show_region_ui = False
        sp.use_proxies = False
        if sp.view_type == 'PREVIEW':
            sp.use_zoom_to_fit = True
            sp.show_overlays = False
            continue
        sp.show_seconds = True
        sp.show_markers = True
        sp.timeline_overlay.show_strip_tag_color = True
        sp.timeline_overlay.show_strip_source = False
        sp.timeline_overlay.show_strip_duration = False
        window_region = next(r for r in area.regions if r.type == 'WINDOW')
        with bpy.context.temp_override(area=area, region=window_region):
            if bpy.ops.sequencer.view_all.poll():
                bpy.ops.sequencer.view_all()


def verify():
    for name, expected in ((EDIT, len(CUT) + 5), (PRINT, 2)):
        scene = bpy.data.scenes[name]
        strips = list(scene.sequence_editor.strips)
        if len(strips) != expected:
            raise ValueError(f'Unexpected strip count in {name}')
        for strip in strips:
            if strip.type == 'IMAGE':
                if not strip.directory.startswith('//'):
                    raise ValueError(f'Absolute path in {strip.name}')
                folder = Path(bpy.path.abspath(strip.directory))
                for element in strip.elements:
                    if not (folder / element.filename).is_file():
                        raise FileNotFoundError(folder / element.filename)
            if strip.type in ('SOUND', 'MOVIE'):
                src = strip.sound if strip.type == 'SOUND' else strip
                if not src.filepath.startswith('//') or not Path(bpy.path.abspath(src.filepath)).is_file():
                    raise FileNotFoundError(src.filepath)
            if strip.channel < 3 and strip.right_handle < FRAMES + 1 and strip.left_handle == 1:
                raise ValueError(f'Truncated media strip {strip.name}')
        if name == EDIT:
            camera = sorted((s for s in strips if s.channel == 3), key=lambda s: s.left_handle)
            if [(s.left_handle, s.right_handle) for s in camera] != [(s.first, s.last + 1) for s in CUT]:
                raise ValueError('Inconsistent camera edit')
            opening = next(s for s in strips if s.channel == 5)
            r = scene.render
            if (opening.width, opening.height) != (r.resolution_x, r.resolution_y):
                raise ValueError('Opening fade does not cover the picture')
            if (opening.left_handle, opening.right_handle) != (1, HEAD_FADE + 2):
                raise ValueError('Opening fade moved off its cue')
            music = next(s for s in strips if s.channel == 2)
            if music.left_handle != frame(MUSIC_IN):
                raise ValueError('Music moved off its cue')
        print(f'{name} | {len(strips)} strips | all media located', flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('reel')
    p.add_argument('--output', required=True, help='Name of the print in exports, without extension')
    args = p.parse_args(sys.argv[sys.argv.index('--') + 1 :])
    for value in (args.output, args.reel):
        if Path(value).name != value or value in ('.', '..'):
            p.error('Expected a name without folders')
    print_path = EXPORTS / f'{args.output}.mp4'
    if not print_path.is_file():
        raise FileNotFoundError(print_path)
    target = print_path.with_suffix('.blend')
    stage = target.with_suffix('.part.blend')
    width, height = inspect(args.reel, 1, FRAMES)
    overlay(1, FRAMES, width, height)
    bpy.ops.wm.read_factory_settings(app_template="Video_Editing")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.use_relative_paths = False
    edit = bpy.context.scene
    edit.name = EDIT
    cut(edit, args.reel, width, height)
    screen = bpy.data.scenes.new(PRINT)
    screening(screen, print_path, width, height)
    layout(screen)
    layout(edit)
    bpy.ops.wm.save_as_mainfile(filepath=str(stage), compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(stage), load_ui=False, use_scripts=False)
    verify()
    stage.replace(target)
    print('Verified', target.name)


if __name__ == '__main__':
    main()
