"""The scale reveal. From the burrow to an ordinary six-foot garden seat."""

from math import sin, cos, pi, tau, exp, sqrt
from random import Random

import bpy
import numpy as np
from mathutils import Vector as V, Euler

from border import Border
from stage import Surface, group, link, oval, bezier, X, Z, ORIGIN
from haven import Nursery, surface
import after_rain
import botany
import pigment as mat
import optics


SPAN = 6 * 304.8
HOME = SPAN / 2
DOOR = V((HOME, -14.5, 0.0))
DEPARTURE = DOOR - X * SPAN + Z * 511.3


def board(name, wood, parent, xyz, dim, bevel=3.0, angle=None, segments=3):
    x, y, z = (0.5 * d for d in dim)
    mesh = Surface()
    mesh.add(
        [
            (-x, -y, -z),
            (x, -y, -z),
            (x, y, -z),
            (-x, y, -z),
            (-x, -y, z),
            (x, -y, z),
            (x, y, z),
            (-x, y, z),
        ],
        [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (1, 2, 6, 5), (0, 4, 7, 3)],
    )
    ob = mesh.finish(name, wood, parent, xyz, angle, smooth_shade=False)
    if bevel:
        mod = ob.modifiers.new("Worn edges", 'BEVEL')
        mod.width, mod.segments, mod.harden_normals = bevel, segments, True
        mod = ob.modifiers.new("Planed faces", 'WEIGHTED_NORMAL')
        mod.keep_sharp = True
    return ob


def bench(root, macro=False):
    rng = Random(574)
    frame = group("The six-foot seat", root)
    iron = mat.mottle(
        "Verdigris | Cast iron",
        (0.008, 0.017, 0.016),
        (0.063, 0.16, 0.119),
        4.7,
        287.0,
        0.78,
        0.395,
        Metallic=0.48,
        Coat_Weight=0.46,
    )
    brass = mat.mottle(
        "Brass | Round-head screw",
        (0.135, 0.046, 0.008),
        (0.53, 0.294, 0.079),
        grain=27,
        relief=0.12,
        rough=0.261,
        Metallic=0.92,
    )
    oak = []
    for i in range(10):
        tint = rng.uniform(0.76, 1.03)
        oak.append(
            surface(
                f"Oak | plank {i + 1:02}",
                "rough_wood",
                (1269, 471, 927),
                (1.94 * tint, 0.87 * tint, 0.458 * tint),
                2.04,
                0.239,
                pi / 2,
                (rng.random(), rng.random(), 0.24),
                0.177,
            )
        )
    screws = Surface()
    # The seat dips between the knees and the small of the back.
    for j in range(6):
        y = 119 + j * 78
        z = 426 - 14 * sin(pi * j / 5)
        a = -0.102 * cos(pi * j / 5)
        board(f"Seat | {j + 1}", oak[j], frame, (0, y, z), (SPAN, 68, 33), 6, (a, 0, 0), 5)
        for x in (-808, 808):
            screws.ellipsoid((x, y, z + 16.4), (6.8, 6.8, 2.8))
    for j in range(4):
        z = 523 + 101 * j
        y = 544 + 20 * j + 4 * j * j
        a = -0.16 - 0.073 * j
        board(f"Back | {j + 1}", oak[j + 6], frame, (0, y, z), (SPAN, 34, 92), 6, (a, 0, 0), 6)
        for x in (-808, 808):
            screws.ellipsoid((x, y - 16.7 * cos(a), z - 16.7 * sin(a)), (7.6, 3.0, 7.6))
    screws.finish("Brass screw heads", brass, frame)
    cast = Surface()
    resolution = 4 if macro else 1
    for sign in (-1, 1):
        x = sign * 808

        def mould(points, radius, sides=12, flatten=1.0):
            verts = bezier([(x, *p) for p in points], 27 * resolution)
            cast.tube(verts, radius, sides=sides * resolution, flatten=flatten)

        def spiral(anchor, radius, phase, direction, thickness=8.6):
            path = []
            for i in range(59 * resolution + 1):
                t = i / (59 * resolution)
                a = phase + direction * t * 2.74 * pi
                r = radius * (1.0 - t) ** 1.36
                path.append((x, anchor[0] + r * cos(a), anchor[1] + r * sin(a)))
            cast.tube(path, lambda u: thickness * (1.0 - 0.4 * u), sides=11 * resolution)
            cast.ellipsoid(path[-1], (8.0, 9.0, 9.0))

        for front, y in [(True, 60), (False, 613)]:
            d = 1 if front else -1
            mould(
                [(y, 18), (y + 32 * d, 116), (y + 117 * d, 176), (y + 82 * d, 404)],
                lambda u: 17.4 + 6.0 * u + 7 * exp(-(((u - 0.05) * 11) ** 2)),
                18,
            )
            cast.ellipsoid((x, y, 11), (36, 45, 12), steps=27)
            cast.ellipsoid((x, y + 42 * d, 114), (22, 24, 29), steps=22 * resolution, rings=10 * resolution)
            cast.ellipsoid((x, y + 86 * d, 338), (26, 28, 34), steps=22 * resolution, rings=10 * resolution)
            mould(
                [(y + 75 * d, 195), (y + 90 * d, 310), (y + 233 * d, 313), (320, 383)],
                lambda u: 15.0 - 4.0 * sin(pi * u),
            )
            spiral((y + 153 * d, 329), 51, -1.62, d, 9.0)
        mould([(99, 405), (193, 391), (456, 367), (557, 406)], 19.8, 20, 1.14)
        mould([(515, 348), (572, 441), (571, 593), (679, 851)], 22.0, 17)
        cast.ellipsoid((x, 679, 851), (23.0, 22.0, 27.0), steps=22)
        mould([(125, 418), (189, 568), (32, 639), (189, 633)], 16.0)
        mould([(152, 629), (295, 640), (389, 670), (564, 642)], 17.0)
        spiral((214, 551), 80, 1.719, 1, 11.5)
        spiral((448, 540), 96, 1.73, -1, 10.5)
        mould([(166, 456), (341, 426), (289, 636), (557, 632)], 9.7)
        mould([(169, 631), (338, 659), (355, 425), (538, 452)], 9.7)
        board(
            "Hand rest",
            oak[2 if sign > 0 else 6],
            frame,
            (x, 351, 655),
            (457, 59, 23),
            9,
            (0, -0.032, pi / 2),
            6,
        )
    cast.tube([(-810, 449, 355), (810, 449, 355)], 14.2, sides=20)
    cast.finish("Foundry | Volutes", iron, frame)
    return frame


