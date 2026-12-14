"""Ballistic drops, capillary spray and the time-expanded impact on the dock leaf."""

from math import sin, cos, pi, tau, exp
from random import Random

import numpy as np
from mathutils import Vector as V, Euler

import pigment as mat
from stage import X, Z, ORIGIN, Surface, group, oval, basis, bell, clamp, smooth
from music import seconds, FPS
from border import wind


def shape_sequence(take, ob, times, surfaces):
    """Identical topology at each keyed instant. Linear in-between geometry."""
    ob.shape_key_add(name="Rest")
    keys = []
    for idx, points in enumerate(surfaces[1:], 1):
        key = ob.shape_key_add(name=f"{idx:02} | {times[idx]:.3f} s", from_mix=False)
        values = np.asarray(points, dtype=np.float32)
        if values.shape != (len(key.data), 3):
            raise ValueError(f'{ob.name} changes topology')
        key.data.foreach_set('co', values.ravel())
        keys.append(key)
    frames = np.array(times) * FPS + 1
    data = ob.data.shape_keys
    take.write(
        data,
        frames,
        {
            key.path_from_id("value"): [float(i == j + 1) for i in range(len(frames))]
            for j, key in enumerate(keys)
        },
    )


def drop(
    take,
    impact,
    center,
    radius,
    speed,
    wind_x=-0.28,
    wind_y=0.0,
    squash=True,
    name="Incoming",
    parent=None,
    precession=1.0,
    pin=None,
):
    """The last part of a fall. The lower meniscus flattens at contact."""
    center = V(center)
    if radius > 1.2 or pin:
        shell = Surface()

        def form(x, y, z):
            widest = 1.0 - 0.063 * z
            return (x * widest, y * widest, z * (1.0 - 0.088 * max(0, -z) ** 3))

        shell.ellipsoid(ORIGIN, (1.0,) * 3, steps=112 if pin else 80, rings=78 if pin else 48, deform=form)
        ob = shell.finish(name, mat.water(), parent)
    else:
        ob = oval(name, center, (radius,) * 3, mat.water(), parent, detail=22)

    def fall(t):
        dt = t - impact
        fall = dt if not squash else min(dt, 0.0)
        wave = dt if not pin else max(dt, pin[1] - 0.44)
        puff = sin(wave * 18.3 + radius * 3) * 0.069 * precession
        if pin:
            # The centre begins at rest. Integrate a linear velocity ramp until
            # it reaches the ballistic part of the same trajectory.
            _, rest, leave = pin
            if dt < rest + 0.39:
                fall = rest + max(0.0, dt - rest + 0.39) ** 2 / 1.56
            puff *= 0.096 + 0.904 * smooth(leave, leave + 0.244, dt)
        press = smooth(0, 0.105, dt) if squash else 0.0
        size = radius * max(0.00002, 1 - smooth(0.119, 0.202, dt)) if squash else radius
        h = size * (1.0 + puff) * (1.0 - 0.963 * press)
        turn = t if not pin else impact + wave
        lateral = 1.0 + 0.023 * cos(13 * turn)
        girth = ((1.0 + puff) * lateral) ** -0.5 if pin else 1.0 - 0.46 * puff
        spread = size * girth * (1.0 + 0.317 * press)
        pos = center + V((wind_x, wind_y, -1)) * speed * fall + Z * (h * 0.926)
        return dict(
            location=pos,
            scale=(spread, spread * lateral, h),
            rotation_euler=(wind_y * 0.31, -wind_x * 0.63 * (1.0 - press) + 0.061 * sin(turn * 7), 0.0),
        )

    take.animate(ob, fall)
    if pin:
        tether(take, impact, ob, pin, fall, parent)
    return ob


