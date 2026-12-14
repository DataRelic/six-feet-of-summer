"""The border. Mesh origins are at the flower head, leaf centre or grass root."""

from math import sin, cos, pi, tau, sqrt
from random import Random

import bpy
from mathutils import Vector as V

import pigment as mat
from stage import Z, ORIGIN, Surface, bezier


# Spike relative to the thorax in the first shot and on the far side of the bench.
PERCH = V((-11.75, 0.26, -11.71))
PERCH_ANGLES = (0.322, 1.414, -0.253)


def stem():
    return mat.mottle(
        'Stems | Olive', (0.011, 0.029, 0.002), (0.176, 0.219, 0.042), 6, 65, 0.036, 0.45, 0.18
    )


def leaves():
    names = ['Viridian', 'Pistachio', 'Lime', 'Pine', 'Glaucous']
    colors = [
        ((0.003, 0.021, 0.008), (0.064, 0.185, 0.046)),
        ((0.014, 0.03, 0.004), (0.137, 0.263, 0.027)),
        ((0.025, 0.061, 0.001), (0.25, 0.376, 0.035)),
        ((0.001, 0.012, 0.006), (0.029, 0.111, 0.031)),
        ((0.007, 0.021, 0.008), (0.09, 0.194, 0.137)),
    ]
    return [
        mat.mottle('Grass | ' + n, a, b, 7, 160, 0.046, 0.335, 0.275, Coat_Weight=0.29, Coat_Roughness=0.15)
        for n, (a, b) in zip(names, colors)
    ]


def violet():
    return [
        stem(),
        mat.mottle(
            'Lavender | Bract',
            (0.013, 0.003, 0.022),
            (0.125, 0.042, 0.129),
            21,
            100,
            0.032,
            0.56,
            0.16,
            Sheen_Weight=0.225,
        ),
        mat.mottle(
            'Lavender | Calyx',
            (0.021, 0.002, 0.063),
            (0.199, 0.042, 0.337),
            18,
            132,
            0.028,
            0.48,
            0.16,
            Sheen_Weight=0.24,
        ),
        mat.mottle(
            'Lavender | Bud tip', (0.042, 0.005, 0.124), (0.36, 0.074, 0.56), 14, 102, 0.024, 0.4, 0.31
        ),
        mat.mottle(
            'Lavender | Iris',
            (0.064, 0.008, 0.26),
            (0.44, 0.129, 0.816),
            13,
            127,
            0.022,
            0.42,
            0.38,
            Sheen_Weight=0.21,
        ),
        mat.mottle(
            'Lavender | Violet',
            (0.103, 0.009, 0.251),
            (0.58, 0.164, 0.595),
            18,
            94,
            0.025,
            0.43,
            0.32,
            Sheen_Weight=0.21,
        ),
        mat.mottle(
            'Lavender | Lip',
            (0.146, 0.036, 0.413),
            (0.65, 0.439, 0.97),
            24,
            180,
            0.019,
            0.41,
            0.28,
            Sheen_Weight=0.18,
        ),
        mat.solid('Lavender | Stamen', (0.77, 0.502, 0.173), 0.43),
        mat.water(),
    ]