def tea(root, xyz):
    cup = group("Tea left in the rain", root, xyz, (0, 0, -0.29))
    glaze = mat.mottle(
        "Glaze | Bone china",
        (0.551, 0.482, 0.38),
        (0.923, 0.878, 0.738),
        3,
        145,
        0.06,
        0.269,
        Coat_Weight=0.8,
        Coat_Roughness=0.098,
    )
    blue = mat.solid("Cobalt | Hand painted", (0.011, 0.041, 0.159), 0.22, Coat_Weight=0.52)
    gold = mat.solid("Tea | Assam", (0.073, 0.013, 0.001), 0.081, Coat_Weight=0.8)
    mesh = Surface()

    def spin(profile, slots=None):
        for j, (low, high) in enumerate(zip(profile, profile[1:])):
            mesh.grid(
                [
                    [(r * cos(i * tau / 96), r * sin(i * tau / 96), z) for i in range(96)]
                    for r, z in (low, high)
                ],
                slots.get(j, 0) if slots else 0,
                loop=True,
            )

    spin(
        [
            (0.0, 0.0),
            (34.0, 0.0),
            (36.0, 3.0),
            (36.0, 6.0),
            (47.0, 6.0),
            (66.0, 12.0),
            (75.0, 15.0),
            (76.0, 18.0),
            (74.0, 19.0),
            (68.0, 18.0),
            (63.0, 16.0),
            (43.0, 10.0),
            (0.0, 10.0),
        ],
        {7: 1, 9: 1},
    )
    spin(
        [
            (0.0, 10.0),
            (28.0, 10.0),
            (29.0, 15.0),
            (26.0, 16.0),
            (34.0, 19.0),
            (42.0, 33.0),
            (47.0, 52.0),
            (48.0, 63.0),
            (48.0, 69.0),
            (49.0, 71.0),
            (49.0, 73.0),
            (45.0, 73.0),
            (44.0, 69.0),
            (42.0, 48.0),
            (0.0, 48.0),
        ],
        {2: 1, 7: 1, 9: 1, 10: 1, 13: 2},
    )
    mesh.tube(
        bezier([(46, 0, 57), (91, 0, 86), (78, 0, 28), (38, 0, 28)], 46),
        lambda u: 3.9 + 1.7 * cos(tau * u),
        0,
        sides=14,
    )
    mesh.finish("Cobalt ring", [glaze, blue, gold], cup)
    oval("Black tea", (0, 0, 56.3), (45.0, 45.0, 1.5), gold, cup, detail=64)
    return cup