def tether(take, impact, ob, pin, path, parent):
    """Hold the upper pole on a vein and let the capillary neck recoil.

    Stretch the upper hemisphere by z + a*z^5. Contract the cross-sectional
    area by the inverse derivative to preserve the volume of each thin slice.
    A thin trailing filament sheds three satellites when the neck breaks.
    """
    fixed, rest, leave = pin
    points = np.empty(len(ob.data.vertices) * 3, dtype='f')
    ob.data.vertices.foreach_get('co', points)
    shape = points.reshape(-1, 3)
    head = np.maximum(0.0, shape[:, 2])

    def offset(dt):
        pose = path(impact + dt)
        delta = Euler(pose['rotation_euler']).to_quaternion().inverted() @ (fixed - pose['location'])
        return V(tuple(x / a for x, a in zip(delta, pose['scale']))) - Z

    out = offset(leave)
    durations = np.arange(rest - 0.44, leave + 0.641, 1.0 / 48.0)

    def form(dt):
        if dt <= leave:
            x, y, a = offset(dt)
        else:
            u = dt - leave
            decay = 1.0 - smooth(0.0, 0.204, u)
            x, y, a = out * decay
            a += -0.141 * sin((u - 0.141) * 28.0) * bell(u, 0.238, 0.112) * smooth(0.06, 0.13, u)
        s = shape.copy()
        s[:, :2] /= np.sqrt(1.0 + 5.0 * a * head**4)[:, None]
        s += (head**5)[:, None] * np.array([x, y, a])
        return s

    base = np.concatenate(([seconds(take.start - 1)], impact + durations, [impact + leave + 0.71]))
    states = [shape] + [form(dt) for dt in durations] + [shape]
    # A zero-weight rest key precedes the action. Hold the loaded surface
    # through the early part of the shot, before the camera clears the flower.
    base = np.insert(base, 1, base[0] + 0.02)
    states.insert(1, states[1])
    shape_sequence(take, ob, base, states)
    ob.cycles.use_deform_motion = True
    for i, r in enumerate((0.36, 0.226, 0.508)):
        bead = oval("Neck | Daughter", fixed, (r,) * 3, mat.spindrift(), parent, detail=18)

        def separate(t):
            u = t - impact - leave - 0.036 * i
            v = clamp(u, 0.0, 1.57)
            size = r * (0.0001 + smooth(0.0, 0.044, u) * (1.0 - smooth(1.27, 1.54, u)))
            travel = V((-1.6 - 0.54 * i, 0.43 * cos(i * 3.1), -11.6 + 2.1 * i)) * v
            travel.z -= v * v * 10.84
            return dict(
                location=fixed + travel, scale=(size, size, size * (1.0 + 0.781 * bell(u, 0.071, 0.058)))
            )

        take.animate(bead, separate, step=0.5)


def curtain(
    take,
    center,
    extent=150.0,
    depth=(-30, 128),
    seed=5383,
    amount=1.0,
    speed=111.0,
    tilt=-0.238,
    floor=-55.0,
    ceiling=66.0,
    flecks=True,
):
    """Several independent sheets of wind-borne rain. No looping in the frustum."""
    root = group("04 | Squall")
    rng = Random(seed)
    rand = rng.uniform
    center = V(center)
    length = seconds(take.end + 2) - seconds(take.start - 1)
    start = seconds(take.start)
    mats = [
        mat.radiance('Rain | Slate', (0.375, 0.524, 0.761), 1.75),
        mat.radiance('Rain | Silver', (0.827, 0.888, 1.0), 4.45),
        mat.radiance('Rain | Flare', (1.0, 0.63, 0.28), 7.31),
        mat.radiance('Rain | Sky', (0.163, 0.214, 0.246), 0.88),
    ]
    for j in range(7):
        rate = rand(0.71, 1.23) * speed
        vec = V((tilt + rand(-0.126, 0.138), rand(-0.044, 0.061), -1.0))
        axis = vec.normalized()
        side, norm = basis(axis)
        span = rate * length + ceiling - floor
        geo = Surface()
        n = int(span * (extent + 86) * (depth[1] - depth[0]) * 0.0024 * amount / 7)
        for i in range(n):
            h = rand(floor, floor + span)
            crossing = max(0.0, h - ceiling * 0.21)
            p = (
                center
                + V((rand(-extent * 0.5 - 39, extent * 0.5 + 39), rand(*depth), h))
                - V((vec.x, vec.y, 0)) * crossing
            )
            w = rand(0.003, 0.015) * (1 if p.y > center.y else 0.825)
            y = clamp(rng.expovariate(0.53), 0.047, 8.7)
            r = rng.random()
            tint = 0 if r < 0.33 else 1 if r < 0.524 else 2 if r < 0.565 else 3
            v = axis * y
            mid = p + v * 0.18
            geo.add(
                [
                    p - v * 0.54,
                    mid + side * w,
                    mid + norm * w,
                    mid - side * w,
                    mid - norm * w,
                    p + v * 0.52,
                ],
                [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 1, 5)],
                tint,
            )
        ob = geo.finish("Rain | Threads", mats, root)
        ob.visible_shadow = ob.visible_diffuse = False

        def drift(t):
            return dict(location=vec * (rate * (t - start)) + X * (1.82 * wind(t + 0.24 * j)))

        take.animate(ob, drift, step=3)
    if flecks:
        for j in range(4):
            rate = rand(0.53, 1.15) * speed
            vec = V((tilt + rand(-0.11, 0.07), rand(-0.062, 0.062), -1.0))
            span = rate * length + ceiling - floor
            rain = Surface()
            for _ in range(int(amount * (extent + 70) * span * 0.00088)):
                h = rand(floor, floor + span)
                p = center + V((rand(-extent * 0.5 - 32, extent * 0.5 + 32), rand(*depth), h))
                p -= V((vec.x, vec.y, 0)) * max(0.0, h)
                w = 0.044 + 0.49 * rng.random() ** 4
                rain.ellipsoid(
                    p,
                    (w, w, w * rand(1.0, 1.37)),
                    steps=9,
                    rings=5,
                    rotation=Z.rotation_difference(-vec.normalized()),
                )
            ob = rain.finish("Rain | Glass", mat.water(), root)
            take.animate(
                ob,
                lambda t: dict(location=vec * (rate * (t - start)) + X * (0.89 * wind(t + 0.42 * j))),
                step=3,
            )
    return root


