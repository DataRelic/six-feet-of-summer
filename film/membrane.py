"""Passive spanwise bend and torsion of the coupled forewing and hindwing.

All geometry, including the veins, shares the same deformation field. The flight
simulation samples that field at the point a drop hits and at the tip where
spray is shed. Blender receives ordinary signed relative shape keys.
"""

from math import cos, sin, pi
from random import Random

from mathutils import Vector as V
import numpy as np

from stage import clamp

SPAN = 10.55
KEYS = ('Inertial lag', 'Spanwise flex', 'Torsion', 'Arc length', 'Chord length')


def point(u, v, side, hind=False):
    """Resting surface. u is the fraction of the span, v starts at the costa."""
    swell = max(0.0001, sin(pi * u)) ** 0.49
    if hind:
        span = 6.39 * u
        chord = 1.845 * swell * (0.89 + 0.18 * u)
        lead = -0.13 - 1.46 * u - 0.18 * sin(pi * u)
    else:
        span = SPAN * u
        chord = 3.16 * swell * (0.54 + 0.68 * u)
        lead = 0.19 + 1.29 * sin(2.42 * u) - 0.35 * u - 0.72 * u**8
    twist = 0.39 * sin(u * pi) * sin(v * pi) + 0.22 * u * v - 0.41 * u**4
    return V((lead - chord * v, side * span, twist - 0.14 * hind))


def response(phase, power, stalled):
    """The shaft follows the change in direction a little sooner than the vane."""
    drive = power * (1.0 - stalled)
    lag = -0.934 * drive * sin(phase - 0.293) + 0.59 * stalled
    bend = 0.781 * drive * sin(phase - 0.942) - 0.976 * stalled
    torsion = 0.917 * drive * cos(phase - 0.574) - 0.502 * stalled
    # Second-order shortening terms keep the costa and chord from stretching.
    return lag, bend, torsion, lag**2 + bend**2, torsion**2


def inextensible_costa():
    """Integrate the tangential correction along the curved leading vein.

    In each mode the first-order change in squared arc length vanishes when
    the displacement derivative is normal to the original tangent. Sampling
    the costa here also accounts for the sharply descending outer tip.
    """
    u = np.linspace(0.0, 1.0, 1025)
    x = 0.19 + 1.29 * np.sin(2.42 * u) - 0.35 * u - 0.72 * u**8
    z = -0.41 * u**4
    axis = 0.623 * np.sin(pi * u) + 0.14 - 0.236 * u
    theta = 0.298 * u**1.46
    free = 1.014 * u**2.34
    dx, dz = np.diff(x), np.diff(z)
    shift = np.vstack(
        (dx * np.diff(free), dz * np.diff(free), dx * np.diff(z * theta) - dz * np.diff((x - axis) * theta))
    )
    integral = -np.cumsum(shift, axis=1) / (SPAN / (len(u) - 1))
    return np.pad(integral, ((0, 0), (1, 0))).T


COSTA = inextensible_costa()


def modes(position):
    x, y, z = position
    u = clamp(abs(y) / SPAN)
    # Both membranes use distance from the same radial vein. This keeps them
    # together at the row of hooks joining the wings during the power stroke.
    axis = 0.623 * sin(pi * u) + 0.14 - 0.236 * u
    lever = x - axis
    angle = 0.298 * u**1.46
    pitch = 2.34
    free = u**pitch
    shrink = pitch**2 * u ** (2 * pitch - 1) / (2 * SPAN * (2 * pitch - 1))
    k = u * (len(COSTA) - 1)
    j = min(int(k), len(COSTA) - 2)
    a, b, c = (COSTA[j] + (k - j) * (COSTA[j + 1] - COSTA[j])) * (1.0 if y > 0.0 else -1.0)
    return (
        V((1.014 * free, a, 0.0)),
        V((0.0, b, 1.014 * free)),
        V((z * angle, c, -lever * angle)),
        V((0.0, -shrink if y > 0.0 else shrink, 0.0)),
        V((-0.5 * angle**2 * lever, 0.0, -0.5 * angle**2 * z)),
    )


def flex(rest, weights):
    deformed = rest.copy()
    for shift, amount in zip(modes(rest), weights):
        deformed += shift * amount
    return deformed


def bake(take, obj, frames, coefficients):
    """Preserve the two local wing surfaces through every sampled reversal."""
    if not any(any(c) for c in coefficients):
        return
    rest = obj.shape_key_add(name="Unloaded")
    count = len(rest.data)
    points = np.empty(3 * count, dtype='f')
    rest.data.foreach_get("co", points)
    points = points.reshape(count, 3)
    offsets = np.array([modes(p) for p in points], dtype='f')
    controls = {}
    for index, name in enumerate(KEYS):
        key = obj.shape_key_add(name=name, from_mix=False)
        key.slider_min, key.slider_max = -1.0, 2.0
        key.data.foreach_set("co", (points + offsets[:, index, :]).ravel())
        controls[key.path_from_id("value")] = [weights[index] for weights in coefficients]
    take.write(obj.data.shape_keys, frames, controls)
    obj.cycles.use_deform_motion = True


def fringe(surface, side, hind):
    """Small hairs along the costa and pinpricks of moisture on the cuticle."""
    rng = Random(34 + side + 61 * hind)
    for i in range(86 if hind else 132):
        u = rng.uniform(0.064, 0.969)
        v = 0.977 if i % 3 else 0.031
        loc = point(u, v, side, hind)
        end = loc + V((-0.06 if v > 0.5 else 0.018, side * 0.053, 0.027)) * rng.uniform(0.49, 1.26)
        surface.tube([loc, end], lambda t: 0.0068 - 0.0057 * t, 2, 4, cap=False)
    for i in range(34 if hind else 52):
        u = rng.uniform(0.069, 0.916)
        v = rng.uniform(0.187, 0.901)
        pos = point(u, v, side, hind)
        r = 0.009 + 0.052 * rng.random() ** 3
        pos.z += 0.255 * r
        surface.ellipsoid(pos, (r, r * 1.18, r * 0.816), 3, 8, 5)
