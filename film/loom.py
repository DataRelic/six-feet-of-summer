"""Suspension, snap and descent into the green shade. Bars 25–38."""

from math import cos, sin, pi, tau, exp
from random import Random

import bpy
import numpy as np
from mathutils import Vector as V

import bee
from border import Border, wind
import botany
from flight import route, rider, light, strike, downpour
from music import bar, thrum, seconds
import optics
import pigment as mat
import rain
from squall import burst, vortices
from stage import Surface, link, oval, camera, Z, ORIGIN, smooth, clamp, bell


def silk():
    name = "Gossamer | Pearly core"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = mat.Shader(name)
    film = s.bsdf(
        (0.098, 0.106, 0.127),
        0.24,
        Metallic=0.49,
        Sheen_Weight=0.42,
        Coat_Weight=0.72,
        Coat_Roughness=0.023,
        Thin_Film_Thickness=232.0,
    )
    edge = s.node('Fresnel', -268, 362)
    glint = s.node('Emission', 17, 265)
    s.settings(glint, dict(Color=(0.66, 0.82, 1.0), Strength=s.math('MULTIPLY', edge.outputs[0], 6.7)))
    glow = s.node("AddShader", 357, 186)
    s.assign(glow, 0, film)
    s.assign(glow, 1, glint.outputs[0])
    s.mat.cycles.emission_sampling = 'NONE'
    return s.finish(glow.outputs[0])


def web(take, root, left, right, bow, at, seed, radius=1.0, count=57, release=False, depth=1.0):
    """A loaded span with a travelling wave, and a large mass at the antinode."""
    a, b = V(left), V(right)
    rng = Random(33923 + seed)
    0.5 * (a + b)
    hang = clamp(0.5 + (b.z - a.z) / (-8 * bow), 0.21, 0.79)
    vector = b - a
    axis = vector.normalized()
    normal = axis.cross(Z).normalized()

    def curve(u, t):
        age = t - at
        envelope = 4.0 * u * (1.0 - u)
        vibration = sin(u * pi * 3.0 + age * 5.2 + seed) * 0.14 * depth
        kick = max(0.0, age - 0.18 * abs(hang - u))
        impulse = sin(18.6 * kick) * exp(-2.18 * kick)
        draw = 1.0 - 0.41 * smooth(-0.02, 0.18, age) if release else 1.0
        sag = bow * draw * envelope + vibration + 0.185 * thrum(t - u * 0.07)
        sway = 0.941 * wind(t + u + seed)
        return (
            a
            + vector * u
            + normal * (envelope * (sway + 0.38 * impulse))
            + Z * (envelope * (1.11 * depth * impulse) - sag)
        )

    # The spun thread and all the small menisci share a single deforming mesh.
    drops = []
    for i in range(count + 1):
        u = clamp((i + rng.uniform(0.0, 0.791)) / (count + 1), 0.01, 0.991)
        if radius > 0 and abs(u - hang) * vector.length < radius * 1.43:
            continue
        r = (0.061 + 0.789 * rng.random() ** 3.46) * depth
        drops.append((u, r))
    geo = Surface()
    rows = []
    lengths, spans = [], []
    edge = 0.049 * depth
    for j in range(113):
        rows.append(
            [(normal * cos(i * tau / 6) + axis.cross(normal) * sin(i * tau / 6)) * edge for i in range(6)]
        )
        lengths.append(6)
        spans.append(j / 112)
    geo.grid(rows, 0, loop=True)
    for u, r in drops:
        offset = len(geo.v)
        geo.ellipsoid(-Z * (r * 0.32), (r, r, r * 1.141), 1, 11 if r > 0.24 else 7, 6 if r > 0.24 else 4)
        lengths.append(len(geo.v) - offset)
        spans.append(u)
    base = np.array(geo.v, dtype=np.float32)

    def motion(t):
        shift = np.array([curve(u, t) for u in spans], dtype=np.float32)
        return base + np.repeat(shift, lengths, axis=0)

    times = [seconds(f) for f in take.frames(2)]
    states = [motion(t) for t in times]
    geo.v = states[0].tolist()
    ob = geo.finish("Strand | Galaxies", [silk(), mat.water()], root)
    rain.shape_sequence(take, ob, times, states)
    ob.cycles.use_deform_motion = True
    if radius:
        bead = oval("Antinode", ORIGIN, (radius,) * 3, mat.water(), root, detail=66)

        def location(t):
            u = t - at
            detach = max(0.0, u) if release else 0.0
            q = sin(18.5 * u) * 0.086 * exp(-2.4 * abs(u))
            p = curve(hang, t - detach) - Z * (radius * 0.664)
            return {
                'location': p + V((-7.1, 0.363, -5.31)) * detach - Z * (45.167 * detach**2),
                'scale': (radius * (1.0 - q * 0.41), radius * (1.0 - q * 0.56), radius * (1.0 + q)),
            }

        take.animate(bead, location, step=0.5)
        if release:
            burst(
                take,
                at,
                curve(hang, at),
                (-5.2, -0.3, 1.7),
                41,
                9.3,
                0.74,
                383 + seed,
                gravity=54.0,
                spread=(radius * 0.6, radius * 0.25, 1.5),
            )
    return curve


