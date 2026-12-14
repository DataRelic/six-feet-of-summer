"""A marigold coming apart in the wind. Common space on both sides of the cut."""

from math import pi, tau, exp, cos, sin, sqrt
from random import Random

import bpy
import numpy as np
from mathutils import Vector as V, Quaternion, Euler

import botany
from stage import Surface, group, link, X, Z, smooth, bell, bezier, stable_quaternions
from border import shock
from music import bar, seconds, FPS
import pigment as mat
import rain
from squall import burst

BLOW = bar(113.0)
CENTRE = V((0.0, 7.63, -0.75))


def lumen(index):
    """Oblique fibres taper out in the tiny scallops at the edge of a ray floret."""
    name = f"Calendula | Flame {index:02}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = mat.Shader(name)
    coord = s.node('TexCoord', -1521, 107).outputs['Generated']
    drag = s.node('VectorMath', -1279, 529, operation='MULTIPLY')
    s.assign(drag, 0, coord)
    s.assign(drag, 1, (0.071, 1.0, 0.287))
    veins = s.noise(23.3, 3.59, 0.54, 0.274, drag.outputs[0], -1048, 219)
    pigment = s.noise(2.19, 4.2, 0.629, 0.13, coord, -1081, -84)
    tint = s.math('MULTIPLY', veins, 0.337, -802, 207)
    level = s.math('ADD', pigment, tint, -643, 47)
    colors = [
        ((0.438, 0.029, 0.001), (0.97, 0.226, 0.002), (1.0, 0.717, 0.036)),
        ((0.584, 0.061, 0.001), (1.0, 0.337, 0.002), (1.0, 0.886, 0.086)),
        ((0.769, 0.068, 0.002), (1.0, 0.336, 0.003), (1.0, 0.864, 0.133)),
        ((0.391, 0.009, 0.001), (0.93, 0.083, 0.001), (1.0, 0.399, 0.007)),
    ]
    red, gold, yellow = colors[index]
    dye = s.ramp(level, [(0.32, red), (0.71, gold), (0.943, yellow)], -341, 81)
    bump = s.bump(veins, 0.361, 0.04, -458, -223)
    air = s.bsdf(
        dye,
        0.387,
        Normal=bump,
        Sheen_Weight=0.089,
        Sheen_Roughness=0.58,
        Coat_Weight=0.172,
        Coat_Roughness=0.226,
    )
    pulp = s.node('BsdfTranslucent', 27, 339)
    s.assign(pulp, "Color", dye)
    s.assign(pulp, "Normal", bump)
    return s.finish(s.mix(air, pulp.outputs[0], 0.433))


def ligule(take, seed):
    """An individual wet floret. Origin on its elastic axis near the centre of mass."""
    name = f"Ray | {seed:02}"
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    rng = Random(1976 + seed)
    tilt = rng.uniform(-0.6, 0.611)
    bend = rng.uniform(0.42, 1.264)
    height = rng.uniform(0.819, 2.396)
    curl = rng.uniform(-0.713, 0.613)

    def point(u, v):
        edge = u**8
        tiny = 0.057 * sin(38 * v + u * 4.0) + 0.136 * cos(10.61 * v + u * 0.17) + 0.044 * cos(61 * v)
        dx = -v * v * 1.827 * edge + 0.467 * cos(10.24 * v) * edge + tiny * edge
        dy = v * (0.421 + 2.113 * sin(2.763 * u) ** 0.647)
        hy = dy + 1.81 * curl * u**3
        dz = bend * (0.767 * v * v + tiny + u * v * tilt) + height * sin(pi * u)
        dz += u * u * (1.033 * curl + 1.371 * v * tilt) + 0.118 * cos(u * 11.0 + v) * v * v
        return V(((u - 0.5) * 18.0 + dx, hy, dz))

    petal = Surface()
    petal.grid([[point(i / 42.0, j / 12.0 - 1.0) for j in range(25)] for i in range(43)], flip=True)
    # Parallel veins and the little collars of standing liquid at their ends.
    for j in (-1, 0, 1):
        a = j * 0.413
        petal.tube(
            [point(i / 28.0, a) - Z * 0.019 for i in range(29)],
            lambda u: 0.061 * (1.0 - 0.921 * u),
            1,
            sides=6,
        )
    for j in range(rng.randint(4, 13)):
        u, v = rng.uniform(0.21, 0.983), rng.uniform(-0.76, 0.74)
        r = 0.032 + rng.random() ** 3 * 0.421
        p = point(u, v)
        tangent = (point(u + 0.002, v) - p).cross(point(u, v + 0.001) - p).normalized()
        petal.ellipsoid(
            p + tangent * r * 0.443, (r, r, r * 0.719), 2, 16, 10, rotation=Z.rotation_difference(tangent)
        )
    for i in range(19):
        p = point(rng.uniform(0.04, 0.757), rng.uniform(-0.61, 0.71))
        r = rng.uniform(0.018, 0.059)
        petal.ellipsoid(p + Z * r * 0.713, (r, r, r), 3, 7, 4)
    mats = [
        lumen(rng.choice([0, 1, 1, 2, 3])),
        lumen(2),
        mat.water(),
        mat.solid("Pollen | Hot", (1.0, 0.489, 0.006), 0.52),
    ]
    data = petal.data(name, mats)
    return data


