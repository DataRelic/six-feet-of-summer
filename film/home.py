"""Last cadence to six feet. From the final flare through the pullback without a cut."""

from math import sin, cos, pi, tau, floor, radians

from mathutils import Vector as V, Quaternion

import bee
import burrow
import clay
import doorstep
import garden
import optics
import rain
from stage import Z, camera, bell, smooth, mix
from path import Path
from music import bar, contour

LAND = bar(130)
H = burrow.DOOR

# At the downbeat her tarsi stop moving. Only the abdomen and folded wings settle.
RUN = Path(
    [(bar(k) - LAND, *values) for k, *values in clay.APPROACH]
    + [
        (-3.2, -84, -31, 27, -33, -6, -5),
        (-2.72, -68, -38, 21, 24, -11, -12),
        (-2.21, -49, -39, 13.5, 27, 1, 11),
        (-1.81, -36, -34, 10.0, 6, 8, 18),
        (-1.38, -29, -31, 11.84, -24, 18, 8),
        (-1.02, -25, -31.3, 12.62, -13, 12, 0),
        (-0.56, -18.3, -30.3, 8.85, -4, -4, 12),
        (-0.175, -12.52, -28.5, 5.84, 3, 8, 29),
        (0.0, -11.73, -27.86, 4.51, 0, 1, 34),
        (0.09, -11.69, -27.83, 4.294, -2, -2, 34.2),
        (0.261, -11.73, -27.86, 4.559, 0.1, 1.3, 34.3),
        (0.543, -11.73, -27.86, 4.46, 0.4, 1.0, 34),
        (0.78, -11.73, -27.86, 4.50, 0.0, -0.8, 34),
        (1.127, -10.26, -26.06, 4.42, 1.0, -0.8, 50),
        (1.834, -4.1, -15.0, 4.41, 1.0, -0.41, 73),
        (2.197, -1.88, -9.91, 4.51, 0.0, 3.0, 75),
        (2.35, -1.38, -8.94, 4.48, 0.0, 2.0, 74),
        (2.661, 0.26, -4.62, 4.49, 0, 2.0, 71),
        (3.44, 2.8, 9.16, 4.46, 0, 0, 86),
        (4.17, 3.021, 22.41, 4.41, 0, 0, 89),
        (5.12, 3.1, 40.36, 4.42, 0, 0, 90),
        (19.0, 3.1, 40.36, 4.42, 0, 0, 90),
    ]
)


def arrival(t):
    u = t - LAND
    x, y, z, bank, pitch, yaw = RUN(u)
    wing = 1.0 - smooth(0.063, 0.627, u)
    feet = smooth(-1.35, -0.063, u)
    walk = smooth(0.767, 1.18, u) * (1.0 - smooth(4.09, 4.556, u))
    z += 0.196 * walk * sin(tau * 8 * (u - 0.78)) + 0.711 * contour(t) * (1.0 - feet)
    bank += 2.2 * walk * sin(tau * 4.0 * (u - 0.78))
    pitch += walk * 0.88 * cos(23.81 * u)
    look = 13 * bell(u, -0.77, 0.58) + 14 * bell(u, 0.59, 0.27) - 6 * bell(u, 1.91, 0.22)
    look += 17.36 * bell(u, 2.192, 0.274)
    buffet = 1.0 - smooth(-3.83, -3.01, u)
    if buffet:
        y += buffet * 0.446 * (sin(3.87 * t) + 0.52 * cos(11.73 * t))
        z += buffet * (1.34 * contour(t, 0.084) + 0.318 * sin(5.17 * t) + 0.127 * sin(12.832 * t))
        bank += buffet * (2.441 * cos(4.69 * t) + 1.383 * sin(9.37 * t))
        pitch += buffet * (2.418 * sin(7.946 * t) + 0.94 * sin(12.164 * t))
        look += buffet * 0.381 * (RUN(u + 0.21)[5] - yaw)
    return bee.Pose(H + V((x, y, z)), bank, pitch, yaw, feet, wing, look)