def lavender(seed, lod=1):
    """Tapered verticillasters, fluted calyces, fused corollas and bifid lips."""
    name = f'Lavandula • {seed:02} • {lod}'
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    rng = Random(seed + 863)
    surf = Surface()
    wave = rng.uniform(0.3, 2.2)
    lean = rng.uniform(-0.04, 0.04)

    def axis(z):
        return V((wave * (cos(0.068 * z) - 1) + lean * z, 0.67 * sin(0.117 * z), z))

    surf.tube(
        [axis(-115 + i * 149 / 32) for i in range(33)], lambda t: 0.93 - 0.53 * t**3, sides=9 + lod * 3
    )
    whorls = [-24, -13.6, -5, 2, 8, 13.5, 18.2, 22.36, 26.4, 29.4, 32.1]
    for layer, level in enumerate(whorls):
        cnt = rng.randint(5, 8) if layer < 9 else 5
        phase = layer * 2.35 + rng.uniform(-0.21, 0.21)
        for j in range(cnt):
            angle = phase + (j + rng.uniform(-0.21, 0.21)) * tau / cnt
            D = V((cos(angle), sin(angle), 0))
            B = Z.cross(D)
            size = (1.0 - 0.60 * (layer / 10) ** 3) * rng.uniform(0.86, 1.17)
            z = level + rng.uniform(-0.94, 0.94)
            foot = axis(z) + D * 0.27
            upright = 0.47 + 0.39 * (layer / 10) ** 3 + rng.uniform(-0.12, 0.09)
            U = (D * sqrt(1.0 - upright**2) + Z * upright + B * rng.uniform(-0.11, 0.11)).normalized()
            Vv = U.cross(B).normalized()
            length = rng.uniform(4.03, 5.21) * size
            tube = [(0.0, 0.22), (0.165, 0.50), (0.42, 0.81), (0.78, 0.83), (1.0, 0.58)]
            sides = (6, 9, 16)[lod]
            rings = []
            for f, r in tube:
                row = []
                for i in range(sides):
                    a = i * tau / sides
                    scallop = 1 + 0.072 * cos(5 * a)
                    row.append(
                        foot
                        + U * (f * length + 0.16 * cos(5 * a) * f**5)
                        + (B * cos(a) + Vv * sin(a)) * (r * size * scallop)
                        - Vv * (0.27 * f * (1 - f))
                    )
                rings.append(row)
            surf.grid(rings, rng.choice((1, 2, 2)), loop=True)
            surf.f.append(tuple(range(len(surf.v) - sides, len(surf.v))))
            surf.mi.append(2)
            neck = foot + U * length
            if lod and j % 2 == 0:
                # Smaller papery bract beneath each pair.
                bract = [
                    foot - Vv * 0.33,
                    foot + U * (length * 0.52) - Vv * 1.04,
                    neck - Vv * 0.63 + Z * 0.19,
                ]
                surf.grid(
                    [[p - B * w, p + Vv * 0.17, p + B * w] for p, w in zip(bract, (0.39, 0.97, 0.021))], 1
                )
            open_bloom = rng.random() < (0.66 - 0.61 * (layer / 10) ** 2)
            if open_bloom:
                reach = rng.uniform(1.35, 2.51) * size
                normal = (U - Vv * rng.uniform(-0.12, 0.46)).normalized()
                base = neck + normal * reach
                surf.tube(
                    [neck - U * 0.16, neck + normal * 0.52 * reach, base],
                    lambda t: size * (0.33 + 0.295 * t * t),
                    3,
                    sides,
                    cap=False,
                )
                tint = rng.choice([4, 4, 4, 5, 6])
                for k in range(5):
                    a = (k + 0.25) * tau / 5
                    out = B * cos(a) + Vv * sin(a)
                    side = -B * sin(a) + Vv * cos(a)
                    upper = k in (0, 1)
                    petal = size * (1.22 if upper else 1.54) * rng.uniform(0.83, 1.23)
                    curl = rng.uniform(-0.365, 0.29)
                    lip = []
                    rows, cols = [(2, 2), (4, 3), (6, 5)][lod]
                    for m in range(rows + 1):
                        t = m / rows
                        width = petal * (0.213 + 0.334 * sin(pi * t * 0.927) ** 0.63)
                        row = []
                        for h in range(cols + 1):
                            v = h * 2 / cols - 1
                            cross = sqrt(max(0.03, 1.0 - 0.95 * v * v))
                            r = petal * t * (0.72 + 0.28 * cross)
                            rise = petal * (0.73 * sin(pi * t * 0.75) + t * t * curl + 0.142 * v * v)
                            row.append(base + out * (0.48 * size + r) + side * (v * width) + normal * rise)
                        lip.append(row)
                    surf.grid(lip, tint if k > 1 else min(tint + 1, 6))
                if lod == 2:
                    for k in (-1, 1):
                        tip = base + normal * 0.99 + B * k * 0.18
                        surf.tube([base, tip], 0.026, 6, sides=5)
                        surf.ellipsoid(tip, (0.075, 0.065, 0.081), 7, 7, 4)
            else:
                surf.ellipsoid(
                    neck + U * 0.292 * size,
                    (0.5 * size, 0.5 * size, 0.89 * size),
                    3,
                    6 + lod * 3,
                    4 + lod * 2,
                    Z.rotation_difference(U),
                )
            if lod and rng.random() < 0.42:
                r = size * (0.088 + rng.random() ** 2 * 0.488)
                surf.ellipsoid(
                    neck - Vv * size * (0.65 + r * 0.54) + B * rng.uniform(-0.36, 0.36),
                    (r, r, r * 1.08),
                    8,
                    8 + lod * 4,
                    5 + lod * 2,
                )
    return surf.data(name, violet())