def gossamer(take):
    fly = route(
        (25.0, -67.0, 0.0, -18.44, -13.0, 6.0, -7.0),
        (25.473, -53.0, 3.4, -7.8, 28.0, 31.0, 13.0),
        (25.791, -44.0, 7.0, -1.087, 42.0, 9.0, 6.0),
        (26.047, -33.86, 6.89, -2.36, -41.0, -17.0, -14.0),
        (26.428, -21.36, -0.16, 0.91, -29.0, 17.0, -24.0),
        (26.732, -12.24, -5.808, 4.67, 21.0, 23.0, -8.0),
        (26.988, -3.624, -6.713, 2.416, 44.0, -7.66, 12.0),
        (27.369, 8.109, -1.153, 7.759, 35.0, 24.0, 23.0),
        (27.83, 23.04, 7.76, 17.446, 6.0, 27.0, 4.0),
        (28.059, 31.36, 9.7, 16.38, -41.0, -12.0, -17.0),
        (28.379, 43.21, 3.41, 22.165, -48.0, 28.0, -21.0),
        (28.723, 57.67, -2.984, 28.52, -19.0, 13.0, -9.0),
        (29.0, 68.22, -2.864, 31.7, 21.0, 5.2, 13.0),
        pitch_depth=2.64,
        width=0.098,
        gust=0.511,
    )
    operate = rider(
        fly,
        (25.0, -39.0, -35.0, -21.0, 6.0, 0.0, 3.0, 36.4, 14.0, -16.0),
        (25.487, -26.56, -53.0, -32.0, 9.7, 1.0, 7.71, 32.1, 13.0, -13.0),
        (25.907, -9.0, -65.0, -39.0, 8.17, 0.3, 7.177, 32.0, 15.0, -2.914),
        (26.589, 4.0, -53.0, -41.0, 7.31, -1.86, 6.0, 34.0, 16.0, 18.7),
        (27.09, 11.0, -49.4, -51.0, 6.74, -1.14, 5.81, 38.0, 19.0, 23.11),
        (27.67, 6.0, -42.0, -45.0, 7.46, -0.74, 6.51, 36.0, 16.0, 7.713),
        (28.184, -13.0, -47.0, -36.0, 6.72, 0.561, 5.126, 36.81, 13.0, -12.891),
        (28.617, -24.0, -51.0, -19.0, 5.44, -1.094, 2.97, 41.0, 15.0, -3.681),
        (29.0, -31.0, -48.0, -3.0, 7.378, -0.18, 2.3, 39.0, 14.0, 16.7),
        follow=0.976,
        lead=0.31,
        shoulder=0.211,
    )
    light(
        (0.0, 0.0, 0.0), (0.467, 0.819, 0.545), gold=0.877, sky=0.394, fill=1.039, bright=1.521, silk=0.364
    )
    optics.lamp(
        "Afterglow | Below",
        (0.0, 0.0, 4.0),
        (-0.422, 0.057, -0.813),
        (0.318, 0.53, 1.0),
        59772,
        67.0,
        127.0,
        0.317,
    )
    strike(take, bar(26.396), (0.0, 0.0, 0.0), (-0.516, 0.44, 0.922), 1.163)
    camera(take, operate)
    bee.worker(take, fly, 1.31)
    bed = Border(take, 1672, 1.63)
    bed.thicket(246, 0.431, 0.86, floor=-51.0, clear=41.0, opening=(0.37, 0.296, -78))
    # Anchor the spans to recurved stems on either side of the light.
    anchors = [
        (-115.0, 24.0, -1.0),
        (-58.0, 26.0, 22.0),
        (-21.0, 22.0, 37.0),
        (29.0, 38.0, 63.0),
        (80.0, 27.0, 72.0),
        (104.0, 19.0, 47.0),
    ]
    for j, p in enumerate(anchors):
        link(
            "Suspension | Arches",
            botany.lavender(j % 2, 1),
            bed.root,
            p,
            (0.217, -0.327 if j % 2 else 0.186, 0.02),
            (1.36,) * 3,
        )
    for i in range(5):
        a, b = anchors[i : i + 2]
        web(
            take,
            bed.root,
            a,
            b,
            (6.0, 12.0, 14.0, 16.0, 7.0)[i],
            bar(min(28.551, 25.267 + i * 0.862)),
            i,
            1.912 + i * 0.245,
            64,
            True,
        )
    for j, (at, left, right, sag, radius) in enumerate(
        [
            (25.644, (-97, -34, 21), (23, 23, 26), 12.0, 3.5),
            (26.663, (-78, -9, 31), (87, 31, 52), 16.0, 3.26),
            (27.581, (-28, -34, 51), (93, 14, 67), 23.0, 4.36),
            (28.411, (12, -19, 77), (113, 51, 42), 13.0, 4.843),
        ]
    ):
        web(take, bed.root, left, right, sag, bar(at), 66 + j, radius, 87, True, 1.21)
        for k, p in enumerate([left, right]):
            link(
                "A fork",
                botany.sedge(j * 2 + k),
                bed.root,
                p,
                (0.191 * (1 if k else -1), -0.53 if k else 0.438, 0.171),
                (0.94,) * 3,
            )
    # High, fine threads stay rooted while a heavier bearing strand oscillates below.
    for j in range(4):
        web(
            take,
            bed.root,
            V(anchors[j]) + Z * 17.0,
            V(anchors[j + 1]) + Z * 19.0,
            6.47 + j,
            bar(25.93 + j * 0.873),
            222 + j,
            0.0,
            47,
            depth=0.61,
        )
    for i, (t, x, y, z, r) in enumerate(
        [
            (25.56, -34.0, -13.0, -41.0, 4.49),
            (26.29, -1.0, 18.0, -31.0, 3.21),
            (27.75, 4.0, -15.0, -22.0, 5.61),
            (28.12, 43.0, 28.0, -15.0, 4.93),
            (28.79, 29.0, -19.0, -11.0, 3.21),
        ]
    ):
        rain.drop(take, bar(t), (x, y, z), r, 46.18, -0.482, -0.061, squash=False)
    vortices(take, fly, 89, count=501, size=1.293)
    downpour(take, (0.0, 0.0, 12.0), 213.0, 1.432, 194, (-49, 104), -0.427, 109.0, 311, 84.0)