def walk(t, pose, side, pair):
    u = t - LAND
    weight = smooth(-0.546, -0.023, u)
    if not weight:
        return 0.0, None
    # Tripod gait. Alternate the two outer feet on one side with the middle foot
    # on the other. Positions in the stance phase stay fixed on the actual ground.
    opposite = (pair == 1) ^ (side == 1)
    start = LAND + 0.882 - (0.125 if opposite else 0.0)
    now = max(start, min(t, LAND + 4.75))
    stride = (now - start) * 4.0
    i, phase = floor(stride), stride % 1.0

    def anchor(step):
        p = arrival(start + (0.25 + step) / 4.0)
        q = Quaternion(Z, radians(p.yaw))
        foot = p.position + q @ V(((3.64, -0.729, -6.9)[pair], side * (2.31, 3.42, 3.81)[pair], 0))
        dx, dy, _ = foot - H
        foot.z = burrow.earth(dx, dy) + 0.181
        return foot

    planted = anchor(i).lerp(anchor(i + 1), smooth(0.52, 1.0, phase))
    planted.z += 0.864 * sin(pi * smooth(0.52, 1.0, phase))
    planted.z += max(0.0, pose.position.z - 4.63)
    return weight, pose.attitude.inverted() @ (planted - pose.position)


# Offsets from the nest while in macro, then from the centre of the seat.
BOOM = Path(
    [
        # seconds from chord, eye xyz, look-at xyz, focal length, f-number, horizon
        (-3.2, -134.0, -67.0, 47.0, -76.0, -30.0, 26.0, 41.0, 13.0, -22.0),
        (-2.52, -91.0, -80.0, 25.0, -54.0, -32.0, 16.0, 39.0, 11.6, -10.0),
        (-1.78, -42.0, -81.0, 15.0, -29.0, -33.0, 9.88, 42.0, 13.5, 7.0),
        (-1.04, -19.0, -74.0, 8.64, -20.0, -32.0, 10.45, 43.0, 15.0, 3.2),
        (-0.28, -12.0, -63.0, 6.88, -10.63, -27.0, 5.61, 41.0, 21.5, -0.64),
        (0.39, -10.56, -59.0, 6.34, -10.37, -26.3, 4.08, 42.5, 23.1, -0.17),
        (1.25, -10.79, -55.0, 7.0, -7.67, -21.0, 4.31, 43.0, 21.0, 0.14),
        (1.746, -21.53, -46.0, 10.36, -5.5, -12.74, 4.68, 44.0, 23.7, 0.717),
        (2.21, -28.91, -36.0, 14.51, -3.62, -6.0, 4.74, 55.0, 35.4, 1.41),
        (2.69, -25.79, -38.0, 13.42, -1.74, -3.3, 5.2, 51.0, 26.83, 1.13),
        (3.36, -17.76, -45.0, 9.92, 1.66, -1.3, 6.4, 46.0, 18.5, 0.94),
        (4.16, -16.0, -54.0, 12.2, 1.0, -0.1, 7.5, 48.0, 13.3, 0.334),
        (4.84, -11.2, -87.0, 19.6, 2.0, 5.31, 11.0, 46.0, 10.1, 0.0),
        (5.47, -5.0, -152.0, 44.0, 5.0, 11.0, 35.0, 43.0, 8.12, -0.4),
        (5.97, 5.0, -192.0, 79.0, 11.0, 12.0, 103.0, 45.0, 5.4, -1.5),
        (6.36, 21.0, -231.0, 102.0, 15.0, 14.0, 127.0, 47.0, 4.12, -1.83),
        (6.91, 64.0, -413.0, 174.0, -37.0, 36.0, 132.0, 39.0, 4.4, -2.96),
        (7.59, 164.0, -981.0, 386.0, -237.0, 121.0, 213.0, 34.0, 4.07, -1.8),
        (8.31, 326.0, -1964.0, 739.0, -556.0, 161.0, 337.0, 35.0, 3.06, -0.6),
        (9.53, 501.0, -3139.0, 1141.0, -895.0, 203.0, 397.0, 38.0, 2.266, 0.287),
        (11.23, 568.0, -3745.0, 1340.0, -1020.0, 224.0, 431.0, 41.82, 2.36, 0.0),
        (14.2, 497.0, -3887.0, 1389.0, -1035.0, 227.0, 434.0, 42.31, 2.36, 0.0),
        (19.0, 386.0, -3971.0, 1422.0, -1063.0, 232.0, 441.0, 42.65, 2.36, 0.0),
    ]
)


