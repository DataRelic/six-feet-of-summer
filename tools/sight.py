"""Review sightlines to the worker in a baked shot without requiring the build scripts."""

import argparse
import sys
from collections import Counter
from itertools import groupby

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V


def stretches(times):
    for _, seq in groupby(enumerate(times), lambda pair: pair[1] - pair[0]):
        strip = [p[1] for p in seq]
        yield str(strip[0]) if len(strip) < 2 else f"{strip[0]}–{strip[-1]}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=0)
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    scene = bpy.context.scene
    root = scene.objects.get("02 | Bombus terrestris")
    if not root:
        print(f"No worker in {scene.name}")
        return
    rig = {root, *root.children_recursive}
    blockers = Counter()
    offscreen, hidden = [], []
    for f in range(args.start or scene.frame_start, 1 + (args.end or scene.frame_end), args.step):
        scene.frame_set(f)
        graph = bpy.context.evaluated_depsgraph_get()
        cam = scene.camera
        pos = cam.matrix_world.translation
        xy = world_to_camera_view(scene, cam, root.matrix_world.translation)
        if not 0.0 < xy.x < 1.0 or not 0.0 < xy.y < 1.0 or xy.z < 0:
            offscreen.append(f)
        covered = []
        dots = []
        for local in ((-6.0, 0, 0), (-3.0, 0.0, 0), (0, 0, 0), (1.0, 0.0, 1.0), (4.4, 0, 0)):
            target = root.matrix_world @ V(local)
            start = pos
            ray = (target - start).normalized()
            reason = ""
            for _ in range(16):
                if (target - start).dot(ray) <= 0.0:
                    break
                hit, p, n, k, ob, mat = scene.ray_cast(graph, start, ray, distance=(target - start).length)
                if not hit or ob in rig:
                    break
                if ob.visible_camera and not ob.name.startswith(
                    (
                        "Rain |",
                        "Spray |",
                        "Eddies |",
                        "06 | Scattering",
                        "The shower passes",
                        "Released dew",
                        "Sky •",
                    )
                ):
                    reason = ob.name
                    break
                start = p + ray * 0.018
            if reason:
                covered.append(reason)
            dots.append('•' if reason else ' ')
        if len(covered) >= 3:
            hidden.append(f)
            blockers.update(covered)
        if args.detail:
            print(f"FRAME {f:04d} | {xy.x:.2f} {xy.y:.2f} | {''.join(dots)} | {', '.join(set(covered))}")
    print(f"{scene.name} | Centre outside | {' '.join(stretches(offscreen)) or 'never'}")
    print(f"{scene.name} | Possible occlusion | {' '.join(stretches(hidden)) or 'none'}")
    print(f"Foreground objects | {blockers.most_common(10)}")


if __name__ == '__main__':
    main()