def terrace(take, root):
    paving = surface(
        "Cobbles | Limestone",
        "mossy_cobblestone",
        (2060,) * 3,
        (0.51, 0.596, 0.589),
        8.2,
        0.485,
        coat=0.26,
        world=True,
    )
    # Match the height texture in the shader. Water collects between the crowned stones.
    image = bpy.data.images["mossy_cobblestone – Displacement"]
    w, h = image.size
    buffer = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(buffer)
    heights = buffer[::4].reshape(h, w)
    x, y = np.meshgrid(np.linspace(-3750, 3750, 762), np.linspace(-3010, -211, 304))
    z = (heights[(y * h / 2060).astype(int) % h, (x * w / 2060).astype(int) % w] - 0.51) * 57
    z += 3.3 * np.sin(0.006 * x) * np.cos(0.009 * y)
    cobbles = Surface()
    cobbles.grid(np.dstack([x, y, z]).tolist())
    cobbles.finish("Limestone path", paving, root)
    water = mat.Shader("Pools | Sky in stone")
    co = water.node("TexCoord", -1512, 80).outputs['Object']
    current = water.node("VectorMath", -1183, 81, operation="ADD")
    water.assign(current, 0, co)
    take.write(
        water.tree,
        [take.start, take.end],
        {current.inputs[1].path_from_id("default_value"): [(0.0, 0.0, 0.0), (1061.0, 17.4, -746.0)]},
    )
    wave = water.noise(0.024, 2.48, 0.59, 0.027, current.outputs[0])
    pools = water.finish(
        water.bsdf(
            (0.627, 0.739, 0.771),
            0.052,
            IOR=1.333,
            Normal=water.bump(wave, 0.56, 1.39),
            Transmission_Weight=0.972,
        )
    )
    # The broad daylight on the stone has already been softened by the canopy.
    # Let it reach the bottom of each shallow pool through the refracting surface.
    pool = board("Rainwater between stones", pools, root, (0.0, -1607, -24.6), (7350, 2787, 30), 0)
    pool.visible_shadow = False
    bed = surface(
        "Border | Saturated earth",
        "brown_mud_02",
        (814,) * 3,
        (0.647, 0.535, 0.446),
        17.0,
        0.335,
        world=True,
    )
    board("Flower bed", bed, root, (0, 2078, -77), (10700, 4640, 142), 16)
    brick = fired_clay()
    for j in range(29):
        loc, angle = edging(j)
        board("Edge", brick, root, loc, (241, 109, 75), 8.6, angle, 7)


