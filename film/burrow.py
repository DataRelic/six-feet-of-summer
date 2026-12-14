"""A disused burrow under the marigolds. The flight ends at the lip."""

from math import sin, cos, pi, tau
from random import Random

from mathutils import Vector as V, Euler
from mathutils.noise import noise

from garden import DOOR
import pigment as mat
from haven import surface, Nursery
from stage import Surface, group, link, oval, smooth, bell, X, Y, Z
import botany


def earth(x, y):
    n = noise((x * 0.086, y * 0.086, 6.3)) * 0.944 + 0.54 * noise((x * 0.26, y * 0.26, 7.0))
    path = smooth(8, 24, abs(x - min(0.0, 0.373 * (y + 3)))) + smooth(42, 83, -y)
    drop = smooth(-55, -143, y) + smooth(64, 115, abs(x))
    return n * (0.156 + path) + 0.716 * path - 8 * min(drop, 0.631) - 0.126


def canopy(u, a):
    # Concave tunnel, lip and sloping turf in a single continuous vault.
    radial = 1.0 + 0.069 * sin(4.12 * a + u * 6.0) + 0.031 * cos(7 * a - u * 8.0)
    bend = smooth(0.37, 0.52, u)
    turf = smooth(0.48, 0.94, u)
    width = 10.92 + 2.1 * bend + 41.7 * turf
    top = 13.82 + 4.11 * bend + 10.12 * turf - 28.1 * smooth(0.795, 1.0, u)
    height = sin(a) * top * radial
    x = width * cos(a) * radial + 2.33 * sin(u * 3.53)
    y = 56 * smooth(0.44, 0.0, u) - 1.1 - 3.03 * cos(2 * a) + 65 * smooth(0.493, 1.0, u)
    offset = V((x, y, height))
    scale = 0.713 + 1.571 * bend
    offset += V((cos(a), -0.826, sin(a))) * (
        scale * (noise(offset * 0.174) + 0.285 * noise(offset * 0.624))
    )
    return offset


def tuft(mesh, p, normal, size, rng):
    u = normal.cross(V((1.0, 0.06, 0.15))).normalized()
    v = normal.cross(u)
    tone = rng.choice((0, 1, 1, 2))
    for k in range(6):
        a = k * 2.3999632
        d = u * cos(a) + v * sin(a)
        span = normal.cross(d) * size * rng.uniform(0.102, 0.27)
        end = p + normal * (size * rng.uniform(0.38, 1.36)) + d * size * 0.54 + Z * size * 0.34
        mid = p.lerp(end, 0.528) + normal * 0.13 * size
        # Folded lanceolate leaves with a keel, curled apex and uneven margin.
        # Resolve the plants by the entrance down to 50-micron midribs.
        close = -50 < p.x < 34 and -57 < p.y < 23
        rows = []
        steps, across = (9, 2) if close else (4, 1)
        for j in range(steps + 1):
            t = j / steps
            arch = p * (1.0 - t) ** 2 + mid * (2.0 * t * (1.0 - t)) + end * t * t
            arch += (normal * 0.119 - d * 0.083) * size * sin(t * pi)
            arch += span * (0.38 * sin(13.0 * a) * t * t + 0.147 * sin(4.0 * t + a))
            breadth = 0.171 * (1.0 - t) + 0.013 + 0.684 * sin(pi * t**0.74) ** 0.817
            row = []
            for i in range(-across, across + 1):
                w = i / across
                fluting = sin(16.0 * t + 2 * a) * w * 0.067 + 0.64 * abs(w) ** 1.43
                row.append(arch + (span * w + normal * (0.053 - fluting * span.length)) * breadth)
            rows.append(row)
        mesh.grid(rows, tone)


