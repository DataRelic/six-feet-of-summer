"""The last descending sequence, from the brick edging to the burrow.

The first nine seconds of the closing shot. The same wet edging, loam and
flower bed are seen again from above at the end of the pullback.
"""

from math import tau, radians, sin, cos
from random import Random

from mathutils import Vector as V, Euler

import bee
import burrow
import garden
import optics
import pigment as mat
import rain
from music import bar
from stage import Surface, Z, ORIGIN, group, smooth, clamp, bezier
from path import phrase
from border import shock
from squall import burst, vortices
from flight import strike


APPROACH = [
    (120.0, -453.0, -194.0, 148.0, -23.0, -13.0, -12.0),
    (120.244, -441.0, -198.0, 137.0, -31.0, -42.0, -18.0),
    (120.681, -421.0, -206.0, 99.0, -17.0, -61.0, -11.0),
    (121.0, -407.0, -207.0, 72.0, 23.0, -44.0, 7.0),
    (121.259, -397.0, -204.0, 53.7, 46.0, -64.0, 16.0),
    (121.461, -390.0, -201.0, 47.56, 16.0, -36.0, 9.0),
    (121.694, -381.0, -202.0, 35.48, -39.0, -51.0, -22.0),
    (121.879, -372.0, -207.0, 30.61, -49.0, -21.0, -24.0),
    (122.0, -367.0, -209.0, 28.77, -31.0, -8.0, -13.0),
    (122.193, -356.0, -212.0, 27.11, 17.0, 4.0, 4.0),
    (122.456, -343.0, -208.0, 32.31, 49.0, 21.0, 23.0),
    (122.771, -328.0, -198.0, 35.61, 43.0, 6.0, 34.0),
    (123.0, -316.0, -191.0, 33.19, 3.0, -13.0, 18.0),
    (123.288, -303.0, -188.0, 27.66, -24.0, -11.0, -3.0),
    (123.556, -289.0, -189.0, 25.19, -24.0, 7.0, -8.0),
    (123.821, -278.0, -186.0, 29.21, 29.0, 17.0, 25.0),
    (124.0, -269.0, -179.0, 31.61, 52.0, 16.0, 41.0),
    (124.263, -258.0, -167.0, 28.25, 37.0, -17.0, 49.0),
    (124.51, -249.0, -155.0, 30.13, -19.0, 16.0, 41.0),
    (124.864, -232.0, -139.0, 21.16, -31.0, -32.0, 31.0),
    (125.0, -226.0, -135.0, 17.67, -17.0, -23.0, 29.0),
    (125.361, -211.0, -124.0, 13.51, 41.0, 1.0, 43.0),
    (125.69, -201.0, -107.0, 15.83, 61.0, 21.0, 57.0),
    (126.0, -191.0, -91.0, 17.891, 17.0, 3.0, 46.0),
    (126.36, -174.0, -76.0, 13.17, -44.0, -21.0, 26.0),
    (126.626, -158.0, -71.0, 10.54, -28.0, -3.0, 13.0),
    (126.877, -144.0, -65.0, 13.74, 31.0, 21.0, 31.0),
    (127.0, -139.0, -61.0, 15.361, 46.0, 16.0, 42.0),
    (127.299, -127.0, -48.0, 17.22, 33.0, 12.0, 46.0),
    (127.614, -98.0, -35.0, 23.71, -17.0, 21.0, 19.0),
]


