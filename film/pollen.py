"""A fifteen-second, unbroken descent from the size of a bee to one mote of pollen."""

from math import sin, cos, pi, tau, exp, sqrt, radians
from random import Random

from mathutils import Vector as V, Quaternion

import bee
from border import Border
from flight import route, light, strike, downpour
from music import bar, contour
from path import phrase
import optics
import pigment as mat
import rain
from squall import burst, vortices
from stage import Surface, group, link, oval, camera, basis, bell, unit_vector, smooth, X, Y, Z, ORIGIN

RADIUS = 0.068
RELEASE = bar(41.168)
OFFSET = V((-0.143, -0.664, -0.139))


def exine():
    """Lacunae and a waxy, translucent outer wall."""
    s = mat.Shader("Pollen | Amber reticulum")
    xyz = s.node('TexCoord', -1612, 124).outputs['Object']
    cells = s.node('TexVoronoi', -1350, 320, feature='DISTANCE_TO_EDGE')
    s.assign(cells, 0, xyz)
    s.assign(cells, 'Scale', 19.23)
    s.assign(cells, 'Randomness', 0.77)
    coarse = s.noise(7.136, 3, 0.624, 0.13, xyz, -1330, -66)
    grain = s.noise(91.8, 3, 0.645, 0.36, xyz, -1330, -364)
    val = s.math("MULTIPLY", coarse, 0.26, -1078, -113)
    pores = s.math("ADD", val, cells.outputs['Distance'], -835, 317)
    colors = s.ramp(
        pores,
        [
            (0.034, (0.972, 0.68, 0.081)),
            (0.177, (0.946, 0.35, 0.006)),
            (0.242, (0.758, 0.153, 0.002)),
            (0.333, (0.274, 0.041, 0.001)),
            (0.497, (0.126, 0.007, 0.0001)),
        ],
        -548,
        427,
    )
    fine = s.math('MULTIPLY', grain, 0.172, -936, -323)
    pitted = s.math("SUBTRACT", fine, pores, -628, -168)
    n = s.bump(pitted, 0.54, 0.026)
    body = s.bsdf(
        colors, 0.342, Normal=n, Coat_Weight=0.22, Coat_Normal=n, Coat_Roughness=0.146, Sheen_Weight=0.177
    )
    glint = s.node('BsdfTranslucent', 41, -514)
    s.assign(glint, 0, colors)
    return s.finish(s.mix(body, glint.outputs[0], 0.272))