def calendula(seed=0, lod=1, stalk=True):
    """The little sun above the burrow, a pot marigold with a ruffled disc."""
    name = f'Calendula • {seed} • {lod}' + ('' if stalk else ' • disc')
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    rng = Random(seed + 5597)
    skin = [
        stem(),
        mat.mottle(
            "Calendula | Tangerine", (0.51, 0.041, 0.002), (1.0, 0.31, 0.005), 7, 121, 0.04, 0.41, 0.4
        ),
        mat.mottle(
            "Calendula | Flame", (0.74, 0.088, 0.002), (1.0, 0.58, 0.012), 13, 183, 0.027, 0.4, 0.49
        ),
        mat.mottle(
            "Calendula | Sunlight", (0.85, 0.176, 0.001), (1.0, 0.76, 0.049), 6, 117, 0.032, 0.45, 0.44
        ),
        mat.mottle("Calendula | Heart", (0.036, 0.002, 0.0), (0.28, 0.048, 0.001), 34, 240, 0.045, 0.54),
        mat.solid("Calendula | Honey", (0.94, 0.332, 0.004), 0.46),
        mat.water(),
    ]
    m = Surface()
    if stalk:
        m.tube(
            bezier([(-6, 3, -172), (8, 1, -112), (1, 0, -33), (0, 0, -1)], 26),
            lambda u: 1.77 - 0.48 * u,
            sides=11,
        )
    m.ellipsoid((0, 0, -1.38), (6.85, 6.85, 2.816), 0, 30, 14)
    m.ellipsoid(ORIGIN, (6.55, 6.55, 2.45), 4, 36, 19)
    for j in range(15):
        a = tau * j / 15
        d = V((cos(a), sin(a), 0))
        s = Z.cross(d)
        m.grid(
            [
                [
                    d * (3.0 + 8.0 * t)
                    + s * (w * 1.648 * (0.022 + sin(t * pi) ** 0.57))
                    + Z * (-4.0 + 4 * t - 0.536 * abs(w))
                    for w in (-1, 0, 1)
                ]
                for t in (0, 0.38, 0.7, 1)
            ],
            0,
        )
    for layer in range(4):
        count = 28 - layer * 3
        for k in range(count):
            a = tau * (k + rng.uniform(-0.17, 0.17)) / count + 2.4 * layer
            d = V((cos(a), sin(a), 0))
            s = Z.cross(d)
            spread = (17.0 - 2.01 * layer) * rng.uniform(0.825, 1.21)
            width = rng.uniform(1.96, 2.64) * (1 - 0.08 * layer)
            slope = rng.uniform(-0.48, 0.09) + 0.254 * layer
            flutter = rng.uniform(-1.0, 1.0)

            def point(u, v):
                serration = 0.375 * cos(11 * v) * u**7
                radius = 4.77 + spread * u - 1.19 * u**4 * v * v + serration
                w = v * width * (0.27 + 0.763 * sin(2.88 * u) ** 0.69)
                ruffle = (0.65 * v * v + 0.21 * cos(v * 10) + v * flutter) * u
                return (
                    d * radius
                    + s * (w + 1.9 * flutter * u * u)
                    + Z * (slope * spread * u - 0.44 + 0.33 * layer + 2.62 * sin(pi * u * 0.88) + ruffle)
                )

            rows, cols = [(5, 4), (10, 8), (16, 13)][lod]
            m.grid(
                [[point(i / rows, j * 2 / cols - 1) for j in range(cols + 1)] for i in range(rows + 1)],
                rng.choice((1, 2, 2, 3)) if layer < 3 else 1,
            )
            if lod and rng.random() < 0.49:
                p = point(rng.uniform(0.32, 0.98), rng.uniform(-0.72, 0.72))
                r = 0.094 + 0.59 * rng.random() ** 3
                m.ellipsoid(p + Z * r * 0.61, (r, r, r * 0.79), 6, 12, 7)
    count = 230 + lod * 187
    for k in range(count):
        r = sqrt(k / count)
        a = k * 2.39996
        d = V((cos(a), sin(a), 0))
        p = d * (r * 6.55) + Z * (2.37 * sqrt(1 - r * r))
        h = rng.uniform(0.57, 1.22) * (1.0 + r)
        m.tube(
            [p, p + d * (r * 0.58) + Z * h],
            lambda t: 0.19 + 0.083 * t,
            rng.choice((1, 5, 5)) if r > 0.65 else 4,
            sides=5,
        )
    return m.data(name, skin)