def fired_clay():
    """Weathered garden pavers at both house and insect scale.

    Geometry coordinates are millimetres. Larger patches hold a film of water,
    with rough broken highlights around the baked grit and dark kiln pits.
    """
    s = mat.Shader("Edging | Rain on fired clay")
    p = s.node("NewGeometry", -2209, 371).outputs["Position"]
    fired = s.noise(0.021, 6.7, 0.61, 0.729, p, -1862, 833)
    grog = s.noise(0.553, 4.47, 0.67, 0.22, p, -1850, 301)
    sand = s.noise(3.46, 3.32, 0.579, 0.098, p, -1841, -28)
    pores = s.node('TexVoronoi', -1871, -392, feature='F1')
    s.settings(pores, dict(Vector=p, Scale=1.63, Randomness=1.0))
    tips = s.ramp(
        pores.outputs['Distance'],
        [(0.046, (0.016,) * 3), (0.106, (0.18,) * 3), (0.166, (0.598,) * 3), (0.237, (0.691,) * 3)],
        -1524,
        -446,
    )
    fines = s.math("MULTIPLY", grog, 0.621, -1497, 322)
    # The same grains drive variation in mineral colour, wetness and relief.
    grains = s.math("ADD", fines, s.math("MULTIPLY", sand, 0.379, -1497, 71), -1236, 188)
    tone = s.math(
        "ADD",
        s.math("MULTIPLY", fired, 0.471, -1278, 597),
        s.math("MULTIPLY", grains, 0.529, -999, 391),
        -761,
        681,
    )
    baked = s.ramp(
        tone,
        [
            (0.126, (0.026, 0.017, 0.013)),
            (0.321, (0.052, 0.019, 0.012)),
            (0.407, (0.086, 0.026, 0.016)),
            (0.486, (0.173, 0.058, 0.033)),
            (0.538, (0.244, 0.079, 0.038)),
            (0.624, (0.369, 0.177, 0.099)),
            (0.687, (0.478, 0.283, 0.142)),
            (0.83, (0.734, 0.529, 0.364)),
        ],
        -468,
        717,
    )
    wet = s.ramp(fired, [(0.396, (0.866,) * 3), (0.477, (0.573,) * 3), (0.614, (0.189,) * 3)], -934, 109)
    substrate = s.math("ADD", grains, s.math("MULTIPLY", tips, 0.5, -1218, -173), -957, -342)
    height = s.math("ADD", substrate, s.math("MULTIPLY", fired, 2.375, -1298, -726), -651, -427)
    normal = s.bump(height, 0.687, 0.273, -221, -258)
    film = s.bump(height, 0.32, 0.138, -147, -567)
    shadow = s.node('MixRGB', -99, 642, blend_type='MULTIPLY')
    s.assign(shadow, 0, 0.73)
    s.assign(shadow, 1, baked)
    s.assign(shadow, 2, tips)
    return s.finish(
        s.bsdf(
            shadow.outputs[0],
            0.486,
            235,
            175,
            Normal=normal,
            Coat_Weight=wet,
            Coat_IOR=1.333,
            Coat_Roughness=0.156,
            Coat_Normal=film,
        )
    )


def edging(j):
    return ((j - 14) * 248, -204, -21), (0.031 * cos(j), 0.024 * sin(j), 0.019 * cos(j * 1.25))


def cottage(take, root, nursery):
    house = group("Kitchen | Late sun", root, (-2840, 2468, -17), (0, 0, -0.26))
    clay = surface("Edwardian red brick", "brick_wall_006", (2750,) * 3, (0.86, 0.76, 0.69), 17.5)
    eggshell = mat.mottle(
        "Paint | Flax", (0.216, 0.187, 0.117), (0.685, 0.668, 0.53), 4.0, 68, 0.101, 0.438, Coat_Weight=0.18
    )
    shadow = mat.mottle(
        "Paint | Linseed", (0.008, 0.024, 0.016), (0.065, 0.117, 0.107), 4, 56, 0.164, 0.488
    )
    lamp = after_rain.kitchen(take)
    glass = mat.solid(
        "Kitchen window | Old glass",
        (0.647, 0.754, 0.781),
        0.193,
        Metallic=0.24,
        Transmission_Weight=0.83,
        IOR=1.512,
    )
    board("Wall", clay, house, (-936, 93, 1827), (6662, 223, 4026), 13)
    for center in (-731, 1265):
        opening = group("Sash", house, (center, -82, 1218))
        board("Recess", shadow, opening, (0, 27, 0), (1274, 47, 1781), 12)
        board("Window | Light", lamp, opening, (0, -3, 0), (1142, 3, 1614), 0)
        board("Glazing", glass, opening, (0, -23, 0), (1142, 4, 1614), 1)
        for x in (-614, 614):
            board("Surround", eggshell, opening, (x, -42, 0), (109, 156, 1825), 7)
        for x in (-184.0, 184.0):
            board("Muntin", eggshell, opening, (x, -55, 0), (27, 51, 1652), 3)
        for z in (-855, 855):
            board("Frame", eggshell, opening, (0, -42, z), (1311, 147, 98), 7)
        for z in (-408, 0, 408):
            board("Rail", eggshell, opening, (0, -57, z), (1148, 59, 64 if z == 0 else 28), 4)
        board("Stone sill", eggshell, opening, (0, -66, -942), (1441, 288, 95), 11)
        for x in (-338, 201):
            nursery.place("planter_pot_clay", (x, -100, -892), 0.897, x * 0.01, parent=opening)
            nursery.place("periwinkle_plant", (x, -100, -710), 1.49, x * 0.01, 0, opening)
    board("Corner", eggshell, house, (2386, -27, 1290), (115, 162, 2880), 8)
    pipe = Surface()
    pipe.tube([(2167, -93, -10), (2167, -93, 3630)], 51.0, sides=20)
    for z in (111, 1131, 2082):
        pipe.tube([(2167, -93, z), (2167, -93, z + 31)], 56.0, sides=24)
    pipe.finish("Downpipe", shadow, house)
    fence = group("Green gate", root, (3110, 3043, 0), (0, 0, 0.063))
    for j in range(-10, 17):
        x = j * 186
        height = 1480 + 31 * sin(j * 0.53) + 66 * sin(0.43 * j + 0.3)
        board("Picket", shadow, fence, (x, 0, height / 2), (175, 38, height), 11)
    for z in (287, 1197):
        board("Fence rail", shadow, fence, (428, -41, z), (5114, 63, 96), 7)
    for j in (-2, 0, 2):
        board("Oak post", shadow, fence, (j * 713, -140, 830), (103, 117, 1696), 14)
        oval("Finial", (j * 713, -140, 1711), (78, 78, 91), shadow, fence)


