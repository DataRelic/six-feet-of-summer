"""Read the camera originals in Blender, measure the lenses and expose matte study plates on CPU.

All changes are in memory. The original actions, matrices, frame numbers and file hashes are
checked against the locked cut. No render queue is used and no saved scene is rewritten.
"""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'film'), str(ROOT / 'edition')]
from plates import PLATES  # noqa: E402
from cut import CUT  # noqa: E402
import optics  # noqa: E402

DEST = ROOT / 'scratch/field-models'


def model(shot, frame):
    src = ROOT / f'exports/Shots/{shot.first:04}-{shot.slug}.blend'
    with src.open('rb') as fh:
        digest = file_digest(fh, 'sha256').hexdigest()
    stamp = ROOT / f'renders/assembly/{shot.slug}.json'
    if stamp.exists() and json.loads(stamp.read_text())['original_sha256'] != digest:
        raise ValueError('The source does not match the assembly manifest for ' + shot.name)
    bpy.ops.wm.open_mainfile(filepath=str(src), use_scripts=False, load_ui=False)
    s = bpy.context.scene
    if (s.name, s.frame_start, s.frame_end) != (
        shot.name,
        shot.first,
        shot.last,
    ) or frame not in shot.frames():
        raise ValueError('Wrong original or frame for ' + shot.name)
    s.frame_set(frame)
    bpy.context.view_layer.update()
    cam = s.camera.data
    stats = dict(
        frame=frame,
        first=shot.first,
        last=shot.last,
        slug=shot.slug,
        original=digest,
        lens=round(cam.lens, 2),
        focus=round(cam.dof.focus_distance, 3),
        aperture=round(cam.dof.aperture_fstop * 1000, 2),
        shutter=round(s.render.motion_blur_shutter, 4),
        objects=len(s.objects),
        materials=len(bpy.data.materials),
        actions=len(bpy.data.actions),
    )
    print('LENS', stats, flush=True)
    # Lift the volume and diffuse weather. An opaque surface of water would hide the whole
    # set from the submerged camera. Leave it in place on the two above-water takes.
    remove = ['06 | Scattering', 'Rain | Threads', 'Rain | Glass', 'The shower passes']
    if shot.slug == 'below':
        remove += ['The mirror | Gravity', 'Cool water | Below']
    for ob in s.objects:
        if ob.type == 'LIGHT' or not ob.visible_camera or ob.name.startswith(tuple(remove)):
            ob.hide_render = True
            if ob.animation_data and ob.animation_data.action:
                ob.keyframe_insert(data_path='hide_render', frame=frame)
    # This is an unpainted scale model under a new light rig. Use the camera axes
    # for the key and rim so the light falls consistently across the whole book.
    world = bpy.data.worlds.new('Studio air')
    s.world = world
    world.color = (0.46, 0.625, 0.68)
    for name, vector, colour, energy, radius in [
        ('Window', (-0.52, 0.71, 0.64), (1, 0.87, 0.67), 3.7, 0.53),
        ('Edge', (0.47, 0.60, -0.67), (0.94, 1, 1), 3.1, 0.40),
    ]:
        source = bpy.data.lights.new(name, 'SUN')
        source.energy = energy
        source.angle = radius
        source.color = colour
        ob = bpy.data.objects.new(name, source)
        s.collection.objects.link(ob)
        ob.rotation_euler = (
            (s.camera.matrix_world.to_quaternion() @ Vector(vector)).to_track_quat('Z', 'Y').to_euler()
        )
    mat = bpy.data.materials.new('Bisque')
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (0.57, 0.65, 0.60, 1)
    bsdf.inputs['Roughness'].default_value = 0.65
    bpy.context.view_layer.material_override = mat
    optics.format_negative(s, 1232, 5, 'CPU')
    s.cycles.max_bounces = 1
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = False
    s.render.use_persistent_data = False
    s.render.use_compositing = False
    s.compositing_node_group = None
    s.render.use_motion_blur = False
    s.render.film_transparent = False
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = 0.35
    cam.dof.use_dof = False
    s.render.filepath = str(DEST / f'{shot.slug}.png')
    bpy.ops.render.render(write_still=True)
    (DEST / f'{shot.slug}.json').write_text(json.dumps(stats, indent=2) + '\n', encoding='utf-8')
    print('STUDY', shot.slug, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('shots', nargs='*')
    args = p.parse_args(sys.argv[sys.argv.index('--') + 1 :])
    if set(args.shots) - PLATES.keys():
        p.error('Unknown shot')
    DEST.mkdir(parents=True, exist_ok=True)
    for shot in CUT:
        if args.shots and shot.slug not in args.shots:
            continue
        model(shot, PLATES[shot.slug][0])