def grass(seed, lod=1):
    name = f'Carex • {seed:02} • {lod}'
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    rng = Random(8617 + seed)
    surf = Surface()
    length = rng.uniform(90, 169)
    width = rng.uniform(1.23, 3.17)
    fall = rng.uniform(5, 44)
    twist = rng.uniform(-1.26, 1.26)
    curl = rng.uniform(-9, 9)

    def point(t, v):
        w = width * (1.0 - 0.85 * t**2.51) * (0.01 + 1.0 - t**15)
        a = twist * t
        x = w * v
        y = w * 0.24 * (abs(v) ** 0.56) + 0.053 * sin(24 * t) * v * v
        return V(
            (
                x * cos(a) - y * sin(a) + curl * t * t,
                x * sin(a) + y * cos(a) + fall * t * t,
                length * t - fall * 0.55 * t**4,
            )
        )

    rows = 21 + 12 * lod
    surf.grid(
        [[point(j / rows, v) for v in (-1.0, -0.61, -0.13, 0, 0.13, 0.61, 1.0)] for j in range(rows + 1)],
        rng.choice([0, 0, 1, 2, 3, 4]),
    )
    materials = leaves() + [mat.water()]
    if lod:
        surf.tube([point(j / rows, 0) for j in range(rows + 1)], lambda t: 0.082 * (1.034 - t), 1, 5)
        for _ in range(24):
            t, v = rng.uniform(0.28, 0.97), rng.choice((-1, 1)) * rng.random()
            r = 0.06 + rng.random() ** 3 * 0.56
            p = point(t, v) + V((-sin(t * twist), cos(t * twist), 0)) * r * 0.52
            surf.ellipsoid(p, (r, r, r * 1.15), 5, 10, 6)
    return surf.data(name, materials)


def dock_point(u, v, length, width, bend=1.0, seed=0):
    w = width * 0.5 * max(0.0001, sin(pi * u)) ** 0.62 * (1.18 - 0.37 * u)
    w *= 1.0 + 0.042 * sin(33 * u + seed) * v * v + 0.021 * sin(73 * u + seed) * v**4
    side = v * w
    h = (0.35 * abs(v) ** 0.42 + 0.11 * v - 0.067 * sin(28 * u + 2 * v + seed) * v * v) * width
    x = length * (u - 0.5) + 0.045 * length * (v * v) * sin(pi * u)
    rib = 0.064 * sin(83 * u - 6 * abs(v) + seed) * abs(v) ** 0.5
    return V((x, side, bend * (h * 0.33 + 0.036 * length * sin(5 * u + seed)) + rib))