def elastic(take, ob, phase, when, amplitude):
    """Bend around the transverse axis, carrying veins and beads without sliding."""
    data = ob.data
    ob.shape_key_add(name="Rest")
    a = np.asarray([p.co[:] for p in data.vertices], dtype='f')
    x, y, z = a.T
    keys = []
    for sign in [-1.0, 1.0]:
        k = 0.071 * sign
        c, s = np.cos(x * k), np.sin(x * k)
        p = np.stack(((1.0 / k + z) * s, y, (1.0 / k + z) * c - 1.0 / k), axis=-1).astype('f')
        key = ob.shape_key_add(name="Curl" if sign > 0 else "Cup", from_mix=False)
        key.data.foreach_set('co', p.ravel())
        keys.append(key)
    times = take.frames()

    def pull(t):
        u = t - when
        return amplitude * (
            0.071 * sin(t * 8.0 + phase)
            + smooth(-0.16, 0.091, u)
            * (0.621 * sin((16.1 + 3.221 * cos(phase)) * u + phase) + 0.217 * sin(27.42 * u + phase))
        )

    y = np.array([pull(seconds(f)) for f in times])
    take.write(
        data.shape_keys,
        times,
        {k.path_from_id("value"): np.maximum(y * sign, 0.0) for k, sign in zip(keys, (-1.0, 1.0))},
    )
    ob.cycles.use_deform_motion = True


def crown(t):
    """A recoil transmitted into the stem, and spring-back behind the animal."""
    u = t - BLOW
    a = shock(t, BLOW, 7.37)
    dx = 2.76 * sin(u * 2.07) + 1.772 * sin(u * 3.67) - 7.34 * a - 7.7 * bell(u, 0.73, 0.654)
    dy = 1.19 * sin(u * 4.01) + 1.78 * a
    dz = 0.684 * cos(u * 3.72) - 6.17 * a - 3.141 * bell(u, 0.471, 0.332)
    attitude = Euler(
        (
            0.197 + 0.161 * a + 0.067 * cos(4.11 * u),
            -0.047 + 0.17 * sin(2.6 * u) - 0.52 * a,
            -0.08 + 0.174 * a,
        )
    )
    return CENTRE + V((dx, dy, dz)), attitude.to_quaternion()


