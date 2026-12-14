"""A flower inside a lens of water. The first warning."""

from math import sin, cos, radians
from random import Random

import bpy
from mathutils import Vector as V, Quaternion

import bee
import botany
from border import Border, wind, shock
from music import bar
import optics
import pigment as mat
from stage import camera, link, oval, strands, bezier, X, Y, Z, bell, smooth
from path import Path
import rain


JEWEL = V((1.638, -1.271, 3.582))
R = 0.512
BACK = V((0.407, 0.919, 0.062)).normalized()


def shiver(t):
    return 0.0052 * sin(5.1 * t) + 0.009 * shock(t, 1.07, 13.0) + 0.064 * shock(t, 2.72, 24.7)


def roost(t):
    return V(
        (0.713 * wind(t + 0.5), 0.39 * sin(t * 1.76), 0.317 * sin(t * 1.931) - 0.41 * shock(t, 7.34, 10.7))
    )


def wake(t):
    lift = max(0.0, t - 7.683)
    x = 4.913 * lift * lift - 1.91 * bell(t, 8.41, 0.31)
    y = -2.09 * bell(t, 8.82, 0.438) + 2.64 * smooth(8.97, 10.01, t)
    z = (
        1.83 * lift
        + 2.83 * smooth(7.63, 8.379, t)
        + 0.276 * bell(t, 8.25, 0.41)
        - 1.22 * sin(6.03 * lift) * smooth(0.1, 0.54, lift)
        + 1.98 * bell(t, 9.625, 0.483)
    )
    p = roost(t) + V((x, y, z))
    posture = smooth(5.2, 8.8, t)
    power = (
        0.036 * bell(t, 3.29, 0.23)
        + 0.08 * bell(t, 5.74, 0.183)
        + (0.57 + 0.151 * sin(t * 11)) * smooth(6.11, 7.532, t) * (1 - smooth(7.531, 7.891, t))
        + smooth(7.531, 7.891, t)
    )
    bank = 0.617 * sin(2.101 * t) + 14.0 * bell(t, 8.162, 0.371) - 28 * bell(t, 9.63, 0.223)
    pitch = (
        0.483 * sin(3.0 * t)
        - 2.2
        + posture * (3.27 * sin(5 * t) + 22.49 * bell(t, 8.44, 0.381) + 4.0 - 10.0 * bell(t, 9.977, 0.178))
    )
    yaw = 0.821 * sin(2.962 * t) + posture * (-11.49 * bell(t, 8.78, 0.196) + 11.0 * bell(t, 9.42, 0.37))
    return bee.Pose(
        p,
        bank,
        pitch,
        yaw,
        1.0 - smooth(7.764, 8.56, t),
        power,
        -11.6 * bell(t, 5.91, 0.579) + 9.0 * bell(t, 7.074, 0.336),
    )


def bead(t):
    # A speck of spray coalesces on the last guard hairs. The ellipsoid oscillates
    # at almost constant volume, then the airstream strips it from the coat.
    wobble = shiver(t)
    radius = R * (1.0 + 0.04 * smooth(2.712, 2.831, t))
    leave = max(t - 7.511, 0.0)
    p = JEWEL + V((-0.13 * wobble, -0.42 * wobble, -0.68 * wobble))
    p += V((-5.6 * leave, -4.1 * leave, 6.8 * leave - 17.0 * leave * leave))
    return p, (radius * (1.0 - wobble * 0.72), radius * (1.0 - wobble * 0.31), radius * (1.0 + wobble))


def eyelashes(body):
    # At the starting magnification the branches on a single seta are visible.
    rng = Random(4832)
    hairs, widths = [], []
    for i in range(151):
        tip = JEWEL + V((rng.gauss(-0.116, 0.306), rng.gauss(-0.016, 0.262), -0.44 - rng.random() * 0.444))
        base = tip.normalized() * 2.719 + V((0.501, 0.063, -0.368))
        delta = tip - base
        if (tip - JEWEL).length < 0.413:
            tip.z -= 0.093
        length = rng.uniform(0.0046, 0.0126)
        side = V((rng.gauss(0.21, 0.134), rng.gauss(0.019, 0.046), rng.gauss(0.05, 0.101)))
        spine = bezier([base, base + delta * 0.34 + side, base + delta * 0.76 + side * 0.74, tip], 10)
        hairs.append(spine)
        widths.append([length * (1.0 - 0.916 * (j / 10.0) ** 1.716) for j in range(11)])
        for j in range(2, 10):
            a = j * 2.4 + i * 0.77
            root = spine[j]
            bud = V((cos(a), sin(a), 0.0)) * rng.uniform(0.017, 0.07) + delta * 0.093
            hairs.append([root + bud * (k * 0.1) + Z * (0.013 * sin(k * 0.3142)) for k in range(11)])
            widths.append([length * 0.241 * (1.0 - k * 0.098) for k in range(11)])
    strands("Plumose setae | Guard hairs", hairs, widths, bee.colors()[1], body)


