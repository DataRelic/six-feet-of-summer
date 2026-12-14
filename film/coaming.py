"""The last two scales. A second crown, this time on a nearly vertical surface."""

from math import pi
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

import bee
import silver
import rain
import optics
from flight import route, rider, downpour, strike
from music import bar
from squall import burst, vortices
from stage import group, camera, X, Z, ORIGIN, bell
from border import Border, shock


def ricochet(take, root):
    """Project the droplet onto the iron and put its local horizon on the tangent."""
    import bpy

    iron = next(ob for ob in root.children_recursive if ob.name.startswith('Foundry'))
    bpy.context.view_layer.update()
    tree = BVHTree.FromObject(iron, bpy.context.evaluated_depsgraph_get())
    hit, normal, _, _ = tree.ray_cast(iron.matrix_world.inverted() @ V((241.0, 18.1, -142.0)), -X)
    site = iron.matrix_world @ hit
    # The casting is rolled around Y, so orient local X down the wall.
    tangent = Z.rotation_difference(normal.normalized())
    anchor = group("Casting | A tangent plane", root, site, tangent)
    when = bar(106.951)
    rain.drop(take, when, ORIGIN, 4.639, 62.8, 1.329, -0.18, parent=anchor)
    rain.Impact(take, when, ORIGIN, 4.639, 817, 1.17, 0.513, parent=anchor, angle=2.761, on_leaf=False)
    burst(take, when + 0.134, site, (36.0, -9.0, -46.0), 413, 43.0, 1.17, 796, 87.0, (2.0, 4.0, 3.0), 1.14)
    return site