def echinate():
    """An irregular spiny aster-family grain with three germinal furrows."""
    rng = Random(1306)
    geo = Surface()
    pores = [V((cos(tau * j / 3), sin(tau * j / 3), 0.0)) for j in range(3)]

    def aperture(n):
        near = max(n.dot(p) for p in pores)
        a2 = max(0.0, 2 * (1.0 - near) - n.z * n.z * 0.85)
        return exp(-a2 * 28.33)

    def outer(n):
        x, y, z = n
        rough = 0.016 * cos(17.0 * x + 4.0 * y) * sin(14.0 * z + 7.0 * x) + 0.024 * sin(5.68 * x + 5.44 * y)
        return V((x * 1.026, y, z * 0.974)) * (1.0 + rough - 0.147 * aperture(n))

    geo.ellipsoid(ORIGIN, (1.0,) * 3, steps=248, rings=148, deform=lambda x, y, z: outer(V((x, y, z))))
    # Small meshes along each spine let the raking light travel up its taper.
    nspines = 136
    for j in range(nspines):
        z = (j + 0.5) * 2 / nspines - 1.0
        r, a = sqrt(1.0 - z * z), j * 2.3999632297
        n = (V((r * cos(a), r * sin(a), z)) + unit_vector(rng) * 0.037).normalized()
        if aperture(n) > 0.196:
            continue
        u, v = basis(n)
        side = rng.uniform(0.078, 0.123)
        tall = rng.uniform(0.145, 0.249)
        bend = unit_vector(rng) * 0.047

        def ring(t, angle):
            rad = side * ((1.0 - t) ** 3 * 0.89 + 0.476 * (1.0 - t) ** 0.63 + 0.018)
            normal = (n + rad * (u * cos(angle) + v * sin(angle))).normalized()
            return outer(normal) + n * (tall * t - 0.019 * cos(t * pi * 0.5)) + t * t * bend

        rows = [[ring((j / 15) ** 1.35, tau * k / 19) for k in range(19)] for j in range(16)]
        geo.grid(rows[:6], 0, loop=True)
        geo.grid(rows[5:], 1 if rng.random() < 0.81 else 2, loop=True)
        geo.ellipsoid(outer(n) + n * tall + bend, (0.0048,) * 3, 2, 9, 6)
    for i, p in enumerate(pores):
        side = Z.cross(p)
        for sign in (-1, 1):
            pts = []
            for j in range(35):
                q = 2.0 * j / 34 - 1.0
                x = 0.095 * sign * sqrt(1.0 - q * q)
                n = (p + Z * (q * 0.521) + side * x).normalized()
                pts.append(outer(n) + n * 0.032)
            geo.tube(pts, lambda k: 0.009 + 0.039 * sin(pi * k) ** 0.446, 3, 10)
        geo.ellipsoid(
            outer(p) + p * 0.029, (0.123, 0.078, 0.167), 3, 32, 21, rotation=Y.rotation_difference(p)
        )
    for i in range(2026):
        n = unit_vector(rng)
        r = rng.uniform(0.007, 0.023)
        geo.ellipsoid(outer(n), (r,) * 3, rng.choice([0, 1, 3]), 7, 4)
    for j in range(39):
        n = unit_vector(rng)
        r = rng.uniform(0.023, 0.096)
        geo.ellipsoid(
            outer(n) + n * (0.32 * r), (r, r, 0.824 * r), 4, 22, 14, rotation=Z.rotation_difference(n)
        )
    skin = [
        exine(),
        mat.mottle(
            "Pollen | Spines",
            (0.677, 0.188, 0.003),
            (0.98, 0.647, 0.045),
            9.0,
            288.0,
            0.052,
            0.324,
            0.39,
            Coat_Weight=0.218,
        ),
        mat.mottle(
            "Pollen | Tips", (0.912, 0.337, 0.022), (1.0, 0.79, 0.143), 18.0, 87.0, 0.013, 0.346, 0.51
        ),
        mat.mottle(
            "Pollen | Apertures",
            (0.178, 0.023, 0.001),
            (0.768, 0.141, 0.002),
            16.0,
            349.0,
            0.011,
            0.378,
            0.146,
            Coat_Weight=0.54,
        ),
        mat.water(),
    ]
    return geo.data("Calendula | One grain", skin)


def approach():
    # Tight, high turns nearly stop her in the middle of the first solo.
    return route(
        (38.0, -72.0, -5.0, -8.0, -29.0, 21.0, -12.0),
        (38.21, -64.0, -6.0, -11.61, 19.0, -8.0, 3.0),
        (38.49, -52.0, -3.0, -10.97, 42.0, 11.0, 21.0),
        (38.86, -37.0, 3.0, -7.22, 33.0, 19.0, 19.0),
        (39.36, -20.0, 6.83, -3.19, -38.0, 24.0, -11.0),
        (39.81, -7.0, 2.0, 1.44, -14.0, 18.0, -15.0),
        (40.0, -3.0, 1.03, 2.641, 6.0, 16.0, -6.0),
        (40.52, 1.0, 0.25, 2.86, 13.0, 9.0, -1.0, 0.126),
        (41.0, 3.0, 0.31, 3.2, 18.0, 12.0, 4.0, 0.203),
        (41.63, 6.0, 0.66, 4.47, 36.0, 19.0, 12.0, 0.391),
        (42.373, 10.0, 5.0, 9.0, 56.0, 24.0, 27.0),
        (43.025, 18.0, 13.0, 15.0, 42.0, 27.0, 41.0),
        (43.958, 29.0, 24.0, 22.0, 17.0, 26.0, 19.0),
        (44.323, 34.0, 26.0, 26.0, 28.0, 44.0, 36.0),
        (45.0, 39.0, 31.0, 32.0, -49.0, 9.0, 11.0),
        (45.52, 37.0, 24.0, 29.0, -26.0, 8.0, -32.0),
        (46.283, 27.0, 17.0, 22.0, -36.0, -19.0, -42.0),
        (47.173, 21.0, 11.0, 14.0, 26.0, -9.0, -26.0),
        (47.792, 24.0, 8.0, 10.0, 31.0, -16.0, -18.0),
        (48.11, 29.0, 4.0, 7.0, -31.0, -23.0, -22.0),
        (48.561, 39.0, 0.0, 6.0, -49.0, 1.0, -17.0),
        (48.992, 52.0, -4.0, 12.0, -11.0, 22.0, -6.0),
        (49.302, 62.0, -3.0, 9.0, 38.0, -14.0, 24.0),
        (49.742, 77.0, 5.0, 3.57, 47.0, -23.0, 28.0),
        (50.084, 88.0, 8.0, -1.0, -18.0, -22.0, -9.0),
        (50.594, 103.0, 0.0, -13.0, -38.0, -26.0, -18.0, 0.19),
        (51.0, 114.0, -3.0, -19.0, -4.0, -4.0, 2.0, 0.47),
        pitch_depth=1.088,
        updraft=0.17,
        gust=0.184,
        width=0.101,
        ripple=0.71,
    )