def air(
    take,
    center,
    extent=140,
    seed=876,
    count=190,
    colors=None,
    size=1.0,
    height=39,
    *,
    pivot=ORIGIN,
    epoch=None,
):
    """Crosswind rolls spatters and loose pollen through the field of focus."""
    if epoch is None:
        epoch = seconds((take.start + take.end) / 2)
    center = V(center) - pivot
    rng = Random(seed)
    materials = colors or [
        mat.radiance("Spray | White", (0.716, 0.83, 1.0), 2.8),
        mat.radiance("Spray | Orange", (1.0, 0.506, 0.105), 4.4),
        mat.water(),
    ]
    for i in range(6):
        geo = Surface()
        for _ in range(count // 6):
            r = (0.012 + 0.122 * rng.random() ** 4) * size
            p = V(center) + V(
                (rng.uniform(-extent, extent), rng.uniform(-24, 48), rng.uniform(-height, height))
            )
            geo.ellipsoid(p, (r, r, r), rng.randrange(len(materials)), 7, 4)
        ob = geo.finish("Eddies | Airborne", materials)
        ob.visible_shadow = ob.visible_diffuse = False
        q = i * 2.11

        def drift(t):
            dt = t - epoch
            return {
                'location': pivot
                + V(
                    (
                        -dt * (7 + i) + 4.0 * sin(t * 2 + q),
                        5 * cos(t * 2.1 + q),
                        2.9 * sin(3.0 * t + q) - dt * (0.41 + i * 0.17),
                    )
                ),
                'rotation_euler': (
                    0.015 * sin(t * 3.6 + q),
                    0.039 * sin(2.7 * t + q),
                    0.04 * cos(t * 2.8 + q),
                ),
            }

        take.animate(ob, drift, step=2)


# The crown is a single closed shell. Radial waves travel out from the impact.
# Thin areas fold back on themselves in the direction of the crosswind.
class Impact:
    def __init__(
        self,
        take,
        when,
        center,
        radius=4.76,
        seed=665,
        scale=1.0,
        stretch=1.0,
        parent=None,
        angle=0,
        full=True,
        on_leaf=True,
    ):
        self.take, self.when, self.duration = take, when, stretch
        self.radius = radius
        self.root = group("Coronet | Impact", parent, center, (0, 0, angle))
        self.root.scale = (scale,) * 3
        self.rng = Random(seed)
        self.phase = self.rng.uniform(-0.7, 0.72)
        self.surface(full)
        self.spray(698 if full else 218)
        if on_leaf:
            self.rings()

    def rim(self, a):
        # The near wall opens in the direction of escape.
        crest = 0.045 + 1.14 * clamp(0.425 - 0.498 * cos(a) + 0.363 * sin(a), 0.0, 1.0)
        forks = (
            0.74
            + 0.165 * sin(7 * a + 1.1)
            + 0.086 * sin(13 * a + 3.0)
            + 0.287 * max(0.0, cos(19 * a + self.phase)) ** 4
            + 0.113 * max(0.0, sin(33 * a + 1.5)) ** 4
        )
        return crest * forks

    def point(self, a, v, h, age):
        # Piecewise liquid sheet with a rolled lip. Time in local shot seconds.
        R = self.radius
        rise = max(0.001, age)
        lift = (rise / 0.67) * exp(1 - rise / 0.67) * (0.21 + 0.79 * (1.0 - smooth(1.03, 1.97, age)))
        height = R * (0.026 + lift * 3.25 * self.rim(a))
        frac = 1.0 - exp(-3.4 * rise)
        base = R * (0.63 + 0.83 * frac + 0.41 * max(0, age - 0.19))
        wav = 0.065 * sin(6 * a + 7 * v - age * 3) + 0.046 * sin(11 * a + 5 * v + age * 4)
        fingers = 0.087 * sin(18 * a - 3 * v + self.phase) + 0.077 * cos(29 * a + 3 * v + 1.9)
        ripple = wav + fingers * (0.24 + 0.75 * v * v) + 0.045 * sin(a * 47 + v * 10.0 - age * 4.8)
        lip = 0.68 * bell(v, 0.98, 0.037)
        wall = (0.017 + 0.139 * (1.0 - v) ** 4 + 0.082 * lip) * (0.86 + 0.42 * cos(13 * a + 2 * v) ** 2)
        radial = base * (1 + 0.062 * sin(4 * a - 0.36) + 0.037 * sin(9 * a + 1.1))
        radial += R * ((0.17 * v + (0.88 + 0.255 * sin(a * 4 + 0.31)) * v**2.68 + ripple) * frac + h * wall)
        z = v * height * (1.0 + 0.057 * sin(23 * a + v * 3 + age * 2.3))
        z += R * (h * 0.018 + lip * 0.038 + 0.065 * sin(12 * v + 8 * a + age) * sin(v * pi))
        a += 0.105 * sin(5 * a + age + 2 * v) * v + 0.023 * sin(14 * a + age) * v * v
        return V((radial * cos(a) - 0.143 * z, radial * sin(a), z - 0.035))

    def surface(self, full):
        count = 512 if full else 224
        folds = [
            0.0,
            0.031,
            0.083,
            0.146,
            0.22,
            0.29,
            0.36,
            0.43,
            0.50,
            0.57,
            0.64,
            0.71,
            0.78,
            0.84,
            0.895,
            0.94,
            0.966,
            0.985,
            0.998,
        ]
        if not full:
            folds = folds[::2]
        section = [(v, 1.0) for v in folds] + [(1.004, 0.0)] + [(v, -1.0) for v in reversed(folds)]
        ages = [0.0, 0.045, 0.12, 0.22, 0.35, 0.5, 0.68, 0.88, 1.1, 1.28, 1.51, 1.8, 2.22]

        def form(age):
            return [[self.point(tau * i / count, v, h, age) for i in range(count)] for v, h in section]

        surface = Surface()
        surf = form(0.0)
        surface.grid(surf + [surf[0]], loop=True)
        ob = surface.finish("Crown | Rolled meniscus", mat.torrent(), self.root)
        states = [surface.v]
        for age in ages[1:]:
            grid = form(age)
            states.append([p for row in grid + [grid[0]] for p in row])
        shape_sequence(self.take, ob, [self.when + u * self.duration for u in ages], states)

        def sheet(t):
            age = (t - self.when) / self.duration
            stretch = smooth(-0.012, 0.076, age)
            shrink = smooth(1.21, 2.18, age)
            return {
                'scale': (max(0.0001, stretch),) * 2 + (1.0 - 0.93 * shrink,),
                'location': (0, 0, -(0.72 * (1.0 - stretch) + 1.34 * shrink)),
            }

        self.take.animate(ob, sheet)

    def spray(self, count):
        rng = self.rng
        R = self.radius
        # Daughter droplets are emitted from the lip, then decelerated by gravity.
        sets = []
        for j in range(count):
            a = tau * rng.random()
            if j % 4:
                a = (round((a * 19 + self.phase) / tau) * tau - self.phase) / 19 + rng.gauss(0, 0.045)
            birth = rng.uniform(0.086, 0.69)
            pos = self.point(a, 0.985, 0, birth)
            speed = R * rng.uniform(0.68, 4.29)
            up = rng.uniform(0.72, 4.12) * (0.24 + 0.81 * self.rim(a))
            vel = V((speed * cos(a) - 1.96, speed * sin(a), R * up))
            radius = R * (0.009 + 0.068 * rng.random() ** 3)
            sets.append((birth, pos, vel, radius))
        # Morph just the small spray mesh. Topology and vertex ordering never change.
        nsteps = 28
        ages = np.linspace(0, 2.68, nsteps)
        geo = Surface()
        sizes = []
        for birth, pos, vel, radius in sets:
            start = len(geo.v)
            geo.ellipsoid(
                ORIGIN,
                (radius, radius, radius * 1.34),
                steps=8,
                rings=5,
                rotation=Z.rotation_difference(vel.normalized()),
            )
            sizes.append(len(geo.v) - start)
        base = np.asarray(geo.v, dtype=np.float32)
        birth = np.array([s[0] for s in sets])
        pos = np.array([s[1] for s in sets])
        vel = np.array([s[2] for s in sets])

        def ballistic(age):
            dt = np.maximum(0.0, age - birth)
            offset = pos + vel * dt[:, None]
            offset[:, 0] -= 1.8 * dt**2
            offset[:, 2] -= (4.25 * R) * dt**2
            growth = np.clip(dt * 12, 0, 1) * np.clip(offset[:, 2] * 3, 0, 1)
            return np.repeat(offset, sizes, axis=0) + base * np.repeat(growth, sizes)[:, None]

        states = [ballistic(a) for a in ages]
        geo.v = states[0].tolist()
        ob = geo.finish("Spray | Satellites", mat.spindrift(), self.root)
        shape_sequence(self.take, ob, self.when + ages * self.duration, states)
        ob.cycles.use_deform_motion = True

    def rings(self):
        R = self.radius
        for idx in range(3):
            surface = Surface()
            loops = []
            for i in range(129):
                a = tau * i / 128
                radius = 1 + 0.033 * sin(7 * a) + 0.021 * sin(14 * a + 0.3 * idx)
                loops.append(
                    [
                        V(
                            (
                                cos(a) * (radius + 0.046 * cos(u * tau / 8)),
                                sin(a) * (radius + 0.046 * cos(u * tau / 8)),
                                sin(u * tau / 8),
                            )
                        )
                        for u in range(8)
                    ]
                )
            surface.grid(loops, loop=True)
            ob = surface.finish("Ripple", mat.water(), self.root)

            def wave(t):
                a = (t - self.when) / self.duration - idx * 0.134
                # After damping, the wave is absorbed by the surface. A radius that
                # grows without bound would escape the edge of the leaf or brick.
                r = R * (0.81 + 1.98 * clamp(a, 0.0, 2.22) ** 0.76)
                r *= 1.0 - 0.999 * smooth(1.87, 2.24, a)
                h = max(0.0002, 0.239 * exp(-1.2 * abs(a)))
                return dict(
                    scale=(r, r, h),
                    location=(
                        0,
                        0,
                        0.047 - 0.92 * (1 - smooth(0.0, 0.086, a)) - 0.54 * smooth(1.0, 1.82, a),
                    ),
                )

            self.take.animate(ob, wave)
        pool = oval("Impact film", ORIGIN, (1.0, 1.0, 1.0), mat.torrent(), self.root, detail=72)

        def spread(t):
            a = (t - self.when) / self.duration
            r = R * (0.74 + 1.47 * clamp(a, 0.0, 3.71) ** 0.46)
            r *= 1.0 - 0.997 * smooth(3.76, 4.93, a)
            h = R * 0.51 / (1.0 + max(0.0, a) * 9)
            return dict(
                scale=(r, 0.928 * r, h), location=(0, 0, -0.086 - 3.4 * (1.0 - smooth(-0.027, 0.102, a)))
            )

        self.take.animate(pool, spread)