def under(take):
    """Three arpeggios, each a storey lower. Duck under the tip of the hosta."""
    import canopy

    fly = route(
        (29.0, -79.0, -0.23, 34.0, 22.0, 10.0, 13.0),
        (29.31, -65.0, 4.21, 27.0, 48.0, -26.0, 28.0),
        (29.62, -52.0, 9.0, 16.12, 16.0, -37.0, 6.0),
        (29.89, -39.0, 8.0, 9.4, -33.0, -23.0, -12.0),
        (30.12, -27.0, 3.1, 5.23, -63.0, -24.0, -26.0),
        (30.54, -7.0, -3.34, -13.77, -42.0, -43.0, -9.0),
        (30.85, 9.0, -4.166, -25.62, -17.0, -29.0, 2.0),
        (31.07, 20.0, -3.5, -32.86, 26.0, -28.0, 13.0),
        (31.38, 36.0, 3.0, -43.91, 38.0, -19.0, 23.0),
        (31.71, 53.0, 9.0, -45.88, 6.0, 9.0, 3.0),
        (32.0, 67.0, 8.18, -43.386, -27.0, 12.0, -9.0),
        pitch_depth=2.495,
        width=0.078,
        gust=0.614,
        updraft=0.36,
    )
    operate = rider(
        fly,
        (29.0, -48.0, -51.0, 3.0, 10.1, 0.0, -1.27, 31.0, 13.0, 18.0),
        (29.51, -51.0, -33.0, 34.0, 12.3, 1.0, -4.31, 26.0, 13.0, 27.7),
        (30.05, -31.5, -51.0, 41.0, 11.0, -3.0, -4.41, 31.0, 17.0, 9.6),
        (30.47, -12.0, -59.0, 6.0, 7.317, -1.0, -6.41, 38.0, 19.0, -21.76),
        (31.04, 2.0, -53.0, -14.0, 7.65, 2.0, -4.0, 41.0, 18.0, -24.117),
        (31.42, 7.0, -42.0, -21.0, 3.6, 1.0, -2.32, 40.0, 14.0, -9.0),
        (32.0, 18.0, -37.0, -29.0, 3.14, 1.0, 1.3, 41.0, 13.0, 10.8),
        follow=1.0,
        lead=0.46,
        shoulder=0.247,
    )
    light(
        (0.0, 0.0, -13.0), (0.276, 0.878, 0.627), gold=1.12, sky=0.341, fill=1.022, bright=1.413, silk=0.447
    )
    strike(take, bar(30.063), (-29.0, 0.0, 17.0), (-0.793, 0.531, 0.608), 1.31)
    optics.lamp(
        "Grass | Bounce",
        (33.0, 3.0, -34.0),
        (0.25, -0.36, -0.58),
        (0.29, 0.593, 1.0),
        82144,
        72.0,
        118.0,
        0.4,
    )
    camera(take, operate)
    bee.worker(take, fly, 1.434)
    bed = Border(take, 474, 1.47)
    bed.thicket(286.0, 0.962, 1.079, -83.0, clear=16.0)
    for j, (x, y, z) in enumerate(
        [(-83, -31, -8), (-31, 26, -16), (1, -31, -64), (43, 41, -68), (92, -47, -91)]
    ):
        bed.spike(
            (x, y, z), -0.08, -0.067, -0.167, 1.35 - j * 0.062, 1, hit=bar(29.142 + 0.582 * j), fall=0.254
        )
    leaf = canopy.pediment(take, bed.root, (139.0, 4.0, 1.1), (0.123, 0.028, 0.042))
    for j in range(11):
        canopy.pendant(
            take,
            leaf,
            (0.052 + 0.032 * j, 0.337 * sin(3.52 * j + 1.0)),
            2.14 + 1.762 * abs(cos(j)),
            bar(30.733 + 0.262 * j),
            j,
        )
    for i, (b, x, y, z, r) in enumerate(
        [
            (29.275, -56.0, -17.0, -12.0, 5.37),
            (29.598, -35.0, 23.0, -9.0, 6.08),
            (29.872, -12.0, -24.0, -42.0, 4.69),
            (30.246, -16.0, 19.0, -38.0, 5.91),
            (30.352, -26.0, -16.0, -37.0, 4.1),
            (30.81, -1.0, -18.0, -54.0, 3.02),
        ]
    ):
        rain.drop(take, bar(b), (x, y, z), r, 71.349, -0.362, -0.016, squash=False)
    vortices(take, fly, 481, count=719, size=1.517)
    downpour(take, (-114.0, 0.0, 0.0), 135, 1.71, 105, (-43, 21), -0.276, 168.0, 122, 93.0)
    downpour(take, (0.0, 0.0, 9.0), 288, 1.3, 36, (71, 161), -0.288, 142.0, 331, 113.0)