def pot_marigold(bed, xyz, tilt, depth, spin, size, lod):
    """An arched peduncle keeps the disc facing south while the stalk stays rooted."""
    p = V(xyz)
    rng = Random(int(p.x * 10))
    q = Euler((depth, tilt, spin)).to_quaternion()
    base = V((p.x + rng.uniform(-25, 26), p.y + rng.uniform(10, 45), -19.0))
    bush = group("Calendula | Root", bed.root, base)
    link("Calendula | Sun", botany.calendula(rng.randrange(2), lod, False), bush, p - base, q, (size,) * 3)
    wire = Surface()
    nodes = bezier([ORIGIN, V((3, 0, 0.51 * p.z)), p - base - q @ (Z * 47), p - base - q @ (Z * 1.8)], 36)
    wire.tube(nodes, lambda t: size * (1.875 - 0.693 * t), sides=12)
    for k in range(7):
        i = 4 + 3 * k
        a = k * 2.4 + spin
        normal = V((cos(a), sin(a), 0.39))
        side = Z.cross(normal)
        length = size * rng.uniform(29, 59)
        leaf = []
        for j in range(21):
            u = j / 20.0
            mid = nodes[i] + length * (normal * u + Z * (0.29 * sin(pi * u * 0.79) - 0.539 * u * u))
            w = 7.0 * size * (0.02 + sin(pi * u**1.47) ** 0.66)
            leaf.append(
                [
                    mid + side * w * v + Z * (0.146 * w * v * v + 0.14 * size * cos(13 * u + v))
                    for v in (-1.0, -0.62, -0.13, 0.0, 0.13, 0.62, 1.0)
                ]
            )
        wire.grid(leaf, k % 3 + 1)
    wire.finish("Calendula | Leaves and peduncle", [botany.stem(), *botany.leaves()[:3]], bush)
    bed.sway(bush, 0.0, 0.077, step=3)