def squall(take):
    """The audience gets a glimpse of gold. The last gust takes it out of reach."""
    fly = route(
        (105.0, 185.0, 94.0, -42.18, -24.0, -7.0, -24.0),
        (105.161, 192.0, 90.0, -45.0, -27.0, -21.0, -29.0),
        (105.471, 203.0, 81.0, -57.0, -43.0, -42.0, -41.0),
        (105.811, 211.0, 68.0, -76.0, -49.0, -46.0, -59.0),
        (106.0, 214.0, 59.0, -83.14, -37.0, -24.0, -68.0),
        (106.316, 218.0, 45.0, -88.41, -21.0, -9.0, -73.0),
        (106.746, 222.0, 26.0, -89.77, 6.0, 4.0, -77.0),
        (107.0, 224.0, 16.0, -92.44, 23.0, -16.0, -73.0),
        (107.339, 227.0, 4.0, -106.89, -12.0, -47.0, -76.0),
        (107.661, 228.0, -9.0, -125.98, -49.0, -52.0, -93.0),
        (107.934, 224.0, -21.0, -145.814, -62.0, -48.0, -107.0),
        (108.156, 219.0, -34.0, -155.0, 37.0, -17.0, -81.0),
        (108.409, 211.0, -47.0, -159.0, 64.0, 8.0, -43.0),
        (108.684, 197.0, -59.0, -156.0, 46.0, 21.0, -17.0),
        (108.859, 189.0, -66.0, -153.31, -4.0, 16.0, 3.0),
        (109.0, 185.0, -68.0, -152.0, -21.0, 11.0, 6.0),
        pitch_depth=1.34,
        updraft=0.493,
        gust=0.716,
        width=0.116,
        ripple=1.237,
    )
    root = silver.curtain(take, (104.0, 201.0), 192.0)
    drop = ricochet(take, root)

    def plane(t, p):
        delay = 0.81 * bell(t, bar(106.888), 0.135)
        return p.point(bee.EYE).lerp(p.position, 0.164).lerp(drop, delay)

    # Start looking across her course. Race the splash and end in its lee.
    operate = rider(
        fly,
        (105.0, 21.0, -49.0, 1.0, 5.0, -7.0, -0.4, 38.0, 14.0, -11.0),
        (105.312, 29.0, -39.0, -9.0, 4.0, -6.0, -2.0, 37.0, 14.0, -17.0),
        (105.627, 33.0, -34.0, -22.0, 1.0, -7.0, -4.0, 35.0, 14.0, -9.0),
        (105.896, 41.0, -31.0, -16.0, 0.0, -6.0, -4.0, 33.0, 15.0, 16.0),
        (106.291, 51.0, -32.0, -3.0, -7.0, -9.0, -3.0, 31.0, 19.0, 23.0),
        (106.637, 56.0, -23.0, 11.0, -14.0, -8.0, -8.0, 26.0, 23.0, 11.0),
        (106.91, 58.0, 3.0, 8.0, -14.0, -4.0, -14.0, 22.0, 20.0, -13.0),
        (107.182, 57.0, 16.0, 1.0, -14.0, -2.0, -11.0, 22.0, 17.0, -24.0),
        (107.538, 39.0, 23.0, 1.0, -11.0, -1.0, -3.0, 23.0, 17.0, -8.0),
        (107.744, 29.0, 27.0, 7.0, -8.0, -3.0, -1.0, 24.0, 15.0, 11.0),
        (108.0, 27.0, 21.0, 19.0, -6.0, -3.0, -6.0, 26.0, 17.0, 39.0),
        (108.274, 28.0, 2.0, 12.0, -1.0, -5.0, -3.0, 28.0, 16.0, 32.0),
        (108.54, 23.0, -21.0, 9.0, -1.0, -1.0, 1.0, 31.0, 14.0, 6.0),
        (108.829, 3.0, -29.0, 4.0, 2.0, 2.0, 1.6, 33.0, 13.0, -19.0),
        (109.0, -11.0, -33.0, 3.0, 4.0, 2.0, 1.0, 37.0, 14.0, -16.0),
        follow=1.0,
        shoulder=0.229,
        focus=plane,
        shake=lambda t: 1.41 * shock(t, bar(107.16), 26.0) + 1.86 * shock(t, bar(108.222), 21.3),
    )
    camera(take, operate)
    bee.worker(take, fly, 1.517)
    silver.glow((206.0, 23.0, -111.0), 0.813, 1.127, 1.191, 0.000197)
    optics.lamp(
        "Downwind",
        (212.0, -47.0, -148.0),
        (-0.3, -0.713, 0.111),
        (1.0, 0.697, 0.319),
        87642,
        36.0,
        101.0,
        0.319,
        False,
    )
    strike(take, bar(108.142), (229.0, -43.0, -127.0), (-0.28, 0.987, 0.147), 1.38)
    bed = Border(take, 6903, 1.33, (0.0, 0.0, -137.0))
    bed.thicket(374.0, 0.911, 0.787, -89.0, direction=pi / 2, clear=41.0, sunny=0.23)
    far = Border(take, 964, 1.213, (207.0, 174.0, -88.0))
    far.thicket(354.0, 0.747, 0.676, -92.0, clear=31.0, sunny=0.26)
    for j in range(69):
        x = bed.rng.uniform(71.0, 331.0)
        y = bed.rng.uniform(-144.0, 137.0)
        z = bed.rng.uniform(-246.0, -214.0)
        bed.leaf((x, y, z), (0.117, 0.281, 0.29 * j), 112.0, 47.0, 1.127, int(j < 6), j % 4)
    for j in range(25):
        x = bed.rng.uniform(41.0, 117.0)
        y = bed.rng.uniform(-142.0, 106.0)
        z = bed.rng.uniform(-216.0, -94.0)
        bed.sun((x, y, z), 0.271, 0.431, -0.137 * j, bed.rng.uniform(0.9, 1.499), int(j < 4))
    for i, (b, x, y, z, r) in enumerate(
        [
            (105.228, 183.0, 57.0, -97.0, 3.611),
            (105.74, 196.0, 91.1, -82.0, 5.83),
            (106.513, 237.0, 11.0, -129.0, 4.18),
            (107.245, 251.0, -17.0, -151.0, 5.396),
            (107.94, 203.0, -41.0, -172.0, 4.531),
            (108.454, 233.0, -28.0, -182.0, 5.613),
            (108.78, 174.0, -53.0, -187.0, 4.11),
        ]
    ):
        rain.drop(take, bar(b), (x, y, z), r, 134.0, -0.52, -0.19, squash=False)
    for j in range(4):
        burst(
            take,
            bar(107.79 + j * 0.192),
            (241.0 - j * 3.0, -21.0 - j * 12.0, -122.0 - j * 7.0),
            (-72.0, -35.0, -63.0),
            137,
            38.0,
            1.34,
            716 + j,
            72.0,
            (12.0, 9.0, 14.0),
            1.46,
        )
    vortices(take, fly, 693, 877, 1.29, wind_speed=31.0)
    downpour(take, (195.0, 0.0, -114.0), 257.0, 1.367, 673, (-79.0, 83.0), -0.82, 121.0, 419, 106.0)