def passenger_path(fly):
    def attached(t):
        center, frame = bee.basket(t, fly(t))
        return center + frame @ OFFSET

    initial = attached(RELEASE)
    rate = (attached(RELEASE) - attached(RELEASE - 0.062)) / 0.062
    stream = phrase(
        (41.168, 0.0, 0.0, 0.0),
        (41.74, 0.046, -0.259, -0.081),
        (42.305, 0.119, -0.449, -0.163),
        (42.976, -0.64, -0.722, -0.23),
        (43.715, 0.126, -0.674, 0.247),
        (44.162, 1.817, -0.917, 0.42),
        (44.608, 5.518, -2.914, 1.29),
        (45.187, 7.17, -3.11, 0.481),
        (45.652, 9.14, -1.876, -0.472),
        (46.241, 11.06, -2.893, -1.29),
        (46.861, 14.81, -4.117, 0.19),
        (47.24, 19.25, -3.693, 1.12),
        (47.722, 27.2, -4.26, 0.33),
        (48.235, 32.08, -4.29, -1.64),
        (48.696, 35.0, -3.62, -3.02),
        (49.21, 39.06, -5.61, -5.86),
        (51.0, 43.0, -1.0, -13.0),
    )

    def grain(t):
        if t <= RELEASE:
            return attached(t)
        d = t - RELEASE
        drift = V(
            (0.031 * sin(t * 13.7), 0.081 * cos(t * 6.27), 0.148 * contour(t, 0.073) + 0.029 * sin(t * 8.7))
        )
        return (
            initial
            + rate * ((1.0 - exp(-2.178 * d)) / 2.178)
            + V(stream(t))
            + drift * smooth(0.0, 1.055, d)
        )

    return grain