def plant(take, root, nursery):
    rng = Random(668)
    rand = rng.uniform
    bed = Border(take, 22, 0.26)
    bed.root.parent = root
    for i in range(29):
        x = rand(-3946, 3525)
        y = rand(1442, 4486)
        if abs(x - y * 0.373) < 477 or (x < -1378 and y > 1600):
            continue
        size = rand(0.945, 1.54)
        shrub = nursery.place("shrub_02", (x, y, -8), size, rand(0, tau), i)
        bed.sway(shrub, 0, 0.052, step=5)
    # Distant foliage stops the garden before the horizon, leaving a gap in the hedge.
    for i in range(23):
        x = rand(-3500, 7025)
        y = rand(5188, 8030)
        if abs(x - y * 0.37) < 610:
            continue
        shrub = nursery.place("shrub_02", (x, y, -123), rand(1.59, 3.13), rand(0, tau), i)
        bed.sway(shrub, 0, 0.046, step=6)
    for side in (-1, 1):
        for j in range(18):
            x, y = side * rand(1440, 2870), rand(-685, 1763)
            size = rand(0.406, 1.01)
            shrub = nursery.place("shrub_02", (x, y, -31), size, rand(0, tau), j)
            bed.sway(shrub, 0, 0.078, step=4)
        for j in range(16):
            x, y = side * rand(1080, 1844), rand(-341, 758)
            if side == 1:
                x += 431.0
            ob = nursery.place("fern_02", (x, y, -3), rand(0.526, 1.279), rand(0, tau), j)
            bed.sway(ob, 0, 0.113, step=4)
        for j in range(39):
            x, y = side * rand(1242, 2220), rand(-632, 1206)
            size = rand(0.697, 2.026)
            seed = rng.randint(0, 3)
            ob = nursery.place("periwinkle_plant", (x, y, -18), size, rand(0, tau), seed)
            bed.sway(ob, 0, 0.067, step=5)
    for j in range(22):
        ob = nursery.place(
            "fern_02", (rand(-1150, 1103), rand(713, 1580), -6), rand(0.74, 1.385), rand(0, tau), j
        )
        bed.sway(ob, 0, 0.089, step=5)
    for j in range(36):
        ob = nursery.place(
            "periwinkle_plant",
            (rand(-1590, 1489), rand(814, 1459), -23),
            rand(0.894, 2.19),
            rand(0, tau),
            j % 2,
        )
        bed.sway(ob, 0, 0.092, step=6)
    for j in range(11):
        x = rand(-1120, 226)
        ob = nursery.place("shrub_04", (x, rand(225, 619), -31), rand(0.692, 1.02), rand(-0.35, 0.43))
        bed.sway(ob, 0, 0.062, step=5)
    for j in range(101):
        x = rand(-1205, 1351)
        if abs(x - HOME) < 188:
            continue
        y = rand(-188, 151)
        if HOME - 391 < x < HOME - 153 and y < 0.0:
            y += 182.0
        nursery.place("weed_plant_02", (x, y, -7.0), rand(0.485, 1.46), rand(0, tau), j)
        if j % 2:
            nursery.place("rock_moss_set_01", (x, y, rand(-19, -5)), rand(0.019, 0.055), rand(0, tau), j)
    for j in range(194):
        x = rand(-1119, 1500)
        if abs(x - HOME) < 183:
            continue
        y = rand(-169, 84)
        if HOME - 394 < x < HOME - 176 and y < 0.0:
            y += 174.0
        bed.blade(
            (x, y, -15), rand(-0.74, 0.7), rand(-0.43, 0.51), rand(-1.0, 1.0), rand(0.54, 1.48), 0, 0.091
        )
    # The marigolds above the burrow. The largest of these splits the light in the prologue.
    pot_marigold(bed, (HOME + 19.5, -6.7, 133.0), -0.059, 0.991, -0.182, 1.13, 2)
    for j in range(39):
        x = HOME + rand(95, 426)
        y = rand(-166.0, 122.0)
        size = rand(0.82, 1.92)
        z = rand(79, 133) * size
        pot_marigold(bed, (x, y, z), rand(-0.47, 0.44), rand(0.31, 0.827), rand(-0.6, 0.713), size, 0)
        nursery.place(
            "flower_ursinia", (max(HOME + 155, x + 68), y, -16.0), rand(0.414, 0.84), rand(0, tau), j
        )
    for j in range(27):
        x = rand(-984, 652)
        if j % 3 == 0:
            nursery.place("flower_ursinia", (x, rand(-167, 155), -9.0), 0.849, rand(0, tau), j)
        if j < 11:
            bed.spike(
                (x, rand(-75, 114), rand(71, 137)),
                rand(-0.534, 0.48),
                rand(-0.43, 0.52),
                scale=rand(1.04, 1.53),
                lod=0,
            )
    # One pot of lavender marks the departure end of the seat.
    nursery.place("planter_pot_clay", (-1048, -43, -14), 1.804, 0.23)
    dirt = surface("Potting mix", "brown_mud_02", (399,) * 3, (0.45, 0.31, 0.261), 4.4)
    board("Root ball", dirt, root, (-1048, -43, 339), (294, 294, 33), 16)
    for j in range(5):
        nursery.place(
            "weed_plant_02", (-1048 + rand(-105, 85), rand(-101, 66), 341), rand(0.88, 1.4), rand(0, tau), j
        )
    for j in range(106):
        r, a = 136 * sqrt(rng.random()), rand(0, tau)
        p = (-1048 + r * 1.813 * cos(a), -43 + r * 1.728 * sin(a), 355 + rand(85, 225) - r * 0.17)
        bed.spike(
            p, r * 0.00474 * cos(a), -r * 0.00474 * sin(a), rand(-0.218, 0.28), rand(1.851, 2.38), 0, 0.057
        )
    for j in range(91):
        r, a = rand(12, 167), rand(0, tau)
        bed.blade(
            (-1048 + r * cos(a), -43 + r * sin(a), 340),
            rand(-0.98, 0.79),
            rand(-0.63, 0.54),
            rand(-1.0, 1.0),
            rand(0.68, 1.6),
            0,
        )
    # The horizontal spike from the opening is still there in the pullback.
    # Its roost and the entrance are one full seat length apart in plan.
    origin = group("Departure | Six feet to the burrow", bed.root, DEPARTURE)
    spike = link("Before the first note", botany.lavender(0, 2), origin, botany.PERCH, botany.PERCH_ANGLES)
    bed.sway(spike, 88.0, 0.021, step=3)
    return bed