# Camera relative to the thorax. Through the middle section the horizon
# sweeps across a bevel and settles at the height of the moss capsules.
TRACKING = phrase(
    (120.0, 6.0, -44.0, 7.0, 4.0, 1.0, -1.0, 37.0, 15.4, 0.0),
    (120.244, -6.0, -42.0, 19.0, 9.0, 2.0, -7.0, 33.0, 15.0, -12.0),
    (120.654, -28.0, -33.0, 37.0, 11.0, 0.0, -17.0, 27.0, 17.0, -28.0),
    (121.0, -34.0, -14.0, 51.0, 12.0, 0.0, -16.0, 24.0, 16.0, -51.0),
    (121.3, -28.0, 0.0, 58.0, 11.0, -3.0, -11.0, 23.0, 17.0, -36.0),
    (121.69, -26.0, 14.0, 54.0, 9.0, -1.0, -8.0, 21.0, 21.0, 3.0),
    (122.0, -31.0, 16.0, 32.0, 9.0, -1.0, -4.0, 22.0, 19.0, 31.0),
    (122.39, -36.0, 7.0, 9.0, 12.0, 6.0, 1.0, 21.0, 16.0, 27.0),
    (122.687, -39.0, -9.0, -3.0, 13.0, 3.0, 4.0, 23.0, 14.0, 13.0),
    (123.0, -44.0, -21.0, -9.0, 9.0, 3.0, 4.0, 25.0, 16.0, -11.0),
    (123.36, -31.0, -31.0, -4.0, 7.0, -1.0, 3.0, 27.0, 16.0, -19.0),
    (123.615, -23.0, -39.0, 2.0, 7.0, -1.0, 2.0, 32.0, 16.0, -14.0),
    (124.0, -9.0, -48.0, 17.0, 8.0, 3.0, -1.0, 31.0, 16.0, 8.0),
    (124.311, 9.0, -49.0, 23.0, 9.0, 4.0, -4.0, 29.0, 18.0, 18.0),
    (124.618, 26.0, -46.0, 21.0, 6.0, 6.0, -2.36, 31.0, 16.0, 27.0),
    (124.87, 31.0, -37.0, 18.0, 7.0, 6.0, -2.17, 33.0, 17.0, 22.0),
    (125.22, 36.0, -31.0, 11.0, 6.0, 3.0, -1.51, 34.0, 13.0, 6.0),
    (125.633, 40.0, -11.0, 1.0, 5.0, 6.0, 1.0, 33.0, 15.0, -21.0),
    (126.0, 39.0, -5.0, -4.0, 4.0, 3.0, 1.0, 34.0, 15.0, -27.0),
    (126.291, 36.0, -12.0, -5.0, 4.0, 2.0, 1.0, 39.0, 15.0, -12.0),
    (126.639, 26.0, -26.0, -4.0, 4.6, 3.0, 2.0, 42.0, 15.0, 12.0),
    (127.0, 8.0, -29.0, 2.0, 4.0, 1.0, 2.0, 38.0, 15.0, 21.0),
    (127.3, -11.0, -36.0, 9.0, 5.0, 2.0, 0.35, 34.0, 13.0, 6.0),
    (127.624, -33.0, -42.0, 14.0, 7.0, 3.0, 1.24, 38.0, 15.0, -14.0),
    (127.82, -50.0, -36.0, 20.0, 8.0, 1.0, -1.0, 41.0, 13.0, -22.0),
    (128.16, -42.0, -38.0, 12.0, 9.0, 2.0, -1.0, 41.0, 13.0, -19.0),
)


def operate(t, pose):
    import cornea

    p = pose.position
    x, y, z, a, b, c, lens, stop, roll = TRACKING(t)
    w = smooth(bar(124.06), bar(124.817), t) * (1.0 - smooth(bar(126.979), bar(127.721), t))
    force = sum(
        0.791 * shock(t, bar(k) + 0.079, 19.6)
        for k in (121.0, 121 + 1 / 3, 121 + 2 / 3, 123.13, 124.0, 124.667, 126.0, 127.0)
    )
    jitter = V((0.24 * sin(6.707 * t), 0.29 * cos(9.143 * t), force + 0.24 * sin(12.17 * t)))
    eye = p + V((x, y, z)) + jitter
    target = p + V((a, b, c)) + jitter * 0.417
    w = max(w, 1.0 - smooth(bar(120.12), bar(120.674), t))
    focus = p.lerp(pose.point(bee.BELLY), 0.411).lerp(cornea.focus(t, pose, eye), w)
    return eye, target, lens, focus, stop, radians(roll + 0.63 * force)


def brick(j):
    p, a = garden.edging(j)
    return V(p), Euler(a).to_quaternion()


def surface(j, x, y):
    p, q = brick(j)
    dx, dy = x - p.x, y - p.y
    normal = q @ Z
    return V((x, y, p.z + (37.5 - dx * normal.x - dy * normal.y) / normal.z))