def dock(seed, length=95.0, width=34.0, bend=1.0, wet=True, lod=1):
    name = f'Rumex • {seed} • {length} • {width} • {bend} • {wet} • {lod}'
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    rng = Random(seed)
    m = Surface()

    def p(t, v):
        return dock_point(t, v, length, width, bend, seed)

    rows, cols = [(32, 14), (88, 36), (180, 66)][lod]
    m.grid(
        [[p(i / rows, j * 2 / cols - 1) for j in range(cols + 1)] for i in range(rows + 1)], 0, flip=True
    )
    m.tube(
        [p(i / rows, 0) + Z * 0.035 for i in range(rows + 1)],
        lambda t: 0.012 + 0.38 * (1 - t) ** 0.72,
        1,
        8,
    )
    for i in range(12):
        for d in (-1, 1):
            u = 0.03 + i * 0.071 + rng.uniform(-0.015, 0.015)
            line = [
                p(u + 0.126 * t + 0.028 * sin(t * pi), t * d * 0.91) + Z * 0.033
                for t in (k / 19 for k in range(20))
            ]
            m.tube(line, lambda t: 0.008 + 0.091 * (1.0 - t), 1, 5, cap=False)
    if wet:
        for k in range((55, 210, 520)[lod]):
            u = rng.uniform(0.075, 0.967)
            v = rng.uniform(-0.98, 0.98)
            r = 0.048 + min(1.0, width / 33) * 1.065 * rng.random() ** 5
            loc = p(u, v) + Z * r * 0.3
            m.ellipsoid(loc, (r, r * 0.974, r * 0.723), 2, 10 + lod * 4, 6 + lod * 3)
    green = mat.mottle(
        'Dock | Jade',
        (0.008, 0.027, 0.0018),
        (0.117, 0.237, 0.018),
        8,
        152,
        0.077,
        0.282,
        0.213,
        Coat_Weight=0.55,
        Coat_Roughness=0.132,
    )
    vein = mat.mottle(
        'Dock | Veins',
        (0.052, 0.131, 0.019),
        (0.207, 0.289, 0.026),
        20,
        61,
        0.033,
        0.297,
        0.2,
        Coat_Weight=0.32,
    )
    return m.data(name, [green, vein, mat.water()])


def sedge(seed, wet=True, width_scale=1.0):
    """A sword leaf at macro distance. Local ankle at -115 and tip at +44."""
    name = f'Carex • {seed} • {wet} • {width_scale}'
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    rng = Random(48219 + seed)
    mesh = Surface()
    twist = rng.uniform(-0.47, 0.46)
    width = rng.uniform(3.46, 5.04) * width_scale

    def point(t, v):
        a = twist * t + 0.138 * sin(5 * t + seed)
        w = width * (1.0 - 0.44 * t**1.89) * (1.0 - t ** (8.7 * width_scale))
        lip = w * v + 0.21 * cos(9.0 * t)
        keel = w * (0.409 * abs(v) ** 0.7 + 0.059 * sin(v * 24.0) + 0.032 * cos(35 * t + v))
        ridge = (0.419 * t * t + v * 0.017) * sin(t * 6.0 + seed)
        return V(
            (
                lip * cos(a) - keel * sin(a) + 1.47 * sin(5.8 * t),
                lip * sin(a) + keel * cos(a) + ridge,
                -115.0 + 159.0 * t,
            )
        )

    mesh.grid([[point(j / 124, i / 12 - 1.0) for i in range(25)] for j in range(125)], 0)
    for v in (-0.98, -0.68, -0.29, 0.0, 0.29, 0.68, 0.98):
        mesh.tube(
            [point(j / 111, v) for j in range(112)],
            lambda t: (0.125 if not v else 0.045) * (1.03 - t**2),
            1,
            sides=6,
        )
    for side in (-1, 1):
        for i in range(92):
            t = rng.uniform(0.38, 0.952)
            p = point(t, side)
            mesh.tube(
                [p, p + V((side * 0.074, 0.016, 0.094)), p + V((side * 0.133, 0.043, 0.383))],
                lambda u: 0.044 * (1.02 - u),
                1,
                sides=4,
                cap=False,
            )
    if wet:
        for i in range(117):
            t, v = rng.uniform(0.30, 0.982), rng.uniform(-0.974, 0.974)
            p = point(t, v)
            r = 0.047 + 0.79 * rng.random() ** 4
            normal = V((-0.26 * v, 1.0, 0.021)).normalized() * rng.choice([-1, 1])
            mesh.ellipsoid(p + normal * r * 0.34, (r, r * 0.872, r * 1.346), 2, 12, 7)
    film = mat.mottle(
        'Carex | Transmitted light',
        (0.003, 0.021, 0.008),
        (0.127, 0.278, 0.019),
        6.0,
        403,
        0.027,
        0.285,
        0.43,
        Coat_Weight=0.41,
        Coat_Roughness=0.132,
    )
    vein = mat.mottle(
        'Carex | Rib', (0.026, 0.06, 0.009), (0.239, 0.36, 0.064), 12.0, 85, 0.036, 0.366, 0.341
    )
    return mesh.data(name, [film, vein, mat.water()])