def vault(take):
    """Light transmitted by a green vault. Drops come unstitched from the ribs."""
    import canopy

    fly = route(
        (32.0, -93.0, 6.0, -4.6, -23.0, 16.0, -9.0),
        (32.53, -76.0, 1.4, 2.31, -34.0, 28.0, -16.0),
        (33.0, -60.0, -4.71, 6.44, -8.0, 6.0, -2.0),
        (33.478, -43.0, -3.144, 3.18, 33.0, -9.0, 19.0),
        (34.05, -22.0, 5.13, -0.64, 41.0, 6.0, 16.0),
        (34.52, -6.0, 7.02, 3.04, 1.0, 29.0, 1.0),
        (34.98, 11.0, 2.37, 8.12, -51.0, 18.0, -22.0),
        (35.472, 30.0, -6.0, 9.61, -35.0, -9.0, -14.0),
        (35.91, 46.0, -10.0, 5.22, -1.0, -13.0, -7.0),
        (36.29, 61.0, -9.0, 0.43, 34.0, -14.0, 16.0),
        (36.59, 72.0, -4.0, 0.82, 46.0, 16.0, 26.0),
        (36.977, 86.0, 1.0, 4.65, 27.0, 23.0, 15.0),
        (37.36, 100.0, 3.0, 4.51, -17.0, -2.0, -5.0),
        (37.69, 111.0, -1.0, 1.57, -41.0, -9.0, -20.0),
        (38.0, 122.0, -6.0, 3.63, -32.0, 16.0, -14.0),
        pitch_depth=1.89,
        updraft=0.493,
        width=0.079,
    )

    def focus(t, p):
        eye = p.point(bee.EYE).lerp(p.position, 0.4)
        a = bell(t, bar(33.097), 0.162)
        b = bell(t, bar(35.487), 0.141)
        return eye.lerp(V((-45.0, -23.0, 12.0)), a).lerp(V((49.0, -28.0, 15.0)), b)

    operate = rider(
        fly,
        (32.0, 14.0, -41.0, -35.0, 4.24, 1.13, 3.0, 33.0, 14.0, 11.0),
        (32.787, 21.0, -37.0, -43.0, 7.62, 2.0, 7.91, 32.0, 16.0, 17.0),
        (33.522, 10.0, -29.0, -54.0, 9.0, -2.0, 8.0, 33.0, 21.0, 0.38),
        (34.47, -5.0, -21.0, -79.0, 11.0, 4.0, 12.0, 35.0, 26.0, -17.8),
        (35.01, -13.0, -26.0, -64.0, 9.0, 4.0, 6.0, 36.0, 18.0, -20.0),
        (35.58, -19.0, -31.0, -58.0, 9.0, -3.0, 5.73, 37.0, 13.0, 8.3),
        (36.127, -31.0, -35.0, -46.0, 7.3, -2.0, 3.0, 42.0, 13.0, 23.4),
        (36.737, -35.0, -38.0, -35.0, 6.063, 2.0, 1.0, 39.0, 12.0, 18.5),
        (37.41, -24.0, -39.0, -13.0, 4.0, 0.49, -0.53, 44.0, 14.0, 8.8),
        (38.0, -11.0, -33.0, -2.0, 2.76, 0.0, 0.341, 40.0, 13.0, -3.1),
        follow=1.0,
        lead=0.27,
        shoulder=0.078,
        focus=focus,
    )
    light(
        (7.0, 0.0, 4.0),
        (0.151, 0.193, 1.0),
        gold=1.034,
        sky=0.49,
        fill=1.418,
        bright=0.691,
        shutter=0.377,
        silk=0.217,
    )
    optics.lamp(
        "Green | Skylight",
        (0.0, 0.0, 6.0),
        (-0.263, 0.069, 0.97),
        (0.669, 0.905, 0.728),
        220120,
        186.0,
        158.0,
        0.71,
    )
    optics.lamp(
        "Under | Sky",
        (0.0, 0.0, -4.0),
        (-0.29, -0.224, -0.821),
        (0.321, 0.584, 1.0),
        169469,
        114.0,
        127.0,
        0.59,
    )
    optics.lamp(
        "Under | Rim",
        (17.0, 0.0, 9.0),
        (0.241, 0.858, 0.041),
        (1.0, 0.611, 0.16),
        279602,
        53.0,
        119.0,
        0.124,
    )
    optics.lamp(
        "Under | Doorway",
        (79.0, 1.0, 4.0),
        (0.77, -0.67, -0.251),
        (1.0, 0.698, 0.393),
        104173,
        39.0,
        117.0,
        0.491,
    )
    strike(take, bar(35.029), (41.0, 18.0, 31.0), (0.014, 0.66, 0.82), 0.834)
    camera(take, operate)
    bee.worker(take, fly, 1.262)
    bed = Border(take, 5643, 0.614)
    bed.thicket(354, 0.716, 1.04, -56.0, clear=54.0, sunny=0.17, opening=(0.67, 0.21, -52.0))
    for i, (x, y, angle, width) in enumerate(
        [
            (-76.0, 39.0, 1.74, 24.0),
            (-48.0, -42.0, -0.967, 27.0),
            (-24.0, 63.0, 1.174, 28.0),
            (32.0, -4.0, -1.238, 32.0),
            (81.0, -25.0, 0.79, 28.0),
            (103.0, 49.0, 0.621, 39.0),
        ]
    ):
        bed.leaf(
            (x, y, 58.0 + 6.0 * (i % 3)),
            (-0.57, 0.127, angle),
            158.0,
            width,
            1.431,
            0,
            i % 4,
            False,
            bend=0.29,
        )
    root = canopy.pediment(take, bed.root, (1.0, 1.0, 23.17))
    for j, (u, v, r, b) in enumerate(
        [
            (0.146, -0.66, 3.1, 32.2),
            (0.212, 0.426, 4.49, 32.561),
            (0.294, -0.413, 5.89, 32.982),
            (0.318, 0.323, 3.3, 33.42),
            (0.395, -0.12, 3.739, 33.151),
            (0.429, -0.46, 4.283, 33.716),
            (0.46, 0.561, 4.96, 34.149),
            (0.55, -0.332, 5.121, 34.705),
            (0.614, 0.316, 4.651, 35.092),
            (0.683, -0.443, 4.691, 35.397),
            (0.74, 0.184, 6.137, 35.737),
            (0.794, -0.328, 3.604, 36.416),
            (0.864, 0.782, 3.53, 36.825),
            (0.914, -0.647, 3.06, 37.074),
            (0.955, 0.235, 3.61, 37.817),
        ]
    ):
        canopy.pendant(take, root, (u, v), r, bar(b), j % 6)
    for j in range(17):
        u = 0.047 + 0.0524 * j
        v = sin(j * 19.1 + 0.87) * 0.43 + 0.381
        canopy.pendant(
            take, root, (u, v), 1.12 + 2.342 * (0.5 + 0.5 * cos(j * 2.65)), bar(37.7 + 0.321 * j), j % 4
        )
    for i in (0, 1, 2):
        bed.sun((152.0 + 37.0 * i, 31.0 + i * 28.0, -17.0 + 22.0 * i), 0.23, 0.433, 0.667, 1.383, 1)
    vortices(take, fly, 469, count=541, size=0.843)
    downpour(take, (10.0, 0.0, 17.0), 329.0, 0.943, 384, (61, 164), -0.31, 117.0, 216, 86.0)
