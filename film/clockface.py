"""The dandelion clock. A whorl of silver lit from the far side of the garden."""

from math import sin, cos, exp, pi, tau, sqrt
from random import Random

import bpy
from mathutils import Vector as V, Euler, Quaternion

import botany
from border import wind, shock
from music import bar
import pigment as mat
from stage import Surface, group, link, oval, unit_vector, smooth, bell, Y, Z, ORIGIN, bezier


def thread():
    name = 'Pappus | Backlit flax'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = mat.Shader(name)
    soft = s.bsdf((0.684, 0.514, 0.352), 0.336, Sheen_Weight=0.478)
    fibre = s.node('BsdfTranslucent', 0, 414)
    s.assign(fibre, 0, (1.0, 0.938, 0.818))
    return s.finish(s.mix(soft, fibre.outputs[0], 0.679))


def parachute(index, wet=True):
    name = f'Taraxacum | Achene {index:02d}' + (' | Rain' if wet else '')
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    rng = Random(2613 + index)
    ripe = mat.mottle(
        "Pappus | Russet", (0.017, 0.003, 0.001), (0.519, 0.198, 0.021), 7.21, 216.0, 0.137, 0.46
    )
    ivory = mat.mottle(
        "Pappus | Beak", (0.093, 0.041, 0.008), (0.746, 0.527, 0.244), 13.0, 166.0, 0.039, 0.48, 0.181
    )
    seed = Surface()

    def bract(u, a):
        r = 0.041 + 0.373 * sin(u * pi) ** 0.66 * (1.0 + 0.193 * cos(8.0 * a + 0.497 * u))
        return V((cos(a) * r + 0.119 * sin(u * 5.27), sin(a) * r, 3.783 * u))

    seed.grid([[bract(i / 22, tau * k / 32) for k in range(32)] for i in range(23)], loop=True)
    for j in range(8):
        a = tau * j / 8.0
        for i in range(13):
            u = 0.413 + i * 0.0393
            tip = bract(u + 0.061, a) + V((cos(a), sin(a), 0.32)) * (0.079 + 0.141 * u)
            seed.tube([bract(u, a), tip], lambda t: 0.061 * (1.0 - 0.9 * t), 0, sides=4, cap=False)
    foot = bract(1.0, 0.0)
    here = V((rng.uniform(-0.47, 0.73), rng.uniform(-0.547, 0.394), rng.uniform(11.46, 13.013)))
    stalk = bezier([foot, (0.38, 0.11, 5.22), (-0.36, 0.14, 9.672), here], 29)
    seed.tube(stalk, lambda t: 0.043 + 0.092 * exp(-9.0 * t) + 0.037 * exp(-16.0 * (1.0 - t)), 1, sides=8)
    seed.ellipsoid(here, (0.213, 0.215, 0.167), 1, 12, 7)

    def tuft(a, span, curl, reach, tilt):
        side = V((cos(a), sin(a), 0.0))
        up = Z.cross(side)
        return [
            here
            + (
                side * (span * t)
                + up * t * curl * (1.0 - t) * 2.68
                + Z * (tilt * t + reach * (1.0 - exp(-3.84 * t)))
            )
            for t in (0, 0.127, 0.273, 0.458, 0.631, 0.8, 1.0)
        ]

    count = rng.randint(89, 113)
    tilt = rng.uniform(-0.22, 0.24)
    warp = rng.uniform(0.0, 0.68)
    for j in range(count):
        a = (j + rng.random() * 0.72) * tau / count
        span = rng.uniform(4.44, 6.667) + 0.397 * cos(5.248 * a)
        height = 1.323 + tilt + 0.286 * sin(a * 6.0) + warp * cos(a * 3.0) + rng.uniform(-0.491, 0.38)
        branch = tuft(
            a, span, rng.uniform(-0.413, 0.249), height, rng.uniform(-0.537, 1.16) + 0.546 * cos(a)
        )
        thick = rng.uniform(0.0114, 0.0236)
        seed.tube(branch, lambda t: thick * (1.024 - 0.614 * t), 2, sides=4, cap=False)
        for k in (2, 4, 5):
            if rng.random() < 0.507:
                t = rng.uniform(0.05, 0.87)
                p = branch[k].lerp(branch[k + 1], t)
                ray = (branch[k + 1] - branch[k]).normalized()
                seed.tube(
                    [p, p + ray * 0.142 + unit_vector(rng) * 0.123],
                    lambda u: 0.0086 * (1.0 - u),
                    2,
                    sides=3,
                    cap=False,
                )
        if wet and rng.random() < 0.218:
            q = branch[rng.randrange(2, 7)]
            r = 0.025 + 0.221 * rng.random() ** 2.84
            seed.ellipsoid(q - Z * 0.47 * r, (r, r, r * 1.126), 3, 12 if r > 0.079 else 7, 6)
    if wet:
        r = rng.uniform(0.126, 0.534)
        seed.ellipsoid(here - Z * r * 0.71, (r, r, r * 1.118), 3, 20, 12)
    return seed.data(name, [ripe, ivory, thread(), mat.water()])