def pullback(t):
    u = t - LAND
    a, b, c, d, e, f, lens, iris, roll = BOOM(u)
    eye = H + V((a, b, c))
    center = H + V((d, e, f))
    p = arrival(t)
    if u < -3.354:
        return clay.operate(t, p)
    focus = p.point(bee.EYE).lerp(p.position, 0.201 + 0.799 * smooth(0.27, 1.816, u))
    focus = focus.lerp(p.point(bee.BELLY), smooth(1.92, 2.86, u))
    focus = doorstep.observe(t, focus)
    focus = focus.lerp(H + V((1.6, -1.0, 9.2)), smooth(3.11, 3.972, u))
    focus = focus.lerp(center, smooth(4.0, 6.5, u))
    focus = focus.lerp(H + V((19.0, 6.0, 134.0)), smooth(5.49, 5.987, u) * (1.0 - smooth(6.87, 7.68, u)))
    if u < -2.91:
        e, a, edge_lens, f, s, r = clay.operate(t, p)
        w = smooth(-3.354, -2.91, u)
        return (
            e.lerp(eye, w),
            a.lerp(center, w),
            mix(edge_lens, lens, w),
            f.lerp(focus, w),
            mix(s, iris, w),
            mix(r, radians(roll), w),
        )
    return eye, center, lens, focus, iris, radians(roll)


def haven(take):
    garden.yard(take)
    garden.light(take)
    burrow.build(take)
    center = H + V((-22.0, -28.0, 7.0))
    optics.lamp("Nest | Skylight", center, (-0.48, -0.29, 0.791), (0.64, 0.787, 1.0), 42249, 49, 82, 0.57)
    optics.lamp("Nest | Last gold", center, (0.54, 0.59, 0.32), (1.0, 0.62, 0.246), 61200, 35, 93, 0.397)
    optics.lamp(
        "Nest | Dapple",
        H + V((0.0, -16.0, 7.0)),
        (1.0, -0.36, 0.61),
        (1.0, 0.731, 0.416),
        7990,
        18,
        59,
        0.51,
        False,
    )
    optics.lamp(
        "Nest | In her eyes",
        H + V((-12.0, -27.0, 5.0)),
        (0.47, -0.84, 0.23),
        (0.674, 0.793, 1.0),
        13936,
        28,
        49,
        0.19,
    )
    optics.glints(center, 0.526, (-0.117, 0.91, 0.282))
    optics.lamp(
        "Last marigold | Sun",
        H + V((19.0, 6.0, 134.0)),
        (0.476, 0.744, 0.49),
        (1.0, 0.684, 0.34),
        215981,
        43,
        118,
        0.57,
        False,
    )
    optics.lamp(
        "Last marigold | Sky",
        H + V((19.0, 6.0, 134.0)),
        (-0.43, -0.79, 0.75),
        (0.742, 0.871, 1.0),
        72680,
        82,
        114,
        0.795,
    )
    rain.curtain(take, center, 125, (-22, 54), amount=0.49, speed=106, tilt=-0.166)
    rain.air(take, center, extent=64, count=89, height=12, pivot=center, epoch=LAND)
    clay.storm(take, arrival)
    bee.worker(take, arrival, 1.38, walk, feel=doorstep.feeler(arrival, False))
    doorstep.doorway(arrival)
    camera(take, pullback)
