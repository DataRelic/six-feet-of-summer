"""Open baked shots without scripts. Check renderability, timing and fragile contacts."""

import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'film'))
import bee
from cut import CUT
import doorstep
import fall
import optics
from music import ROOT, FPS, FRAMES, bar, frame, seconds


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def handhold(scene):
    """Measure the outermost claw on the swaying leaf, in the leaf's local frame."""
    knee = scene.objects['Tibial hinge']
    leaf = scene.objects['Unsteady anchorage']
    leg = bee.leg_points(-1, 0)
    nail = leg[-1] - leg[1] + Vector((-0.102, -0.11, -0.18))
    errors = []
    for f in range(math.ceil(fall.TOUCH * FPS) + 1, frame(fall.BREAK - 0.017)):
        scene.frame_set(f)
        end = leaf.matrix_world.inverted() @ (knee.matrix_world @ nail)
        found, nearest, normal, _ = leaf.closest_point_on_mesh(end)
        require(found, f'No anchorage at frame {f}')
        errors.append(abs((end - nearest).dot(normal)))
    print(f'  Claw on leaf | {len(errors)} frames | max offset {1000 * max(errors):.1f} µm')
    require(max(errors) < 0.045, 'Foreleg slipped from leaf')


def meeting(scene):
    """The two antennae are capped by ellipsoids on two differently scaled workers."""

    def shaft(name):
        return next(
            o
            for o in scene.objects[name].children_recursive
            if o.name.startswith('Scape') and o.location.y > 0
        )

    home = shaft('02 | Bombus terrestris')
    watch = shaft('02b | Waiting in the doorway')
    tip = bee.antenna_tip(1)
    target = 0.075 * (1.0 + doorstep.SCALE)
    departures = []
    for f in range(frame(bar(130) + 1.95), frame(bar(130) + 2.45)):
        scene.frame_set(f)
        difference = (home.matrix_world @ tip - watch.matrix_world @ tip).length - target
        departures.append(difference)
    contact = sum(abs(d) < 0.005 for d in departures)
    print(f'  Feelers | {contact} frames within 5 µm | minimum gap {1000 * min(departures):.1f} µm')
    require(contact >= 3 and min(departures) > -0.009, 'Lost the greeting')


def reveal(scene):
    """Check the two landmarks in plan and through the actual final lens."""
    from bpy_extras.object_utils import world_to_camera_view

    scene.frame_set(frame(173.35))
    departure = scene.objects["Departure | Six feet to the burrow"].matrix_world.translation
    door = scene.objects["08 | Burrow"].matrix_world.translation
    span = (departure - door).xy.length * scene.unit_settings.scale_length
    require(abs(span - 6 * 0.3048) < 0.00001, 'The two landmarks have moved')
    a, b = (world_to_camera_view(scene, scene.camera, point) for point in (departure, door))
    require(all(p.z > 0 and 0 < p.y < 1 for p in (a, b)), 'Lost a landmark in the reveal')
    require(0 < a.x < 0.5 < b.x < 1, 'Check the endpoints of the flight')
    print(f'  Flight across the garden | {span * 1000:.1f} mm | frame width {a.x:.1%} to {b.x:.1%}')


def check_wing(scene):
    """Measure the loaded right wing at the first splash and through recovery."""
    wing = next(o for o in scene.objects if o.name.startswith("Forewing") and o.parent.name == "Right wing")
    impact = bar(80.313)
    nearest = frame(impact)
    lengths = []
    for f in range(nearest - 13, nearest + 16):
        scene.frame_set(f)
        mesh = wing.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        edge = [mesh.vertices[i * 13].co.copy() for i in range(61)]
        lengths.append(sum((b - a).length for a, b in zip(edge, edge[1:])))
    stretch = max(lengths) / min(lengths) - 1.0
    phase = impact * FPS + 1
    scene.frame_set(math.floor(phase), subframe=phase % 1.0)
    graph = bpy.context.evaluated_depsgraph_get()
    loaded = wing.evaluated_get(graph)
    hit = loaded.matrix_world @ loaded.data.vertices[46 * 13 + 6].co
    water = scene.objects['Weight of water'].evaluated_get(graph)
    inverse = water.matrix_world.inverted()
    found, p, _, _ = water.closest_point_on_mesh(inverse @ hit)
    error = (hit - water.matrix_world @ p).length
    print(f'  Right wing | costa variation {100 * stretch:.3f}% | water gap {error:.3f} mm')
    require(stretch < 0.012, 'Leading edge stretch')
    require(found and error < 0.045, 'Check strike on right wing')