def microscope(fly, grain):
    # Dolly with a long brake into the close-up. The lens passes from the basket to a grain on its outer edge.
    rail = phrase(
        # bar, distance, azimuth and elevation of camera, focal length, cant, lead, rise
        (38.0, 38.0, -18.0, -6.0, 39.0, -4.0, 0.092, -0.024),
        (38.291, 47.0, -4.0, 9.0, 40.0, -16.0, 0.115, -0.056),
        (38.862, 39.0, 17.0, 3.0, 37.0, -14.0, 0.077, 0.034),
        (39.469, 29.0, 18.0, -19.0, 39.0, 13.0, 0.041, 0.068),
        (39.929, 22.0, -7.0, -11.0, 39.0, 6.0, 0.037, 0.032),
        (40.268, 12.0, -29.0, -16.0, 40.0, 12.0, 0.091, 0.086),
        (40.681, 5.3, -23.0, -26.0, 41.0, 14.0, 0.047, -0.019),
        (41.113, 2.24, -9.0, -21.0, 43.0, 5.0, -0.072, 0.029),
        (41.533, 1.316, 6.0, -29.0, 43.0, -7.0, -0.096, -0.035),
        (42.078, 0.791, 32.0, -28.0, 44.0, -19.0, -0.014, -0.063),
        (42.567, 0.663, 61.0, -21.0, 43.0, -26.0, 0.093, 0.023),
        (42.89, 0.728, 68.0, -13.0, 43.0, -21.0, 0.137, 0.018),
        (43.613, 0.536, 63.0, 14.0, 42.0, -14.0, 0.034, -0.014),
        (44.0, 0.556, 58.0, 8.0, 40.0, -21.0, -0.092, -0.054),
        (44.478, 0.893, 43.0, -16.0, 40.0, -18.0, -0.141, 0.059),
        (45.028, 0.745, 14.0, -24.0, 39.0, 7.0, 0.033, -0.044),
        (45.756, 0.702, -8.0, -11.0, 41.0, 27.0, 0.126, 0.04),
        (46.279, 0.49, -27.0, -6.0, 41.0, 34.0, 0.02, 0.021),
        (46.856, 0.594, -33.0, -18.0, 43.0, 7.0, -0.064, -0.046),
        (47.236, 0.667, -27.0, -24.0, 45.0, -14.0, -0.106, 0.024),
        (47.667, 1.39, -16.0, -18.0, 48.0, -16.0, -0.101, 0.031),
        (48.0, 4.14, 5.0, -17.0, 49.0, -24.0, 0.066, 0.027),
        (48.273, 18.53, 29.0, -13.0, 43.0, -26.0, 0.073, 0.061),
        (48.528, 29.0, 36.0, -11.0, 42.0, -17.0, 0.063, 0.032),
        (48.945, 36.0, 24.0, -9.0, 40.0, -8.0, 0.059, 0.011),
        (49.31, 48.0, 11.0, 13.0, 37.0, 17.0, 0.109, -0.04),
        (49.848, 51.0, -8.0, 4.0, 38.0, 22.0, 0.134, -0.05),
        (50.736, 39.0, -28.0, -1.0, 39.0, -8.0, 0.117, -0.039),
        (51.0, 37.0, -16.0, 4.0, 42.0, -19.0, 0.092, -0.022),
    )

    def operate(t):
        p = fly(t)
        passenger = grain(t)
        d, yaw, elev, lens, roll, ax, az = rail(t)
        q = Quaternion(Z, radians(yaw)) @ Quaternion(X, radians(-elev))
        # Faster movement than one frame would blur out the entire micro-world.
        # The camera rides with the centre of mass, even during the slingshot.
        draw = smooth(bar(39.421), bar(40.484), t)
        return_to_bee = smooth(bar(48.034), bar(48.357), t)
        handover = draw * (1.0 - return_to_bee)
        subject = p.position.lerp(passenger, handover)
        eye = subject + q @ (-Y * d)
        aim = subject + q @ (V((ax, 0.0, az)) * d)
        focus = smooth(bar(39.766), bar(40.387), t) * (1.0 - smooth(bar(48.081), bar(48.29), t))
        detail = passenger + q @ (-Y * 0.056)
        # Hold the focus here through the first instant of separation.
        frame = p.point(bee.EYE).lerp(p.position, 0.066 + 0.256 * smooth(bar(48.728), bar(49.585), t))
        iris = max(14.41, lens / (0.094 * d)) + 3.48 * bell(t, bar(48.41), 0.29)
        return eye, aim, lens, frame.lerp(detail, focus), iris, radians(roll)

    return operate


def companions(take, grain):
    """Loosened fragments track the primary grain briefly, then scatter in the shear."""
    rng = Random(923)
    dust = group("Passenger | Dust tail")
    swarms = [Surface() for _ in range(7)]
    for i in range(386):
        r = 0.00168 + 0.01434 * rng.random() ** 2.7
        n = unit_vector(rng)
        p = n * rng.uniform(0.173, 1.568)
        swarms[i % len(swarms)].ellipsoid(p, (r, r, r * 0.913), rng.choice([0, 1, 1, 2, 3, 3, 4, 5]), 11, 7)
    colors = bee.grains() + [
        mat.radiance("Micro | Catchlight", (1.0, 0.47, 0.06), 3.186),
        mat.water(),
        mat.radiance("Micro | Cold glint", (0.53, 0.884, 1.0), 3.47),
    ]
    for i, swarm in enumerate(swarms):
        ob = swarm.finish("Satellites", colors, dust)
        vel = unit_vector(rng) * rng.uniform(0.163, 0.307)
        center = unit_vector(rng) * rng.uniform(0.063, 0.91)

        def evolve(t):
            age = t - RELEASE
            scale = 0.074 + 0.926 * smooth(0.188, 2.044, age)
            extent = scale * (1.0 + 0.118 * sin(1.13 * t + i))
            gust = V(
                (0.232 * cos(t * 2.135 + i), 0.08 * sin(t * 1.86 + i), 0.163 * sin(t * 2.611 + 2.162 * i))
            )
            return dict(
                location=grain(t) + center * extent + vel * max(0.0, age - 2.771) + gust * extent,
                rotation_euler=(i + 0.417 * age, 0.19 * age + 0.32 * cos(t + i), 0.31 * age + i),
                scale=(extent,) * 3,
            )

        take.animate(ob, evolve)
    # Free drops twist in and out of the plane of focus at different depths.
    for j in range(35):
        b = rng.uniform(42.37, 47.74)
        at = bar(b)
        a = grain(at)
        r = rng.uniform(0.023, 0.171)
        off = V((rng.uniform(-0.719, 0.592), rng.uniform(0.218, 1.346), rng.uniform(0.0, 0.337)))
        velocity = V((rng.uniform(-3.6, -0.196), rng.uniform(-1.432, 2.654), rng.uniform(-5.0, -0.476)))
        ob = oval("Micro | Flying water", a, (r, r, r * 1.14), mat.water(), dust, detail=32)

        def flyby(t):
            w = 1.0 - smooth(0.954, 1.739, abs(t - at))
            return dict(location=a + off + velocity * (t - at), scale=(w * r, w * r, w * r * 1.14))

        take.animate(ob, flyby)