def clay_rain(take, root):
    """Rain along the brickwork. The ledge has real bevels and is unevenly laid."""
    rng = Random(814)
    wet = Surface()
    grit = Surface()
    for j in (16, 17):
        p, q = brick(j)
        for i in range(3514):
            u, v = rng.uniform(-110.0, 110.0), rng.uniform(-44.0, 44.0)
            pos = p + q @ V((u, v, 37.5))
            r = 0.048 + 0.616 * rng.random() ** 6
            if i % 2 or i % 7:
                wet.ellipsoid(
                    pos + q @ Z * (r * 0.292),
                    (r, r * 0.961, r * 0.669),
                    steps=11 if r > 0.283 else 6,
                    rings=7 if r > 0.283 else 4,
                    rotation=q,
                )
            else:
                grit.ellipsoid(pos, (r * 2.0, r * 1.42, r * 0.84), i % 3, 8, 6, rotation=q)
    wet.finish("Clay | Menisci", mat.water(), root)
    soil = [
        mat.mottle("Brick | Grit", (0.042, 0.011, 0.002), (0.27, 0.142, 0.061), 8.0, 143.0, 0.114, 0.44),
        mat.solid("Brick | Sand", (0.243, 0.136, 0.091), 0.417),
        mat.solid("Brick | Cinder", (0.061, 0.037, 0.018), 0.437),
    ]
    grit.finish("Clay | Grit", soil, root)
    for i, (k, x, y, r) in enumerate(
        [
            (121.0, 521.0, -201.0, 4.32),
            (121 + 1 / 3, 548.0, -238.0, 4.66),
            (121 + 2 / 3, 565.0, -197.0, 5.01),
            (122.412, 609.0, -225.0, 3.77),
            (123.13, 647.0, -193.0, 4.19),
            (124.0, 668.0, -214.0, 5.14),
            (124 + 2 / 3, 689.0, -174.0, 4.57),
        ]
    ):
        j = 16 if x < 619 else 17
        pos = surface(j, x, y)
        anchor = group("Clay | Wet edge", root, pos, brick(j)[1])
        at = bar(k)
        rain.drop(take, at, ORIGIN, r, 106.0, -0.21, -0.023, parent=anchor)
        rain.Impact(take, at, ORIGIN, r, 256 + i, 1.174, 0.421, anchor, 0.14 + i * 1.47, False, True)
        burst(
            take,
            at,
            pos,
            (-19.0, -15.0, 31.0),
            127,
            29.6,
            1.39,
            341 + i,
            123.0,
            (4.0, 3.0, 0.414),
            1.113,
            soil[0],
        )


def capsule_wood(take, root):
    """Moss sporophytes leaning out over the strip of mud behind the brick."""
    rng = Random(7436)
    umber = mat.mottle("Moss | Seta", (0.051, 0.013, 0.002), (0.347, 0.113, 0.021), 13, 114, 0.016, 0.516)
    lime = mat.mottle(
        "Moss | Capsules", (0.054, 0.063, 0.004), (0.451, 0.471, 0.018), 22, 218, 0.042, 0.361, 0.27
    )
    emerald = mat.mottle(
        "Moss | Rosette", (0.021, 0.061, 0.003), (0.217, 0.42, 0.013), 11, 68, 0.04, 0.36, 0.269
    )
    shelf = Surface()
    path = [V((p[1], p[2], 0.0)) for p in APPROACH]

    def occupied(x, y):
        p = V((x, y, 0.0))
        for a, b in zip(path, path[1:]):
            u = clamp((b - a).dot(p - a) / (b - a).length_squared)
            if (p - a.lerp(b, u)).length < 18.7:
                return True
        return False

    for j in range(279):
        x, y = rng.uniform(-286.0, -83.0), rng.uniform(-136.0, -3.0)
        if occupied(x, y):
            continue
        for i in range(rng.randint(6, 16)):
            u, v = x + rng.uniform(-6.0, 6.0), y + rng.uniform(-6.0, 6.0)
            p = V((u, v, burrow.earth(u, v) - 0.61))
            size = rng.uniform(1.3, 4.7)
            burrow.tuft(shelf, p, Z, size, rng)
            if not i % 3:
                a = rng.uniform(0.0, tau)
                direction = V((cos(a), sin(a), 0.0))
                length = rng.uniform(4.0, 24.0)
                top = p + Z * length + direction * length * 0.33
                stem = bezier(
                    [p, p + Z * length * 0.3, p + Z * length * 0.731 - direction * 0.661, top], 11
                )
                shelf.tube(stem, lambda t: 0.124 - 0.053 * t, 0, sides=7)
                axis = Z.rotation_difference((Z * 0.648 + direction * 0.72).normalized())
                shelf.ellipsoid(top + axis @ Z * 0.61, (0.321, 0.312, 0.826), 1, 11, 8, rotation=axis)
                shelf.ellipsoid(top + axis @ Z * 1.267, (0.241, 0.239, 0.167), 0, 10, 5, rotation=axis)
                r = rng.uniform(0.097, 0.68)
                shelf.ellipsoid(top - Z * r * 0.42 + direction * r * 0.822, (r, r, r * 1.08), 3, 10, 7)
    shelf.finish("Forest floor | Setae & capsules", [umber, lime, emerald, mat.water()], root)
    # Two more drops throw dark soil and a shower of grit into the air.
    for j, (x, y, b) in enumerate([(-233.0, -106.0, 125.149), (-139.0, -41.0, 126.871)]):
        p = V((x, y, burrow.earth(x, y)))
        at = bar(b)
        rain.drop(take, at, p, 4.81, 146.0, -0.393, 0.063, parent=root)
        burst(
            take,
            at,
            p,
            (-17.0, -9.0, 59.0),
            341,
            51.0,
            1.41,
            458 + j,
            136.0,
            (3.0, 3.0, 1.21),
            1.1,
            mat.spindrift(),
            root,
            name="Mud | Splash",
        )
        um = mat.mottle("Peat", (0.009, 0.002, 0.001), (0.124, 0.071, 0.023), 17.0, 136.0, 0.13, 0.449)
        burst(
            take,
            at + 0.036,
            p,
            (-26.0, -7.0, 34.0),
            167,
            26.0,
            1.518,
            275 + j,
            134.0,
            (3.0, 3.0, 0.79),
            0.791,
            um,
            root,
            name="Mud | Flint",
        )