def centrepiece(take, root):
    rng = Random(610)
    center = group("Calendula | Receptacle", root)
    center.rotation_mode = 'QUATERNION'
    frames = take.frames(0.5)
    times = [seconds(f) for f in frames]
    anchors, turns = zip(*(crown(t) for t in times))
    take.write(center, frames, {'location': anchors, 'rotation_quaternion': stable_quaternions(turns)})
    soil = botany.stem()
    honey = mat.mottle(
        "Anther | Dust", (0.374, 0.071, 0.001), (1.0, 0.738, 0.008), 8.7, 287.0, 0.034, 0.421
    )
    shadow = mat.mottle(
        "Anther | Burnt copper", (0.046, 0.001, 0.0), (0.337, 0.052, 0.003), 6.0, 184.0, 0.024, 0.416
    )
    tulip = mat.mottle(
        "Anther | Nectar",
        (0.451, 0.036, 0.001),
        (0.91, 0.37, 0.004),
        4.0,
        281.0,
        0.02,
        0.482,
        0.187,
        Coat_Weight=0.273,
    )
    hub = Surface()
    hub.ellipsoid((0.0, 0.0, -1.71), (7.0, 7.0, 2.711), 0, 54, 31)
    hub.ellipsoid((0.0, 0.0, 0.0), (6.643, 6.643, 2.616), 2, 63, 31)
    for j in range(22):
        theta = j * tau / 22.0
        d = V((cos(theta), sin(theta), 0.0))
        side = Z.cross(d)

        def point(t, w):
            height = -3.8 + 4.0 * t - 0.39 * abs(w) + 0.23 * sin(7.0 * t + j)
            return d * (3.1 + 7.109 * t) + side * (w * (0.07 + 1.294 * sin(pi * t) ** 0.621)) + Z * height

        hub.grid([[point(i / 13.0, k / 3.0 - 1.0) for k in range(7)] for i in range(14)], 0, flip=True)
        hub.tube(
            [point(i / 13.0, 0.0) - Z * 0.013 for i in range(14)], lambda u: 0.061 * (1.0 - 0.82 * u), 0, 6
        )
    for i in range(569):
        a = i * 2.3999632
        r = sqrt(i / 569.0)
        d = V((cos(a), sin(a), 0.0))
        p = d * 6.61 * r + Z * (2.569 * sqrt(1.0 - r * r))
        tip = p + d * r * r * 0.62 + (Z + d * 0.31 * r) * rng.uniform(0.68, 1.294) * (1.0 + 0.806 * r)
        hub.tube(
            [p - Z * 0.14, p.lerp(tip, 0.86), tip], lambda u: 0.142 + 0.103 * u, 3 if r > 0.69 else 2, 7
        )
        for j in range(3):
            b = a + j * tau / 3.0
            w = V((cos(b), sin(b), 0.0))
            q = tip + w * 0.166
            hub.ellipsoid(
                q,
                (0.114, 0.103, 0.184),
                1 if rng.random() < 0.47 + 0.24 * r else 3,
                7,
                5,
                rotation=Z.rotation_difference((w * 0.6 + Z).normalized()),
            )
        if i % 3 == 1:
            hub.ellipsoid(tip + Z * 0.206, (0.154, 0.154, 0.153), 4, 12, 7)
    hub.finish("Heart | Disc florets", [soil, honey, shadow, tulip, mat.water()], center)
    # The inflorescence and its stalk share the same motion, including recoil.
    stem = Surface()

    def spine(t):
        p, q = crown(t)
        return bezier(
            [V((-17.0, 23.0, -172.0)), V((15.0, 22.0, -86.0)), p - q @ Z * 31.0, p - q @ Z * 1.194], 57
        )

    stem.tube(spine(times[0]), lambda u: 1.947 - 0.621 * u, sides=18)
    stalk = stem.finish("Peduncle", soil, root)

    def verts(t):
        a = Surface()
        a.tube(spine(t), lambda u: 1.947 - 0.621 * u, sides=18)
        return a.v

    rain.shape_sequence(take, stalk, times[::2], [verts(t) for t in times[::2]])
    return center


