"""Build portable Blender shots and photograph resumable frame ranges in one process."""

import argparse
from hashlib import file_digest
from importlib import import_module
import json
import os
from pathlib import Path
import sys
import time

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cut import CUT
from frames import frame_path, valid
from music import ROOT, FPS, FRAMES, bar, frame
from stage import Take
import optics


def shot_path(shot):
    return ROOT / "exports" / "Shots" / f"{shot.first:04}-{shot.slug}.blend"


def reopen(shot, args):
    """Photograph the locked Blender originals, preserving hand-edited scenes on disk."""
    path = shot_path(shot)
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    r = s.render
    if s.name != shot.name or (s.frame_start, s.frame_end) != (shot.first, shot.last):
        raise ValueError(f"{path.name} does not match the cut")
    if not s.camera or r.engine != 'CYCLES' or r.fps != FPS or r.fps_base != 1:
        raise ValueError(f"Check the camera, engine or frame rate in {path.name}")
    optics.device(args.device)
    optics.format_negative(s, args.width, args.samples, args.device)
    return s


def prepare(shot, args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not args.build:
        optics.device(args.device)
    s = optics.stock(args.width, args.samples, args.device, 0.394)
    s.frame_start, s.frame_end = shot.first, shot.last
    s.name = shot.name
    s.render.filepath = f"//../Revisions/{shot.slug}/#####"
    mod = import_module(shot.module)
    take = Take(shot.first, shot.last)
    getattr(mod, shot.slug)(take)
    optics.bloom()
    for num in range(1, 131):
        f = frame(bar(num))
        if f in shot.frames():
            s.timeline_markers.new(f'III • {num:03}', frame=f)
    s.frame_set((shot.first + shot.last) // 2)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.region_3d.view_perspective = 'CAMERA'
                space.overlay.show_overlays = False
                space.clip_start, space.clip_end = 0.035, 30000
                space.shading.color_type = 'MATERIAL'
    if args.save:
        path = shot_path(shot)
        folder = path.parent
        folder.mkdir(parents=True, exist_ok=True)
        for image in bpy.data.images:
            if image.source == 'FILE' and image.filepath:
                if not image.packed_file:
                    image.pack()
                image.filepath_raw = bpy.path.relpath(image.filepath, start=str(folder))
                for item in image.packed_files:
                    item.filepath = image.filepath_raw
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=False)
    return s


def pause_requested(args):
    """Yield between frames while the monitor checks a transient competing job."""
    pause = ROOT / 'scratch' / 'pause'
    if not args.signal:
        return pause.exists()
    stop = Path(args.signal)
    hold = stop.with_suffix('.hold')
    since = time.monotonic()
    logged = False
    while True:
        if pause.exists() or stop.exists():
            return True
        if not hold.exists():
            if logged:
                print("RESUMED after headroom check", flush=True)
            return False
        if not logged:
            print("HOLDING at a frame boundary", flush=True)
            logged = True
        # Release device memory even if the PowerShell monitor has gone away.
        if time.monotonic() - since >= 50.0:
            return True
        time.sleep(0.5)


def expose(shot, args, numbers):
    folder = frame_path(args.reel, 1).parent
    folder.mkdir(exist_ok=True, parents=True)
    manifest = folder / f"{shot.slug}.json"
    params = dict(
        shot=shot.slug,
        start=shot.first,
        end=shot.last,
        width=args.width,
        height=2 * round(args.width / 4.4),
        samples=args.samples,
    )
    if args.from_shots:
        with shot_path(shot).open('rb') as source:
            params["original_sha256"] = file_digest(source, "sha256").hexdigest()
    if manifest.exists() and json.loads(manifest.read_text()) != params:
        raise ValueError(f"{manifest} differs from this run. Use a different reel.")
    if not args.build:
        if not manifest.exists():
            pending = manifest.with_suffix(".part.json")
            pending.write_text(json.dumps(params, indent=2))
            pending.replace(manifest)
        numbers = [
            f for f in numbers if not valid(frame_path(args.reel, f), params['width'], params['height'])
        ]
    # An explicit build always rebuilds the requested scene. On resume, preserve
    # finished work and only create a missing .blend or photograph missing frames.
    if not numbers and not args.build and (not args.save or shot_path(shot).is_file()):
        print(f"DONE {shot.slug} | Already complete", flush=True)
        return True
    if pause_requested(args):
        return False
    tic = time.monotonic()
    scene = reopen(shot, args) if args.from_shots else prepare(shot, args)
    print(f"BUILT {shot.slug} | {time.monotonic() - tic:.2f}s | {len(scene.objects)} objects", flush=True)
    for number in numbers:
        if pause_requested(args):
            return False
        start = time.monotonic()
        dest = frame_path(args.reel, number)
        tmp = dest.with_suffix('.part.png')
        scene.frame_set(number)
        scene.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        if not valid(tmp, params['width'], params['height']):
            raise RuntimeError(f"Bad frame {number}")
        os.replace(tmp, dest)
        print(
            f"EXPOSED {number:05} {shot.slug} {time.monotonic() - start:.3f} {dest.stat().st_size}",
            flush=True,
        )
    return True


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--device', choices=['OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'CPU'], default='OPTIX')
    p.add_argument('--reel', required=True)
    p.add_argument('--width', type=int, required=True)
    p.add_argument('--samples', type=int, required=True)
    p.add_argument('--shot', choices=[s.slug for s in CUT])
    p.add_argument('--first', type=int, default=1)
    p.add_argument('--last', type=int, default=FRAMES)
    p.add_argument('--frames', type=int, nargs='+')
    p.add_argument('--signal')
    p.add_argument('--save', action='store_true')
    p.add_argument('--from-shots', action='store_true', help="Reopen the saved camera originals")
    p.add_argument('--build', action='store_true')
    args = p.parse_args(sys.argv[sys.argv.index('--') + 1 :])
    if not args.reel.replace('-', '').replace('_', '').isalnum():
        p.error("Use a short alphanumeric reel name")
    if args.build:
        args.save = True
    if args.from_shots and args.save:
        p.error('Reopening saved shots is read-only. Omit --save and --build.')
    frames = set(args.frames or range(args.first, args.last + 1))
    if not frames or min(frames) < 1 or max(frames) > FRAMES:
        p.error('Invalid frame number')
    if args.shot and args.frames:
        chosen = next(shot for shot in CUT if shot.slug == args.shot)
        if not frames.issubset(chosen.frames()):
            p.error(f'All explicit frames must fall within {chosen.first}–{chosen.last} for {args.shot}')
    seen = set()
    for shot in CUT:
        if args.shot and shot.slug != args.shot:
            continue
        selected = frames.intersection(shot.frames())
        if not selected:
            continue
        seen.update(selected)
        if not expose(shot, args, [] if args.build else sorted(selected)):
            print("PAUSED at a frame boundary", flush=True)
            return
    if not seen or (not args.shot and frames != seen):
        p.error('The requested range is outside this cut')
    print("COMPLETE", flush=True)


if __name__ == '__main__':
    main()