def seedhead(take, parent, position, size, pick, seed, direction=(0.061, -0.37, 0.891), count=107):
    """Detach seeds in gusts, imparting the velocity of a moving receptacle."""
    rng = Random(seed)
    pivot = group("Clock | Receptacle", parent)
    aim = Z.rotation_difference(V(direction).normalized())
    light = mat.mottle(
        "Pappus | Heart", (0.083, 0.027, 0.013), (0.633, 0.449, 0.226), 8.0, 149.0, 0.163, 0.51, 0.15
    )
    oval("Clock | Empty sockets", ORIGIN, (4.93, 4.91, 4.66), light, pivot, detail=49)
    structure = Surface()
    foot = V(position) - V((18.0, 9.0, 117.0)) * size

    def drift(t):
        shift = 0.0
        for attack in pick:
            shift += shock(t, attack, 5.42)
        lean = -0.286 * shift + 0.117 * wind(t + seed)
        return Euler((0.053 * sin(t * 4.26 + seed), lean, -0.039 * sin(t * 1.123 + seed)))

    def center(t):
        return foot + (drift(t).to_matrix() @ (V(position) - foot))

    def axis(t):
        return drift(t).to_quaternion() @ aim

    pivot.rotation_mode = 'QUATERNION'
    pivot.scale = (size,) * 3
    take.animate(pivot, lambda t: dict(location=center(t), rotation_quaternion=axis(t)))
    base = -V((18.0, 9.0, 117.0))
    support = group("Clock | Bend", parent, foot)
    support.scale = (size,) * 3
    take.animate(support, lambda t: dict(rotation_euler=drift(t)))
    structure.tube(
        bezier([ORIGIN, (16.0, 1.0, 42.0), (7.0, 19.0, 88.0), -base], 24),
        lambda u: 0.962 + 0.44 * (1.0 - u) + 0.63 * u**9,
        sides=14,
    )
    structure.finish("Hollow stem", botany.stem(), support)
    calyx = Surface()
    for j in range(30):
        a = tau * j / 30.0
        side = V((cos(a), sin(a), 0.0))
        v = Z.cross(side)
        length = rng.uniform(4.0, 9.7)
        calyx.grid(
            [
                [
                    side * (1.1 + 3.016 * sin(t * 1.75))
                    + v * u * (0.76 - 0.66 * t * t)
                    - Z * (2.411 + length * t + 0.089 * abs(u))
                    for u in (-1.0, 0.0, 1.0)
                ]
                for t in (0.0, 0.087, 0.22, 0.38, 0.617, 0.81, 1.0)
            ],
            j % 2,
        )
    for i in range(count):
        a = i * 2.3999632
        z = 1.0 - 1.64 * (i + 0.5) / count
        r = sqrt(1.0 - z * z)
        d = (V((cos(a) * r, sin(a) * r, z)) + unit_vector(rng) * 0.044).normalized()
        anchor = d * 4.337
        q = Z.rotation_difference(d) @ Quaternion(Z, rng.random() * tau)
        calyx.ellipsoid(anchor * 1.044, (0.406, 0.406, 0.817), 2, 9, 6, rotation=q)
        if rng.random() < 0.237:
            continue
        data = parachute(rng.randrange(7), i % 3 != 0)
        scale = rng.uniform(0.897, 1.127)
        if not pick or rng.random() < 0.401:
            link("Clock | Attached", data, pivot, anchor, q, (scale,) * 3)
            continue
        onset = rng.choice(pick) + rng.gauss(0.0, 0.123)
        ob = link("Clock | Free", data, parent, rotation=q, scale=(scale * size,) * 3)
        start = center(onset) + axis(onset) @ (anchor * size)
        base_angle = axis(onset) @ q
        pitch = rng.uniform(-0.806, 0.756)
        speed = rng.uniform(8.64, 28.6)
        inherited = (center(onset + 0.016) - center(onset - 0.016)) / 0.032
        force = V((-speed, rng.uniform(-6.0, 7.0), rng.uniform(3.1, 14.532)))
        turning = rng.uniform(1.12, 3.421)
        phase = rng.random() * tau
        want = Euler((pitch, -0.68, phase)).to_quaternion()

        def motion(t):
            if t < onset:
                return dict(location=center(t) + axis(t) @ (anchor * size), rotation_quaternion=axis(t) @ q)
            dt = t - onset
            tail = 1.0 - exp(-3.713 * dt)
            push = 0.269 * tail
            eddy = V(
                (sin(dt * 2.126 + phase), 1.32 * cos(dt * 2.714 + phase), 0.91 * sin(dt * 2.43 + phase))
            )
            shift = start + force * (dt - push) + (inherited + base_angle @ (Z * 18.0)) * push
            shift += eddy * tail * 1.33 - Z * (1.396 * dt * dt)
            orient = base_angle.slerp(want, smooth(0.0, 1.264, dt))
            orient = (
                Quaternion(Y, 0.438 * sin(4.29 * dt + phase) * tail) @ orient @ Quaternion(Z, dt * turning)
            )
            return dict(location=shift, rotation_quaternion=orient)

        take.animate(ob, motion, step=1)
    calyx.finish("Clock | Sepals", [botany.stem(), botany.leaves()[2], light], pivot)