def adhesive(take, fly, grain):
    """A trace of nectar draws into a fine thread and springs back in two halves."""
    honey = mat.solid(
        "Pollenkitt | Ochre",
        (0.967, 0.377, 0.037),
        0.115,
        IOR=1.446,
        Transmission_Weight=0.798,
        Coat_Weight=0.712,
    )
    times = [RELEASE + j / 48 for j in range(-12, 23)]
    for half in (-1, 1):

        def lace(t):
            pos, q = bee.basket(t, fly(t))
            base = pos + q @ (OFFSET + Y * 0.133 + X * 0.036)
            other = grain(t)
            a, end = (base, other) if half == 1 else (other, base)
            dt = t - RELEASE
            onset = smooth(-0.239, -0.135, dt)
            retract = smooth(0.162, 0.269, dt)
            stretch = min(1.0, 0.103 / max(0.04, (end - a).length))
            b = a.lerp(end, 0.514 * (1.0 - retract) * onset)
            m = Surface()
            pts = [
                a.lerp(b, j / 19.0) - Z * ((0.009 * onset) * (1.0 - retract) * sin(pi * 0.5 * j / 19))
                for j in range(20)
            ]

            def radius(u):
                rim = 0.018 + 0.042 * (1.0 - u) ** 2
                neck = 1.0 - 0.64 * smooth(0.031, 0.168, dt) * u
                return rim * stretch**0.46 * neck * onset * (1.0 - retract)

            m.tube(pts, radius, sides=16)
            return m

        meshes = list(map(lace, times))
        strand = meshes[0].finish("Pollenkitt | Last thread", honey)
        rain.shape_sequence(take, strand, times, [m.v for m in meshes])
        strand.cycles.use_deform_motion = True


def lodged(geo, p, radii, slot, frame):
    """Extra surface relief for the grains that share the lens's focal plane."""
    loc = frame @ p
    if loc.y > -0.086:
        return False
    if (loc - OFFSET).length < radii[0] + 0.047:
        return True
    geo.ellipsoid(p, radii, slot, 19, 12)
    rng = Random(int(100000 * p.z + 10000 * p.y))
    count = 59 if (loc - OFFSET).length < 0.72 else 21
    for j in range(count):
        angle = j * 2.3999632297
        z = 2.0 * (j + 0.5) / count - 1.0
        r = sqrt(1.0 - z * z)
        n = V((r * cos(angle), r * sin(angle), z))
        if (frame @ n).y > 0.39:
            continue
        pt = p + V([a * b for a, b in zip(n, radii)])
        side, up = basis(n)
        w = radii[0] * rng.uniform(0.098, 0.168)
        path = [
            [
                pt + n * w * h + (side * cos(a) + up * sin(a)) * (w * radius)
                for a in (0.0, 1.047, 2.094, 3.142, 4.189, 5.236)
            ]
            for h, radius in ((-0.17, 1.1), (0.54, 0.449), (1.37, 0.023))
        ]
        geo.grid(path, rng.choice((0, slot, slot, 2)), loop=True)
    return True