def storm(take, flight):
    h = burrow.DOOR
    root = group("09 | The edging")
    clay_rain(take, root)
    under = group("09.1 | The last gust", root, loc=h)
    capsule_wood(take, under)
    for i, (p, dir) in enumerate(
        [
            ((-377.0, -201.0, 48.0), (0.23, 0.913, 0.36)),
            ((-234.0, -136.0, 26.0), (-0.431, 0.812, 0.18)),
            ((-152.0, -73.0, 21.0), (0.13, 0.898, 0.38)),
        ]
    ):
        center = h + V(p)
        optics.lamp(
            "The sun just over the rim",
            center,
            dir,
            (1.0, 0.487, 0.141),
            (156384.0, 127837.0, 89621.0)[i],
            41.0,
            116.0,
            0.36,
            False,
        )
        optics.lamp(
            "Clouds | Long edge",
            center,
            (0.04, -0.47, 0.83),
            (0.469, 0.694, 1.0),
            (81166.0, 54746.0, 38416.0)[i],
            46.0,
            97.0,
            0.56,
        )
    strike(take, bar(120.041), h + V((-448.0, -201.0, 137.0)), (-0.31, 0.944, 0.461), 1.391)
    for i, (k, x, y, z, r) in enumerate(
        [
            (120.177, -409.0, -211.0, 57.0, 5.611),
            (120.816, -438.0, -229.0, 29.0, 4.78),
            (122.72, -341.0, -223.0, -38.0, 4.153),
            (123.342, -291.0, -206.0, -31.0, 4.19),
            (124.367, -254.0, -141.0, -37.0, 5.61),
            (125.746, -175.0, -113.0, -37.0, 3.98),
            (126.623, -164.0, -93.0, -36.0, 4.56),
            (127.437, -103.0, -67.0, -21.0, 3.317),
        ]
    ):
        rain.drop(take, bar(k), (x, y, z), r, 129.3, -0.432, -0.107, squash=False, parent=under)
    vortices(take, flight, 751, 1464, 1.27, from_time=bar(120.0) - 0.18, to_time=bar(128.49))
    rain.curtain(
        take,
        h + V((-284.0, -157.0, 41.0)),
        451.0,
        (-104.0, 113.0),
        693,
        0.646,
        151.0,
        -0.419,
        -108.0,
        163.0,
    )
    rain.air(
        take,
        h + V((-248.0, -84.0, 26.0)),
        171.0,
        829,
        731,
        size=1.063,
        height=34.0,
        pivot=h,
        epoch=bar(125.0),
    )
