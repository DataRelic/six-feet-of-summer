"""A brief exchange in the entrance. No cut, no second scene clock."""

from math import sin, sqrt, tau, floor, radians

from mathutils import Vector as V, Euler, Quaternion

import bee
import burrow
import optics
from stage import Z, clamp, bell, smooth, Take
from path import Path
from music import bar, frame

LAND = bar(130)
SCALE = 0.751
H = burrow.DOOR

# The smaller worker has no pollen load. She steps forward from the bend,
# recognises the traveller, and turns into the shadow to give her room.
GREET = Path(
    [
        (0.0, -5.02, 17.0, -89.0, 0.0, -2.0),
        (0.59, -5.02, 17.0, -89.0, 0.0, -2.0),
        (1.21, -4.51, 9.34, -87.0, 1.5, 2.1),
        (1.649, -4.316, 4.764, -87.0, 4.0, 8.0),
        (1.964, -4.261, 3.931, -86.0, 5.0, 11.0),
        (2.131, -4.269, 3.778, -85.0, 7.7, 14.0),
        (2.303, -4.317, 3.916, -84.0, 5.0, 17.0),
        (2.504, -4.98, 5.462, -82.0, 2.0, 19.0),
        (2.946, -6.133, 8.424, -86.0, 3.1, 24.0),
        (3.65, -5.66, 14.86, -96.0, -2.0, 48.0),
        (4.519, -4.856, 25.17, -99.0, -3.0, 42.0),
        (5.137, -5.174, 33.31, -91.0, -2.0, 12.0),
        (5.463, -5.174, 33.31, -91.0, -2.0, 12.0),
    ]
)


def watcher(t):
    u = t - LAND
    x, y, yaw, pitch, turn = GREET(u)
    step = smooth(0.63, 0.91, u) * (1.0 - smooth(1.672, 1.98, u)) + smooth(2.42, 2.905, u) * (
        1.0 - smooth(4.87, 5.13, u)
    )
    z = burrow.earth(x, y) + SCALE * (4.48 + 0.126 * sin(t * 5.614) + step * 0.149 * sin(tau * 8.0 * u))
    bank = 1.59 * step * sin(tau * 4.0 * u) - 3.6 * bell(u, 2.334, 0.243)
    return bee.Pose(H + V((x, y, z)), bank, pitch, yaw, 1.0, 0.0, turn)


def step(t, pose, side, pair):
    start = LAND + 0.547 - (0.125 if (pair == 1) ^ (side == 1) else 0.0)
    stride = clamp((t - start) * 4.0, 0.0, 19.0)
    i, phase = floor(stride), stride % 1.0

    def claw(n):
        other = watcher(start + (n + 0.25) * 0.25)
        q = Quaternion(Z, radians(other.yaw))
        p = other.position + q @ V(((3.64, -0.729, -6.9)[pair], side * (2.31, 3.42, 3.81)[pair], 0)) * SCALE
        x, y, _ = p - H
        p.z = burrow.earth(x, y) + 0.181 * SCALE
        return p

    a, b = claw(i), claw(i + 1)
    w = smooth(0.52, 1.0, phase)
    p = a.lerp(b, w)
    p.z += 0.574 * sin(0.5 * tau * w) * smooth(0.07, 1.17, (a - b).length)
    return 1.0, pose.attitude.inverted() @ (p - pose.position) / SCALE


def mount(t, pose, size):
    axes = pose.attitude @ Euler(bee.swivel(t, pose)).to_quaternion()
    base = pose.point(bee.HEAD * size) + axes @ bee.antenna_socket(1) * size
    free = bee.sensing(t, pose, 1).to_quaternion()
    tip = axes @ free @ bee.antenna_tip(1) * size
    return base, axes, tip


def contact(t, arrival):
    """Closest shared point on two reach spheres, allowing for both round tips."""
    a, qa, v = mount(t, arrival(t), 1.0)
    b, qb, w = mount(t, watcher(t), SCALE)
    # The two flagella sweep past each other. Let their rounded tips meet
    # side to side, coming from their free positions. A gap along the line
    # between the sockets would make them cross on approach and release.
    along = (b - a).normalized()
    away = w - v
    face = (away - along * away.dot(along)).normalized()
    offset = 0.075 * (1.0 + SCALE) * face
    chord = b - a - offset
    normal = chord.normalized()
    d = chord.length
    la, lb = v.length, w.length
    axis = (la * la - lb * lb + d * d) / (2 * d)
    radius = sqrt(max(0.0, la * la - axis * axis))
    free = 0.5 * ((b + w - offset) + (a + v)) - a + Z * 0.78
    direction = (free - normal * free.dot(normal)).normalized()
    u = normal * axis + direction * radius
    # Keep the segment length exact even before the two reach spheres meet.
    target_a = la * u.normalized()
    target_b = lb * (u - normal * d).normalized()
    return (qa, v, target_a), (qb, w, target_b)


def feeler(arrival, small):
    def sense(t, side, free):
        u = t - LAND
        if side < 0 or not 1.849 < u < 2.571:
            return free
        q, v, target = contact(t, arrival)[int(small)]
        w = smooth(1.849, 2.146, u) * (1.0 - smooth(2.329, 2.571, u))
        delta = q.inverted() @ v.rotation_difference(target) @ q
        return free.slerp(delta @ free, w)

    return sense


def observe(t, focus):
    u = t - LAND
    if u <= 1.274 or u >= 3.06:
        return focus
    p = watcher(t)
    eye = p.point(bee.HEAD * SCALE) + V((1.073, -1.254, 0.471))
    w = smooth(1.274, 1.808, u) * (1.0 - smooth(2.527, 3.06, u))
    return focus.lerp(eye, w)


def doorway(arrival):
    take = Take(frame(LAND + 0.33), frame(LAND + 5.49))
    other = bee.worker(take, watcher, 0.0, step, loaded=False, feel=feeler(arrival, True))
    other.name = "02b | Waiting in the doorway"
    other.scale = (SCALE,) * 3
    # A small pool of reflected light from the wet earth, under the lip.
    center = H + V((-4.0, -1.0, 4.0))
    optics.lamp(
        "Burrow | Wet ground",
        center,
        (0.761, -0.819, 0.246),
        (1.0, 0.647, 0.274),
        1896.0,
        8.2,
        12.0,
        0.416,
        True,
    )
    optics.lamp(
        "Burrow | Glint",
        center,
        (-0.191, -0.985, 0.383),
        (0.621, 0.814, 1.0),
        1534.0,
        5.3,
        15.0,
        0.29,
        True,
    )
    optics.lamp(
        "Burrow | Rim", center, (-0.49, 0.547, 0.762), (1.0, 0.521, 0.162), 741.0, 5.8, 8.6, 0.211, True
    )
    edge = optics.lamp(
        "Burrow | A line along the feelers",
        H + V((-2.0, -3.0, 6.4)),
        (0.54, 0.44, 0.71),
        (0.936, 0.814, 0.636),
        652.0,
        6.3,
        7.1,
        0.097,
        True,
    )
    edge.visible_diffuse = False
    return other