def drift(take, parent, point, at, scale, speed, seed):
    rng = Random(seed)
    ob = link(
        "A traveller in the opposite direction",
        parachute(seed % 7),
        parent,
        point,
        Quaternion(),
        (scale,) * 3,
    )
    sway = rng.uniform(0.66, 2.42)
    offset = rng.uniform(0.0, tau)
    tilt = rng.uniform(-0.517, 0.536)

    def motion(t):
        dt = t - at
        angle = offset + dt * 0.731
        wobble = V((0.716 * sin(2.133 * t + offset), 1.836 * cos(t * 1.716 + offset), 0.0))
        rise = V((0.0, 0.0, 3.7 * sin(2.34 * dt + offset) + 3.1 * wind(t + offset)))
        q = Euler(
            (
                tilt + 0.437 * sin(2.731 * dt + offset),
                -0.793 + 0.736 * sin(angle) + 0.263 * wind(t + offset),
                dt * sway,
            )
        ).to_quaternion()
        return dict(location=V(point) + V(speed) * dt + wobble + rise, rotation_quaternion=q)

    take.animate(ob, motion)


def lanterns(take):
    """A broken dandelion clock. The returning upper G catches the open sun."""
    import bee
    import optics
    import rain
    from flight import route, rider, light
    from stage import camera
    from border import Border
    from squall import vortices

    fly = route(
        (74.0, -57.0, -3.34, -9.0, -17.0, -16.0, -17.0),
        (74.241, -49.0, -7.12, -12.0, -21.0, 1.0, -14.0),
        (74.726, -37.0, -11.0, -10.4, -11.0, 21.0, -3.0),
        (75.13, -29.0, -10.0, -6.51, 24.0, 22.0, 13.0),
        (75.74, -18.0, -7.22, -4.77, 26.0, 8.0, 14.0),
        (76.127, -12.0, -6.0, -2.0, 4.0, 26.0, 3.0),
        (76.622, -5.0, -7.0, 0.796, -19.0, 21.0, -7.0),
        (77.09, 1.0, -9.0, 0.34, -12.0, 4.0, -6.0),
        (77.512, 6.0, -9.0, -1.781, 19.0, -11.0, 13.0),
        (77.923, 12.0, -6.0, -1.337, 24.0, 17.0, 22.0),
        (78.356, 21.0, -2.0, 1.98, 16.0, 17.0, 8.0),
        (78.723, 31.0, -2.0, 6.139, -23.0, 21.0, -9.0),
        (79.0, 39.0, -4.0, 9.781, -28.0, 24.0, -17.0),
        pitch_depth=0.914,
        gust=0.23,
        updraft=0.214,
        ripple=0.769,
    )

    def focus(t, p):
        eye = p.point(bee.EYE).lerp(p.position, 0.31)
        w = 0.893 * bell(t, bar(75.061), 0.223)
        return eye.lerp(V((-19.0, 8.33, 1.64)), w)

    operate = rider(
        fly,
        (74.0, -7.0, -39.0, 11.0, 4.0, -1.0, -3.0, 38.0, 13.0, 9.0),
        (74.39, -11.11, -46.0, -0.76, 6.14, 1.0, 2.0, 36.0, 13.0, 1.77),
        (74.861, -19.0, -62.0, -3.89, 11.0, 4.0, 6.22, 33.0, 14.0, -11.0),
        (75.332, -23.0, -71.0, -14.0, 12.61, 7.0, 7.3, 33.47, 15.0, -18.2),
        (76.0, -27.0, -64.0, -13.0, 10.0, 4.0, 6.74, 37.16, 12.0, -14.51),
        (76.673, -19.0, -53.4, -9.0, 6.0, 2.0, 3.187, 39.48, 11.0, -7.43),
        (77.156, -11.0, -44.0, -4.0, 4.0, 1.0, 1.107, 41.0, 11.0, -2.63),
        (77.699, 2.0, -34.0, -0.44, 3.0, 1.0, -0.19, 43.0, 13.0, 6.19),
        (78.277, 12.0, -33.0, 0.6, 3.13, 0.0, 0.147, 43.0, 11.0, 8.251),
        (78.683, 18.0, -39.0, 3.0, 4.123, 0.0, 1.0, 37.0, 14.0, 3.716),
        (79.0, 11.0, -51.0, 6.0, 7.14, 0.0, 2.0, 34.0, 16.0, -6.87),
        follow=0.977,
        lead=0.34,
        shoulder=0.047,
        focus=focus,
    )
    light(
        (0.0, 0.0, 0.0),
        (0.236, 0.93, 0.207),
        gold=1.734,
        sky=0.201,
        fill=0.713,
        bright=0.831,
        silk=0.271,
        shutter=0.384,
    )
    optics.lamp(
        "Clock | Honey",
        (0.0, 0.0, 6.0),
        (-0.317, 0.89, 0.124),
        (1.0, 0.486, 0.136),
        138127,
        39.0,
        96.0,
        0.741,
    )
    optics.lamp(
        "Clock | Azure",
        (2.0, 0.0, 2.0),
        (-0.61, -0.67, 0.38),
        (0.361, 0.611, 1.0),
        76324,
        46.0,
        97.0,
        0.178,
    )
    camera(take, operate)
    bee.worker(take, fly, 1.191)
    bed = Border(take, 76931, 0.836)
    bed.thicket(257.0, 0.864, 1.236, floor=-43.0, clear=49.0, opening=(0.224, 0.214, -91.0))
    seedhead(
        take, bed.root, (-14.0, 31.7, -0.62), 1.143, (bar(74.431), bar(75.046), bar(76.08)), 831, count=123
    )
    seedhead(take, bed.root, (57.0, 39.0, 4.8), 0.96, (bar(76.221), bar(77.019), bar(78.0)), 623, count=111)
    seedhead(take, bed.root, (-74.0, 41.0, 28.1), 0.981, (), 137, count=96)
    # Single wet parachutes crossing this plane, with a second flock deep in the shade.
    rng = Random(951)
    for i in range(46):
        at = rng.uniform(bar(73.64), bar(79.372))
        pos = fly(at).position
        y = rng.uniform(18.0, 81.0) if i % 4 else rng.uniform(-36.0, -17.0)
        z = rng.uniform(-32.0, 22.0)
        speed = rng.uniform(-17.0, -6.61)
        drift(
            take,
            bed.root,
            (pos.x + rng.uniform(-31.0, 39.0), y, z),
            at,
            rng.uniform(0.691, 1.13),
            (speed, -0.633, rng.uniform(-4.0, 5.14)),
            i + 511,
        )
    for j, (b, x, y, z, r) in enumerate(
        [
            (74.387, -33.0, -24.0, -28.0, 4.681),
            (75.476, -38.0, 8.0, -26.0, 4.916),
            (77.147, 9.0, 16.0, -16.0, 2.314),
            (78.593, 57.0, -17.0, -26.0, 4.063),
        ]
    ):
        rain.drop(take, bar(b), (x, y, z), r, 41.621, -0.182, -0.03, squash=False)
    vortices(take, fly, 249, 348, 0.843)
    rain.air(take, (0.0, 0.0, 4.0), 78.0, 3364, count=1167, size=1.34)
    rain.curtain(take, (0.0, 0.0, 37.0), 211.0, (38, 158), 556, 0.764, 92.0, -0.474, -87.0, 64.0)
    optics.mist((0.0, 17.0, 0.0), (116.0, 76.0, 71.0), 0.000351, 0.436)