def shower(take, parent):
    rng = Random(78289)
    rand = rng.uniform
    colors = [
        mat.radiance("Garden | Sky", (0.67, 0.826, 1.0), 1.11),
        mat.radiance("Garden | Sun", (1.0, 0.766, 0.373), 4.146),
        mat.radiance("Garden | Against the hedge", (0.288, 0.382, 0.365), 0.92),
    ]
    for j in range(5):
        sheet = Surface()
        speed = rand(1189, 1424)
        vec = V((rand(-0.216, -0.068), rand(-0.051, 0.047), -1))
        for i in range(5251):
            h = rand(6, 3950 + speed * (take.end - take.start + 3) / 24.0)
            p = V((rand(-2660, 2740), rand(-1512, 2608), 0.0)) - vec * h
            w = rand(0.244, 0.824)
            tail = vec * rand(5.0, 38.0)
            tint = 2 if i % 3 else 0 if i % 7 else 1
            sheet.add([p - tail * 0.6, p - X * w, p + X * w, p + tail * 0.4], [(0, 1, 2), (2, 1, 3)], tint)
        ob = sheet.finish("The shower passes", colors, parent)
        ob.visible_diffuse = ob.visible_shadow = ob.visible_glossy = False
        take.animate(ob, lambda t: {'location': vec * (speed * (t - (take.start - 1) / 24.0))}, step=6)


def yard(take):
    root = group("07 | The garden")
    nursery = Nursery(root)
    bench(root)
    terrace(take, root)
    cottage(take, root, nursery)
    plant(take, root, nursery)
    nursery.place("garden_gloves_01", (-512, 261, 430.2), 1.19, -0.84, lean=-0.021)
    nursery.place("watering_can_metal_01", (-585, -434, -3), 1.527, 1.991)
    cup = tea(root, (448.0, 218, 434))
    after_rain.last_gust(root, cup)
    shower(take, root)
    return root


def light(take):
    center = V((0, 0, 437))
    sun = (0.382, 0.918, 0.197)
    optics.storm_sky(sun, 0.891, 1.013)
    optics.lamp("A patch of sun", center, sun, (1.0, 0.641, 0.311), 9.24, 2.32)
    optics.lamp("Skylight", center, (-0.363, -0.381, 0.863), (0.647, 0.79, 1.0), 1.525, 48.0)
    optics.lamp(
        "Whitewashed wall", center, (0.894, -0.41, 0.372), (1.0, 0.793, 0.543), 24600000, 1850, 3030, 0.76
    )
    optics.mist((342, 2326, 1700), (4960, 2245, 2381), 0.000092, 0.594)
    optics.lamp(
        "Patio fill",
        (-434, 85, 314),
        (-0.09, -0.992, 0.43),
        (0.635, 0.82, 1.0),
        25600000.0,
        2390,
        2006,
        0.57,
    )
    optics.lamp(
        "Return | Through glass",
        (-922, -137, 356),
        (-0.4, 0.06, 0.92),
        (1.0, 0.81, 0.544),
        9240000.0,
        505,
        767,
        0.76,
    )
    optics.lamp(
        "Return | Hedge",
        (1018, 16, 129),
        (0.64, -0.116, 0.78),
        (1.0, 0.612, 0.271),
        3920000.0,
        215,
        595,
        0.93,
    )
    optics.silk((0, 19, 374), 0.161, 27.0)
    bpy.context.scene.view_settings.look = 'AgX - High Contrast'