GLASS = Path(
    [
        # time, distance to the drop, azimuth offset, elevation, lens, iris,
        # focal plane in radii toward the camera, framing in radii, roll
        (-0.12, 2.276, -0.182, 0.086, 84.0, 147.0, 0.22, 0.179, 0.201, -18.0),
        (0.82, 2.647, -0.083, 0.034, 69.0, 181.0, 1.55, 0.078, 0.151, -13.0),
        (1.84, 3.431, 0.009, 0.007, 62.0, 211.0, 1.865, -0.019, 0.061, -6.4),
        (2.671, 3.943, 0.051, -0.003, 59.0, 225.0, 1.901, 0.014, 0.018, -3.62),
        (2.92, 4.021, 0.057, 0.01, 58.61, 202.0, 1.723, 0.026, 0.024, -4.462),
        (3.64, 4.646, 0.098, 0.069, 57.0, 151.0, 1.811, 0.133, 0.001, -1.99),
        (4.575, 6.882, 0.294, 0.162, 54.0, 86.0, 0.782, 0.767, -0.22, 2.19),
        (5.47, 10.347, 0.588, 0.224, 52.0, 43.0, 0.161, 1.446, -0.989, 3.873),
        (6.42, 14.831, 0.749, 0.171, 51.0, 31.0, 0.054, 1.892, -1.536, 4.195),
        (7.283, 19.07, 0.811, 0.112, 48.0, 19.0, 0.0, 2.47, -1.64, 4.777),
        (8.225, 29.18, 0.63, 0.079, 43.0, 16.0, 0.0, 1.68, -1.17, -0.944),
        (9.08, 47.961, 0.319, 0.016, 39.0, 14.0, 0.0, 2.21, -0.221, -7.93),
        (10.13, 61.381, -0.037, 0.132, 38.65, 13.0, 0.0, 3.85, -0.143, 6.93),
    ]
)


def microscope(t):
    p = wake(t)
    distance, az, elevation, lens, iris, offset, dx, dz, roll = GLASS(t)
    center = p.point(JEWEL) + V((0.0, 0.0, -0.24 * shiver(t)))
    normal = (Quaternion(Z, az) @ -BACK + Z * elevation).normalized()
    right = Z.cross(normal)
    cornea = p.point(bee.EYE)
    swivel = smooth(4.39, 6.236, t)
    widen = smooth(6.74, 8.304, t)
    base = center.lerp(cornea, swivel).lerp(p.position, widen)
    eye = base + normal * distance
    target = center + right * (dx * R) + Z * (dz * R)
    target = target.lerp(cornea + X * 0.471, swivel)
    target = target.lerp(p.position + V((1.85 + 3.71 * smooth(8.05, 10.0, t), 0.0, 0.636)), widen)
    focus = (center + normal * offset * R).lerp(cornea, smooth(4.698, 5.428, t))
    focus += X * (0.636 * bell(t, 6.758, 0.195))
    focus = focus.lerp(p.position, 0.194 * smooth(7.58, 8.961, t))
    return eye, target, lens, focus, iris, radians(roll)