def torn(take):
    """On the second descending figure a bead slaps the near forewing flat."""
    from dataclasses import replace
    from flight import route, rider, light, downpour
    from stage import camera
    from border import Border
    from squall import vortices, burst
    import bee
    import rain
    import optics

    at = bar(80.313)
    track = route(
        (79.0, -48.0, -4.0, -7.0, -28.0, 24.0, -17.0),
        (79.319, -38.0, -6.0, -1.41, -8.0, 25.0, -4.0),
        (79.719, -26.0, -3.0, 7.12, 17.0, 29.0, 13.0),
        (80.0, -18.0, -0.171, 11.62, 6.0, 24.0, 7.0),
        (80.241, -12.0, 0.273, 10.77, -8.0, 4.0, -6.0),
        (80.423, -8.0, -0.16, 7.86, 51.0, -29.0, -11.0, 0.207),
        (80.656, -3.0, -2.0, 0.91, 91.0, -46.0, -18.0, 0.613),
        (80.969, 7.0, -4.0, -8.82, 46.0, -23.0, -5.0, 0.341),
        (81.277, 16.0, -2.0, -6.72, -26.0, 27.0, 16.0),
        (81.728, 27.0, 4.0, 2.36, -7.0, 32.0, 23.0),
        (82.0, 35.0, 6.0, 8.81, 27.0, 22.0, 4.0),
        (82.24, 43.0, 4.0, 8.17, -31.0, -9.0, -13.0),
        (82.5, 50.0, 0.0, 5.06, -12.0, -6.0, -7.0),
        pitch_depth=2.267,
        width=0.091,
        updraft=0.19,
        gust=0.247,
    )

    def fly(t):
        u = t - at
        stall = smooth(0.0, 0.079, u) * (1.0 - smooth(0.198, 0.507, u))
        return replace(track(t), right_stall=stall)

    def point(t):
        p = fly(t)
        # The exact point at the intersection of the 46th rib and mid-chord.
        return bee.wing_point(t, -1, p, 46 / 60, 0.5)

    a = point(at)

    def behind(t, p):
        weight = 0.961 * bell(t, at - 0.036, 0.127)
        return p.point(bee.EYE).lerp(p.position, 0.163).lerp(a, weight)

    operate = rider(
        fly,
        (79.0, 13.0, -52.0, 8.0, 5.21, 0.0, 2.0, 36.0, 16.0, -8.0),
        (79.384, 22.0, -41.0, 14.0, 4.421, 0.0, 3.0, 42.0, 14.0, -2.38),
        (79.85, 26.0, -24.0, 16.0, 2.0, -1.0, 2.0, 44.0, 14.0, 13.7),
        (80.194, 27.0, -18.0, 11.0, 2.0, -2.8, 1.0, 41.0, 13.0, 9.11),
        (80.371, 28.0, -17.0, 9.0, 2.0, -3.0, 0.471, 38.0, 16.0, 0.0),
        (80.67, 36.0, -11.0, -7.0, 3.0, -1.14, -1.0, 39.0, 14.0, -24.77),
        (81.0, 43.0, 1.0, -17.0, 0.517, 1.0, -1.76, 42.367, 16.0, -33.137),
        (81.383, 49.0, 16.0, -11.0, 2.0, 2.0, 1.56, 41.0, 17.0, -12.218),
        (81.754, 44.0, 1.0, 4.0, 2.0, 1.0, 3.0, 41.0, 16.2, 13.31),
        (82.0, 38.0, -19.0, 9.0, 3.0, 1.0, 0.381, 38.0, 16.0, 16.91),
        (82.5, 27.0, -49.0, 14.0, 5.89, 0.0, -0.41, 39.0, 14.6, 4.73),
        follow=1.0,
        lead=0.191,
        shoulder=0.129,
        focus=behind,
        shake=lambda t: 0.861 * shock(t, at + 0.026, 17.6),
    )
    camera(take, operate)
    collision = take.at(at)
    bee.worker(collision, fly, 1.387)
    light(
        (2.0, 0.0, 0.0),
        (0.339, 0.935, 0.21),
        gold=1.386,
        fill=1.127,
        sky=0.429,
        bright=1.109,
        silk=0.573,
        shutter=0.309,
    )
    optics.lamp(
        "Width of a wing",
        (-7.0, 0.0, 9.0),
        (-0.913, 0.27, 0.157),
        (1.0, 0.698, 0.35),
        138313,
        51.0,
        96.0,
        0.101,
    )
    bed = Border(take, 3254, 1.49)
    bed.thicket(243.0, 0.747, 0.97, floor=-57.0, clear=48.0, opening=(0.41, 0.18, -42.0))
    left = Border(take, 432, 1.229, (-103.0, 0.0, 13.0))
    left.thicket(
        229.0, 0.72, 0.81, floor=-51.0, clear=23.0, direction=pi / 2.0, opening=(0.13, 0.211, -43.0)
    )
    for i in range(17):
        x = bed.rng.uniform(-71.0, 77.0)
        bed.leaf(
            (x, bed.rng.uniform(-14.0, 48.0), bed.rng.uniform(-63.0, -29.0)),
            (0.016, bed.rng.uniform(-0.38, 0.44), 0.339 * i),
            69.0,
            43.0,
            seed=i % 3,
        )
    for i in range(12):
        drift(
            take,
            bed.root,
            (-24.0 + 12.0 * cos(i), 25.0 + 7.0 * sin(i), i * 4.1 - 23.0),
            bar(79.6),
            1.167,
            (-22.0, 0.12, 4.726),
            i + 127,
        )
    # Reproduce the precise moving strike point, then transfer momentum into a sheaf of water.
    rain.drop(collision, at, a, 1.886, 52.3, -0.227, -0.087, True, name="Weight of water")
    burst(
        take,
        at,
        a,
        (-12.0, -21.146, 7.33),
        237,
        24.0,
        0.736,
        728,
        83.31,
        (0.736, 1.19, 0.24),
        1.368,
        mat.spindrift(),
    )
    burst(
        take,
        at + 0.044,
        a,
        (-6.44, -9.0, -23.0),
        124,
        16.0,
        1.087,
        721,
        71.54,
        (0.891, 1.29, 0.54),
        1.31,
        mat.water(),
    )
    for j, (b, x, y, z, r) in enumerate(
        [
            (79.531, -32.0, 19.0, -31.0, 4.61),
            (80.391, -17.0, 18.0, -32.0, 4.138),
            (81.142, 27.0, -17.0, -29.0, 3.648),
            (81.698, 17.0, 23.0, -34.0, 4.99),
            (82.167, 56.0, 19.0, -23.0, 4.17),
        ]
    ):
        rain.drop(take, bar(b), (x, y, z), r, 47.4, -0.349, -0.03, squash=False)
    vortices(take, fly, 361, count=627, size=1.113)
    downpour(take, (0.0, 0.0, 0.0), 196.0, 1.481, 417, (-41.0, 96.0), -0.438, 131.0, 364, 79.0)