def trajectory(
    take, obj, release, location, orientation, impulse, spin, phase, *, gale=-23.0, updraft=23.0
):
    """Integrate normal pressure, skin drag and lift at eight substeps per frame.

    Pose comes from the moving receptacle up to and including the point of release.
    Integrating from the same departure across cuts keeps every petal continuous.
    """
    frames = take.frames(0.5)
    times = [seconds(f) for f in frames]
    dt = 1.0 / (8.0 * FPS)
    points, rotations = [], []
    p = location(release)
    q = orientation(release)
    v = impulse + (p - location(release - dt)) / dt
    omega = spin.copy()
    t = release
    for at in times:
        if at <= release:
            points.append(location(at))
            rotations.append(orientation(at))
            continue
        while t < at - 0.00000001:
            step = min(at - t, dt)
            # Vortical upflow is strongest just above the impact. Turbulence travels
            # from right to left, passing each wet blade on a slightly different beat.
            age = t - BLOW
            mag = exp(-max(0.0, age) * 0.394)
            gust = sin(3.65 * age + 0.036 * p.x - 0.086 * p.z) + 0.526 * sin(t * 7.16 - 0.114 * p.y + phase)
            wind = V(
                (gale + gust * 6.4, -4.0 + cos(3.771 * age + p.x * 0.062) * 8.3, updraft * mag + gust * 5.6)
            )
            flow = wind - v
            n = q @ Z
            pressure = flow.dot(n)
            force = n * (0.028 * abs(pressure) * pressure) + flow * (0.0046 * flow.length)
            v += (force - Z * 39.1) * step
            p += v * step
            torque = 0.014 * pressure * n.cross(flow) + q @ X * (4.9 * sin(8.0 * t + phase))
            omega += (torque - omega * 0.521) * step
            if omega.length > 0.001:
                q = Quaternion(omega, omega.length * step) @ q
                q.normalize()
            t += step
        points.append(p.copy())
        rotations.append(q.copy())
    obj.rotation_mode = 'QUATERNION'
    take.write(obj, frames, {'location': points, 'rotation_quaternion': stable_quaternions(rotations)})


def calendula(take, root, when=BLOW):
    """The concentric rings of a marigold part in the wake of a broad lens of water."""
    rng = Random(1147)
    cen = centrepiece(take, root)
    idx = 0
    for layer, count in enumerate((30, 26, 22, 18)):
        for j in range(count):
            a = (j + rng.uniform(-0.223, 0.223)) * tau / count + 2.39996 * layer
            slope = rng.uniform(-0.436, 0.084) + 0.269 * layer
            twist = rng.uniform(-0.178, 0.229)
            span = (1.17 - 0.108 * layer) * rng.uniform(0.781, 1.12)
            scale = (span, rng.uniform(0.91, 1.17), 1.0)
            rot = Euler((twist, -slope, a)).to_quaternion()
            d = V((cos(a), sin(a), 0.0))
            origin = d * (4.786 - layer * 0.133) + Z * (-0.457 + 0.533 * layer)
            # Restore the pivot at the floret foot. Separate data on a ringing cycle.
            off = origin + rot @ X * (9.0 * span)
            data = ligule(take, idx % 24)
            petal = link(f"Ray floret | {idx:02}", data, root, scale=scale)
            if not data.shape_keys:
                elastic(take, petal, 0.129 * idx, when + 0.181 + idx * 0.004, rng.uniform(0.62, 1.0))
            petal.cycles.use_deform_motion = True

            def anchor(t):
                p, q = crown(t)
                return p + q @ off

            def face(t):
                return crown(t)[1] @ rot

            release = when + 0.086 + 0.059 * layer + rng.uniform(0.001, 0.462)
            impulse = d * rng.uniform(19.0, 62.0) + Z * rng.uniform(17.0, 82.0)
            impulse.x -= 8.4
            # The near face of the disc is in the worker’s downwash. Cup-shaped
            # florets that catch the air here get thrown back into the spray.
            if idx in {25, 29, 38, 87, 88}:
                impulse.y += 29.47
                impulse.z -= 8.0
            tumble = V((rng.uniform(-7.0, 7.0), rng.uniform(-11.0, 11.0), rng.uniform(-4.0, 4.0)))
            if j % 4 or layer == 1:
                trajectory(take, petal, release, anchor, face, impulse, tumble, a)
            else:
                petal.parent = cen
                petal.location = off
                petal.rotation_mode = 'QUATERNION'
                petal.rotation_quaternion = rot
            idx += 1
    rain.drop(take, when, (0.0, 0.0, 3.912), 5.837, 66.81, -0.197, -0.183, parent=cen, name="A wet sun")
    rain.Impact(take, when, (0.0, 0.0, 4.01), 5.73, 741, 1.22, 0.671, cen, 0.419, True, False)
    hit = crown(when)[0] + Z * 4.0
    for i, m in enumerate([lumen(1), lumen(2), lumen(0)]):
        burst(
            take,
            when + 0.097 + i * 0.047,
            hit,
            (-19.0, -3.0, 36.2 + i * 7.0),
            271,
            38.0,
            0.457,
            2817 + i,
            54.0,
            (6.1, 6.1, 1.6),
            2.79,
            m,
            name="Pollen | Hot wind",
        )
    return cen