def jewel(take):
    bpy.context.scene.render.motion_blur_shutter = 0.322
    optics.weather((3.0, 0.0, 5.0), (0.319, 0.91, 0.171), sun=0.884, cool=0.709, sky=0.331)
    optics.glints((1.7, -0.8, 3.14), 0.714, (-0.236, 0.91, 0.17))
    optics.silk((0.0, 0.0, 9.0), 0.49)
    burst = optics.lamp(
        "Lightning | Distant bank", JEWEL, (-0.718, 0.55, 0.428), (0.52, 0.747, 1.0), 0.0, 13.0
    )
    take.animate(
        burst.data,
        lambda t: {
            'energy': 5.11 * bell(t, 0.875, 0.105)
            + 1.926 * bell(t, 1.127, 0.154)
            + 3.794 * bell(t, 7.143, 0.177)
        },
    )
    body = bee.worker(take, wake, 0.922)
    eyelashes(body)
    ob = oval("Lens | A whole summer", JEWEL, (R,) * 3, mat.water(), body, detail=120)
    take.animate(ob, lambda t: dict(location=bead(t)[0], scale=bead(t)[1]), step=0.5)
    rain.drop(take, 2.731, JEWEL + Z * 0.446 - X * 0.071, 0.155, 4.41, -0.251, -0.067, parent=body)
    camera(take, microscope)
    bed = Border(take, 319, 0.316)
    bed.thicket(162, 0.61, 0.47, floor=-47, clear=23, opening=(0.36, 0.31, -34))
    goal = V((1.64, -1.31, 3.55)) + BACK * 56.14 + Z.cross(-BACK) * (-3.86) - Z * 2.213
    flower = link(
        "The last marigold", botany.calendula(1, 2), bed.root, goal, (0.816, -0.071, -0.476), (0.608,) * 3
    )
    bed.sway(flower, 42.0, 0.138)
    optics.lamp(
        "Sun in the lens", goal, (-0.011, -0.337, 0.861), (1.0, 0.695, 0.381), 32742.0, 30.0, 56.0, 0.4
    )
    spike = link("Before the first note", botany.lavender(0, 2), bed.root, rotation=botany.PERCH_ANGLES)
    take.animate(
        spike,
        lambda t: {'location': roost(t) + botany.PERCH - Z * (1.31 * shock(t, 7.75, 7.655))},
    )
    for x, y, z, tilt in [
        (-26, 17, -7.0, -0.37),
        (-9, 21, -4.0, 0.24),
        (31, 18, -7.0, -0.33),
        (54, 26, -14.0, -0.26),
        (72, 26, 7.0, 0.163),
        (58, -24, -23.0, 0.255),
    ]:
        bed.spike((x, y, z), tilt, scale=0.837, lod=1, hit=bar(1) if x > 40 else None)
    rain.curtain(take, (4.0, 0.0, 6.0), 97, (-9, 76), amount=0.311, tilt=-0.27)
    rain.air(take, (19.0, 0.0, 4.0), extent=83, count=136, size=0.572)
    rain.drop(take, 7.407, (8.21, -6.35, -2.1), 1.17, 28.3, -0.28, squash=False)