def check_pendant(scene):
    """Test the actual drop at detachment, through recoil and into free fall."""
    import bmesh

    drop = scene.objects["The second lens"]
    volumes = []
    for f in range(frame(bar(85)), frame(bar(85) + 1.72)):
        scene.frame_set(f)
        obj = drop.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = bmesh.new()
        try:
            mesh.from_mesh(obj.data)
            mesh.transform(obj.matrix_world)
            volumes.append(mesh.calc_volume())
        finally:
            mesh.free()
    change = max(volumes) / min(volumes) - 1.0
    print(f'  Pendant | volume change {100 * change:.3f}%')
    require(change < 0.008, 'Water volume changed during detachment')


def inspect(shot, width, samples):
    path = ROOT / 'exports' / 'Shots' / f'{shot.first:04}-{shot.slug}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    r = s.render
    require(s.name == shot.name, f'Wrong scene in {path.name}')
    require((s.frame_start, s.frame_end) == (shot.first, shot.last), 'Mismatched cut')
    require(r.fps == FPS and r.fps_base == 1 and r.engine == 'CYCLES', 'Camera stock')
    require(s.camera is not None and r.use_motion_blur, 'Missing camera or shutter')
    require(r.filepath.startswith('//') and r.filepath.endswith('#####'), 'Output path')
    require(s.compositing_node_group, 'Missing compositor')
    require(r.resolution_y == 2 * round(r.resolution_x / 4.4), 'Aspect ratio')
    require(not width or r.resolution_x == width, 'Film width')
    require(not samples or s.cycles.samples == samples, 'Sampling rate')
    expected = {frame(bar(n)) for n in range(1, 131) if frame(bar(n)) in shot.frames()}
    require(expected == {m.frame for m in s.timeline_markers}, 'Performance markers')
    for im in bpy.data.images:
        if im.source == 'FILE' and im.filepath:
            require(im.packed_file and im.filepath.startswith('//'), f'Pack {im.name}')
    points = [shot.first, (shot.first + shot.last) // 2, shot.last]
    for f in points:
        s.frame_set(f)
        camera = s.camera.data
        require(
            camera.lens > 0
            and camera.dof.use_dof
            and 0.0 < camera.clip_start < camera.dof.focus_distance < camera.clip_end,
            f'Focus distance out of range in {s.name} at {f}',
        )
    print(f'CHECKED {shot.slug} | {len(s.objects)} objects, {len(bpy.data.actions)} actions', flush=True)
    if shot.slug == 'lee':
        handhold(s)
    if shot.slug == 'torn':
        check_wing(s)
    if shot.slug == 'coronet':
        check_pendant(s)
    if shot.slug == 'haven':
        meeting(s)
        reveal(s)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--shot', action='append', choices=[s.slug for s in CUT])
    p.add_argument('--width', type=int)
    p.add_argument('--samples', type=int)
    p.add_argument('--check-uhd', action='store_true', help='Test the 4K camera format in memory')
    opts = p.parse_args(sys.argv[sys.argv.index('--') + 1 :] if '--' in sys.argv else [])
    require([n for s in CUT for n in s.frames()] == list(range(1, FRAMES + 1)), 'Cut gap or overlap')
    phase = [bee.stroke(seconds(f)) for f in range(1, FRAMES + 1)]
    steps = [(b - a) / math.tau for a, b in zip(phase, phase[1:])]
    require(0.0 < min(steps) and max(steps) < 0.5, 'Strobing wing phase')
    print(f'Apparent wing rate {min(steps) * FPS:.2f}–{max(steps) * FPS:.2f} Hz')
    for shot in CUT:
        if not opts.shot or shot.slug in opts.shot:
            inspect(shot, opts.width, opts.samples)
            if opts.check_uhd:
                s = bpy.context.scene
                optics.format_negative(s, 3840, 96, 'CPU')
                dimensions = (s.render.resolution_x, s.render.resolution_y, s.cycles.samples)
                require(dimensions == (3840, 1746, 96), 'UHD format')
    if opts.check_uhd:
        print('3840 × 1746 active picture for the 3840 × 2160 print. No files changed.')
    print('Shot checks passed', flush=True)


if __name__ == '__main__':
    main()