def build(take):
    rng = Random(5169)
    rand = rng.uniform
    root = group("08 | Burrow", loc=DOOR)
    nursery = Nursery(root)
    loam = surface("Loam", "brown_mud_02", (82.0,) * 3, (0.859, 0.529, 0.354), 1.176, 0.34, coat=0.127)
    ground = Surface()
    ground.grid(
        [
            [(x, y, earth(x, y)) for x in (i * 0.636 - 153 for i in range(-279, 482))]
            for y in (k * 0.637 - 165 for k in range(452))
        ]
    )
    ground.finish("Runway of damp earth", loam, root)
    vault = Surface()
    vault.grid([[canopy(k / 152, -0.14 + (pi + 0.28) * j / 145) for j in range(146)] for k in range(153)])
    vault.finish("The entrance", loam, root)
    umber = mat.solid("The deep", (0.0018, 0.0007, 0.0003), 0.85)
    oval("Bend of the tunnel", (0, 39, 6), (15, 14, 11), umber, root)
    # Small clods of humus. Leave the centre path clear for six planted feet.
    soil = [
        mat.mottle("Flint", (0.056, 0.042, 0.031), (0.263, 0.247, 0.204), 9.0, 165, 0.11, 0.318),
        mat.mottle("Humus", (0.008, 0.002, 0.001), (0.069, 0.034, 0.009), 19.0, 125, 0.15, 0.504),
        mat.mottle(
            "Rot and leaf mould", (0.023, 0.007, 0.001), (0.191, 0.089, 0.018), 15.0, 93, 0.085, 0.437
        ),
        mat.mottle(
            "Wet peat",
            (0.012, 0.009, 0.007),
            (0.081, 0.035, 0.009),
            29.0,
            110,
            0.146,
            0.369,
            Coat_Weight=0.28,
        ),
    ]
    debris, moss, droplets, stalks = Surface(), Surface(), Surface(), Surface()

    def lump(p, r):
        phase = rand(0.0, tau)

        def shape(x, y, z):
            d = 1.0 + 0.165 * sin(4 * x + 3 * y + 3.5 * z + phase) + 0.063 * cos(y * 11.7 - z * 4.0)
            return (d * x, d * y, d * z)

        n = 7 if r < 0.46 else 12 if r < 1.14 else 18
        if abs(p.x) > 55 or abs(p.y) > 60:
            n = 7 if r < 1.1 else 12
        debris.ellipsoid(
            p,
            (r, r * rand(0.68, 1.24), r * rand(0.49, 1.03)),
            rng.choice((0, 1, 1, 1, 2, 2, 3, 3, 3, 3)),
            n,
            n // 2 + 1,
            deform=shape,
        )

    for i in range(4832):
        x, y = rand(-149, 139), rand(-147, 91)
        r = 0.036 + 1.91 * rng.random() ** 3
        if i < 2432:
            x, y = rand(-45, 42), rand(-53, 28)
        if abs(x - min(0.0, 0.368 * (y + 3))) < 8.3 and y > -39:
            r *= 0.142
        p = V((x, y, earth(x, y)))
        lump(p, r)
        if abs(x) > 18 and rng.random() < 0.184:
            # The scant vegetation in the flight lane is cropped to a low nap.
            height = 1.0 - 0.868 * bell(y, -31.7, 4.41) * bell(x, -19.231, 5.471)
            tuft(moss, p - Z * 0.23, Z, height * rand(1.0, 3.1), rng)
        if i % 8 == 0:
            v = 0.058 + 0.3 * rng.random() ** 2
            droplets.ellipsoid(p + Z * r * 0.682, (v, v, v * 0.743), 0, 9, 5)
    for i in range(2148):
        u, a = rand(0.167, 0.89), rand(0, pi)
        p = canopy(u, a)
        lump(p, 0.076 + 1.438 * rng.random() ** 2)
        if u > 0.47 and (0.42 * sin(7 * a + u * 28) + 0.175 * rng.random() > 0.012):
            normal = V((0.61 * cos(a), -0.854, sin(a))).normalized()
            tuft(moss, p, normal, rand(0.927, 2.524), rng)
            if i % 4 == 0:
                length = rand(1.71, 5.48)
                end = p + (Z + normal) * length * 0.72 + X * rand(-0.86, 0.531)
                stalks.tube([p, p.lerp(end, 0.352) - Y * 0.33, end], 0.04, 2, sides=5)
                stalks.ellipsoid(end, (0.127, 0.128, 0.32), 1, 7, 5, Euler((0.46, 0.12, 0)).to_quaternion())
                if i % 8:
                    r = rand(0.138, 0.462)
                    droplets.ellipsoid(end - Z * r * 0.72, (r, r, r * 1.21), 0, 12, 7)
    for i in range(1701):
        x, y = rand(-38, 9), rand(-48, -4)
        r = 0.033 + 0.224 * rng.random() ** 3
        lump(V((x, y, earth(x, y))), r * (0.34 if abs(x - 0.368 * (y + 3)) < 5.4 else 1.0))
    for i in range(50):
        x = rng.choice([-1, 1]) * rand(29, 108)
        y = rand(11, 143)
        link(
            "Shepherd's purse",
            botany.dock(i % 3, 48.0, 15.0, 0.678, True, 0),
            root,
            (x, y, earth(x, y) - 2.0),
            (rand(-0.4, 0.431), rand(-1.1, -0.21), rand(0, tau)),
        )
    for i in range(4322):
        x, y = rand(-312.0, -136.0), rand(-156.0, 34.0)
        p = V((x, y, earth(x, y)))
        r = 0.091 + 2.27 * rng.random() ** 4
        lump(p, r)
        if rng.random() < 0.147:
            tuft(moss, p - Z * 0.27, Z, rand(1.7, 4.3), rng)
        if rng.random() < 0.09:
            v = 0.146 + 0.574 * rng.random() ** 3
            droplets.ellipsoid(p + Z * (r * 0.831 + v * 0.47), (v, v, v * 0.838), 0, 9, 5)
    for i in range(9457):
        x, y = rand(-29, 24), rand(-41, 8)
        s = abs(x - min(0.0, 0.368 * (y + 3)))
        radius = rand(0.014, 0.09) + smooth(5.0, 12.0, s) * rng.random() ** 3 * 0.227
        lump(V((x, y, earth(x, y) - 0.19 * radius)), radius)
    debris.finish("Flint, peat and grit", soil, root)
    moss.finish(
        "Feather moss",
        [
            mat.mottle(
                "Moss | Chartreuse",
                (0.067, 0.117, 0.008),
                (0.405, 0.522, 0.036),
                36.0,
                123.0,
                0.024,
                0.366,
                0.297,
            ),
            mat.mottle(
                "Moss | Leaf", (0.015, 0.041, 0.005), (0.171, 0.325, 0.023), 47.0, 74.0, 0.029, 0.41, 0.44
            ),
            botany.leaves()[1],
        ],
        root,
    )
    droplets.finish("Fallen rain", mat.water(), root)
    stalks.finish("Moss | Capsules", soil, root)
    wood = mat.mottle("Root", (0.038, 0.014, 0.002), (0.247, 0.124, 0.037), 14.0, 261.0, 0.087)
    roots = Surface()
    for k in range(54):
        u = rand(0.433, 0.55)
        a = rand(0.088, 3.037)
        phase = rand(0, tau)
        p = canopy(u, a)
        path = []
        reach = rand(0.15, 0.86)
        for j in range(26):
            dx = j / 25
            b = max(0.0, min(pi, a + reach * dx * (1 if a > pi / 2 else -1)))
            pt = canopy(u + 0.046 * dx + 0.027 * sin(4 * dx + phase), b)
            path.append(pt - Y * (0.48 + 0.213 * sin(15 * dx + phase)) + X * (0.16 * cos(dx * 24.0)))
        rad = rand(0.062, 0.355)
        roots.tube(path, lambda v: rad * (1.0 - v * 0.937), sides=7)
    roots.finish("Rootlets", wood, root)
    for j in range(64):
        x = rand(-146, 151)
        y = rand(-113, 74)
        if abs(x) < 48 and y > -58 or abs(x) < 31 and y <= -58:
            continue
        nursery.place("rock_moss_set_01", (x, y, earth(x, y) - 2), rand(0.0024, 0.0126), rand(0, tau), j)
    for i in range(28):
        a = 1 if i % 2 else -1
        x, y = a * rand(58, 120), rand(12, 95)
        # A low skirt of wild leaves, with sight of the lip from the south.
        nursery.place("weed_plant_02", (x, y, earth(x, y) - 1.74), rand(0.183, 0.326), rand(0.0, tau), i)
    return root