def towers(take):
    """G, F, E-flat, D. Four heads buckle, coming nearer on each entrance."""
    from flight import route, rider, light, downpour, strike
    from squall import whip, bow, burst

    fly = route(
        (1.0, -59.0, 0.0, 12.0, -13.0, -6.0, 8.0),
        (1.294, -52.0, -0.41, 8.914, -25.0, -12.0, -7.0),
        (1.85, -39.5, -3.0, 6.7, 14.0, 13.0, -4.0),
        (2.1, -34.0, -2.79, 9.8, 37.0, 13.0, 15.0),
        (2.612, -22.0, 3.5, 5.69, 4.0, -16.0, 14.0),
        (2.948, -15.8, 3.9, 3.5, -38.0, 6.0, -11.0),
        (3.183, -10.0, 0.16, 6.44, -54.0, 26.0, -25.0),
        (3.47, -4.0, -4.41, 9.38, -8.0, 4.0, -21.0),
        (3.92, 5.8, -6.43, 6.69, 39.0, -12.0, -1.0),
        (4.214, 12.6, -2.21, -0.73, 53.0, -28.0, 27.0),
        (4.534, 19.67, 3.9, -6.86, 8.0, -6.0, 27.0),
        (4.917, 26.91, 6.84, -6.78, -22.0, 13.0, 12.0),
        (5.39, 32.51, 5.21, -2.146, -16.0, 20.0, 4.0, 0.32),
        (5.738, 37.0, 3.33, -1.3, 12.0, 16.0, -5.0, 0.11),
        (6.0, 42.4, 2.7, -1.94, 19.0, 1.0, 7.0),
        pitch_depth=0.725,
        gust=0.71,
        ripple=1.45,
    )

    def concussion(t):
        return sum((0.214 + i * 0.128) * shock(t, bar(i + 1) + 0.114, 21.3) for i in range(4))

    def focus(t, p):
        a = p.point(bee.EYE).lerp(p.position, 0.31)
        return a + Y * (3.2 * bell(t, bar(2.89), 0.119) - 2.1 * bell(t, bar(4.12), 0.116))

    boom = rider(
        fly,
        (1.0, -24.0, -53.0, 6.0, 9.0, 0.1, 4.72, 35.4, 16.0, 6.5),
        (1.66, -16.0, -66.0, -1.2, 9.6, 0.0, 4.82, 33.7, 16.0, -8.0),
        (2.1, -14.0, -69.0, -3.36, 10.1, 0.0, 5.1, 32.0, 19.0, -14.5),
        (2.54, -7.0, -61.0, 0.43, 8.14, 1.0, 2.94, 38.0, 16.0, -8.0),
        (3.12, 11.0, -57.0, 7.0, 5.93, 0.46, 2.23, 36.0, 17.0, 16.0),
        (3.587, 16.0, -52.0, 15.0, 6.49, -3.3, 2.2, 33.0, 16.0, 6.0),
        (4.0, 14.0, -55.0, 13.0, 7.34, -2.0, 0.487, 34.0, 17.0, -12.81),
        (4.542, -5.3, -56.0, 1.0, 5.286, 1.0, -0.47, 35.0, 19.0, -16.45),
        (4.98, -23.0, -44.0, -3.0, 5.159, 2.7, -2.0, 38.0, 16.0, 0.718),
        (5.538, -36.0, -29.0, 2.4, 5.32, 1.12, -0.74, 43.0, 13.0, 4.561),
        (6.0, -38.0, -19.0, 10.1, 5.69, 0.6, -0.626, 38.0, 14.0, -2.7),
        shake=concussion,
        focus=focus,
        shoulder=0.257,
    )
    light((0.0, 0.0, 7.0), (0.46, 0.892, 0.069), 1.23, 0.452, 0.89, 1.04, 0.32)
    strike(take, bar(1), scale=0.47)
    bee.worker(take, fly, 0.996)
    camera(take, boom)
    bed = Border(take, 273, 1.71)
    bed.thicket(237, 0.368, 0.509, floor=-65, clear=31.0, opening=(0.558, 0.247, -41))
    # These four plants have deforming stems. The angle and the height lost in
    # the bend increase as they approach the foreground.
    for j, (p, angle, scale, sag, period) in enumerate(
        [
            ((-11.0, 31.0, 16.0), (0.03, 0.089, 0.006), 1.12, 0.806, 0.534),
            ((-1.0, 24.0, 15.5), (-0.034, 0.054, -0.021), 1.196, 0.892, 0.534),
            ((7.0, 16.0, 12.1), (0.012, 0.029, -0.025), 0.996, 0.953, 0.481),
            ((41.0, -17.3, 29.5), (-0.014, 0.069, 0.054), 1.04, 1.061, 0.397),
        ]
    ):
        onset = bar(j + 1)
        bend = whip(onset + 0.115, sag, period, 0.93 if j == 3 else 0.537, 0.272 * j)
        ob, stalk = bow(
            take,
            botany.lavender(j % 3, 1 if j < 2 else 2),
            bed.root,
            ["G | Windward", "F | Eclipse", "E flat | Near miss", "D | Fall"][j],
            p,
            angle,
            scale,
            bend,
            span=(-1.14, 0.137),
        )
        impact = stalk(onset + 0.02, (0.38, -2.55, -5.1))
        rain.drop(take, onset + 0.02, impact, 3.71 + 0.224 * j, 55.8, -0.42)
        burst(
            take,
            onset + 0.021,
            impact,
            (-28.1 - 5.3 * j, -9.0, -4.281),
            138 + 12 * j,
            32.477,
            1.39,
            384 + j,
        )
    for x, y, z, lean, size in [
        (-79, 24, 2, -0.17, 0.746),
        (-49, 43, -26, 0.22, 0.681),
        (-19, -31, -45, -0.841, 0.67),
        (38, 39, 8, 0.868, 1.2),
        (57, 24, 14, 0.379, 0.895),
        (84, 12, -6, 0.214, 0.713),
        (98, -9, 16, -0.291, 0.913),
        (85, -17, -23, 0.136, 0.861),
    ]:
        bed.spike((x, y, z), lean, scale=size, lod=1)
    for x, y, z, tilt in [
        (-62, -19, -151, -0.3),
        (-24, 28, -117, 0.14),
        (26, 43, -111, -0.19),
        (65, 26, -112, 0.48),
        (78, -36, -86, 0.37),
    ]:
        bed.blade((x, y, z), tilt, -0.039, 0.026, 0.924, hit=bar(3.41), fall=0.35)
    bed.leaf((-56, -41, -33), (0.171, -0.308, 0.225), 107, 32, 0.54, seed=4)
    bed.leaf((54, 19, -32), (0.14, -0.328, -0.21), 88, 46, 0.716, seed=2)
    rain.drop(take, bar(5.59), (45.8, 17.414, -19.0), 5.247, 34.6, -0.37, squash=False)
    rain.drop(take, bar(2.551), (-14.0, 16.0, -25.0), 2.684, 41.65, -0.435, squash=False)
    downpour(take, (-8, 0, 4), 217, 2.916, 433, (-34, 99), tilt=-0.626, speed=142)