def passenger(take):
    fly = approach()
    grain = passenger_path(fly)
    light(
        (13.0, 0.0, 0.0),
        (0.282, 0.815, 0.347),
        gold=1.236,
        sky=0.458,
        fill=1.181,
        bright=1.047,
        silk=0.43,
        shutter=0.346,
    )
    optics.lamp(
        "Passenger | Fire",
        (14.0, 0.0, 0.0),
        (-0.853, 0.295, 0.347),
        (1.0, 0.567, 0.192),
        72149,
        14.0,
        76.0,
        0.164,
    )
    optics.lamp(
        "Passenger | Moon",
        (14.0, 0.0, 0.0),
        (-0.313, -0.691, -0.317),
        (0.412, 0.637, 1.0),
        24348,
        37.0,
        94.0,
        0.426,
    )
    strike(take, bar(48.164), (29.0, 0.0, 17.0), (-0.67, 0.68, 0.496), 0.627)
    optics.lamp(
        "Passenger | Filament",
        (3.0, -3.0, 0.0),
        (0.635, -0.528, 0.411),
        (1.0, 0.762, 0.401),
        14514,
        16.0,
        56.0,
        0.119,
    )
    bee.worker(take, fly, 1.213, close=lodged)
    camera(take, microscope(fly, grain))
    particle = link("Passenger | Calendula", echinate(), scale=(RADIUS,) * 3)

    def spin(t):
        age = max(0.0, t - RELEASE)
        w = age - 0.369 * (1.0 - exp(-age / 0.369))
        return dict(
            location=grain(t),
            rotation_euler=(
                -0.571 + 0.706 * w + 0.249 * sin(2.74 * w),
                -0.491 + 0.821 * w + 0.441 * sin(1.617 * w),
                0.9 - 1.061 * w - 0.263 * sin(2.074 * w),
            ),
        )

    take.animate(particle, spin)
    adhesive(take, fly, grain)
    companions(take, grain)
    bed = Border(take, 1406, 1.13)
    bed.thicket(324, 1.094, 1.061, floor=-64.0, clear=36.0, sunny=0.186, opening=(0.219, 0.196, -24.0))
    # Two opposed banks fill the field through the microscope's travelling arc.
    other = Border(take, 8407, 1.443, (-73.0, 0.0, 7.0))
    other.thicket(
        272.0,
        0.976,
        0.784,
        floor=-51.0,
        direction=pi / 2.0,
        clear=28.0,
        sunny=0.141,
        opening=(0.491, 0.216, -19.0),
    )
    for j, (x, y, z, r, depth, tilt) in enumerate(
        [
            (-72.0, 26.0, -11.0, 1.26, 0.609, 0.243),
            (-47.0, 1.0, -27.0, 1.137, 0.084, -0.196),
            (-25.0, 41.4, -9.0, 1.29, 0.518, 0.277),
            (6.0, 49.0, 26.0, 1.18, 1.091, 0.168),
            (57.0, 44.0, -19.0, 1.03, 1.216, -0.181),
            (93.0, 33.0, -37.0, 1.138, 0.81, 0.395),
            (131.0, 27.0, -29.0, 1.322, 0.781, -0.319),
        ]
    ):
        bed.sun(
            (x, y, z),
            tilt,
            depth,
            0.34 * j,
            r,
            2 if j == 1 else 1,
            0.017,
            hit=bar(38.89) if j == 1 else None,
            fall=0.36,
        )
    burst(
        take,
        bar(38.613),
        (-53.0, 0.0, -16.417),
        (-2.174, 1.031, 9.61),
        223,
        13.73,
        0.57,
        943,
        gravity=32.0,
        spread=(6.0, 4.1, 2.0),
        life=2.634,
        material=bee.grains()[2],
        name="Calendula | Shivering dust",
    )
    for j, (b, x, y, z, r, speed) in enumerate(
        [
            (38.42, -60.0, -18.0, -31.0, 3.49, 71.515),
            (39.47, -9.0, 21.0, -19.0, 4.137, 43.0),
            (40.89, -24.0, 14.0, -9.0, 3.269, 18.4),
            (43.119, -6.0, 8.0, -4.0, 1.516, 3.1),
            (45.19, 11.0, -4.69, -2.0, 2.377, 5.57),
            (46.93, 22.0, 3.46, -3.0, 1.571, 6.16),
            (47.676, 31.0, 14.0, -9.0, 2.36, 11.46),
            (48.52, 51.0, -18.0, -31.0, 3.161, 54.0),
            (49.16, 82.0, 24.0, -21.0, 5.289, 56.3),
            (50.13, 108.0, -21.0, -49.0, 4.068, 76.4),
        ]
    ):
        rain.drop(take, bar(b), (x, y, z), r, speed, -0.266, -0.041, squash=False)
    for j, (start, end) in enumerate([(37.738, 40.24), (47.051, 51.0)]):
        vortices(take, fly, 873 + j, count=361, size=0.866, from_time=bar(start), to_time=bar(end))
    downpour(take, (4.0, 0.0, 0.0), 269, 1.02, 43, (21, 114), -0.296, 112.0, 201, 89.0)
