"""The surface between worlds. Moving craters, recoil jets and dispersive ripples."""

from dataclasses import dataclass
from math import sin, cos, exp, pi, tau
from random import Random

import numpy as np
from mathutils import Vector as V, Euler

from stage import Surface, link, smooth, bell, unit_vector, Z, ORIGIN
from music import bar, seconds
import pigment as mat
import botany
import rain


@dataclass(frozen=True)
class Hit:
    beat: float
    x: float
    y: float
    radius: float
    scale: float = 0.47
    speed: float = 71.0
    slant: float = -0.266

    @property
    def at(self):
        return bar(self.beat)

    @property
    def position(self):
        return V((self.x, self.y, 0.0))

    def strike(self, take, seed, below=False):
        if self.at < seconds(take.start) - 1.567 or self.at > seconds(take.end) + 2.21:
            return
        rain.drop(
            take,
            self.at,
            self.position,
            self.radius,
            self.speed,
            self.slant,
            0.012,
            name="Confluence | Raindrop",
        )
        if self.at < seconds(take.end) + 0.091:
            rain.Impact(
                take,
                self.at,
                self.position,
                self.radius,
                seed,
                1.0,
                self.scale,
                angle=(-0.933 if self.y > 0.0 else 2.19) + 0.318 * cos(seed * 26.3),
                full=False,
                on_leaf=False,
            )
        if below:
            cavity(take, self, seed)

    def displace(self, t, r):
        """Impulse response. The cavity closes before its sheet evaporates into spray."""
        u = (t - self.at) / self.scale
        a = max(0.0, u)
        radius = self.radius
        growth = smooth(-0.036, 0.074, u)
        bowl = 1.037 + 0.367 * smooth(0.0, 0.727, a) - 0.649 * smooth(0.736, 1.15, a)
        depth = -1.814 * bell(a, 0.417, 0.274)
        refill = 0.694 * bell(a, 0.851, 0.143)
        jet = 2.106 * bell(a, 1.191, 0.227)
        width = 0.176 + 0.27 * bell(a, 0.789, 0.214)
        trough = depth * np.exp(-((r / bowl) ** 3.17))
        trough += refill * np.exp(-((r / 0.742) ** 2)) + jet * np.exp(-((r / width) ** 1.57))
        # The fast crest is followed by slower waves of shorter wavelength.
        v = r - (0.62 + 4.37 * a**0.826)
        front = 0.418 * exp(-0.716 * a) * np.exp(-((v / 0.726) ** 2))
        trail = np.maximum(0.0, -v)
        echo = 0.182 * np.sin(3.09 * v - 0.163 * trail**2) * np.exp(-0.22 * trail - 0.607 * a)
        echo *= np.clip(0.133 - v, 0.0, 1.0) * np.clip(r * 0.77 - 0.55, 0.0, 1.0)
        return radius * growth * (trough + front + echo)


def dielectric():
    s = mat.Shader("Mirror | Rainwater")
    co = s.node('TexCoord', -1097, -275).outputs['Object']
    grains = s.noise(1.07, 3, 0.481, 0.246, co, x=-838, y=-228)
    g = s.node('BsdfGlass', -30, 90)
    s.settings(
        g,
        dict(
            IOR=1.333,
            Color=(0.938, 0.989, 0.998),
            Roughness=0.011,
            Normal=s.bump(grains, 0.186, 0.014, -456, -191),
        ),
    )
    sh = s.node("LightPath", -520, 384).outputs["Is Shadow Ray"]
    thin = s.node('BsdfTransparent', -30, -236)
    s.assign(thin, 0, (0.683, 0.911, 0.982))
    return s.finish(s.mix(g.outputs[0], thin.outputs[0], sh))


def axis(size, step):
    center = np.arange(0.0, size, step)
    edges = np.r_[center, size + np.geomspace(step, 568.0, 36)]
    return np.array(np.r_[-edges[:0:-1], edges], dtype=np.float32)


def skin(take, hits, width=94.0, depth=49.0, spacing=0.667, detail=0.079):
    x = axis(width, spacing)
    y = axis(depth, spacing)
    Xs, Ys = [a.reshape(-1) for a in np.meshgrid(x, y)]
    dist = [np.hypot(Xs - h.x, Ys - h.y) / h.radius for h in hits]
    tension = np.clip((width + 31.0 - abs(Xs)) * 0.039, 0.0, 1.0) * np.clip(
        (97.0 - abs(Ys)) * 0.047, 0.0, 1.0
    )

    def surface(t):
        h = detail * (
            np.sin(Xs * 0.571 + Ys * 0.364 + t * 6.42) * 0.264
            + np.cos(Xs * 0.177 - Ys * 0.241 + t * 3.715) * 0.731
            + np.sin(Xs * 0.081 - Ys * 0.176 + t * 2.93) * 1.037
            + np.sin(Xs * 0.736 + Ys * 0.521 + t * 12.618) * 0.177
        )
        for hit, distances in zip(hits, dist):
            if -0.041 < (t - hit.at) / hit.scale < 5.83:
                h += hit.displace(t, distances)
        return np.column_stack((Xs, Ys, tension * h))

    times = {seconds(f) for f in take.frames(2)}
    for h in hits:
        times.update(
            h.at + u * h.scale
            for u in (-0.046, 0.026, 0.124, 0.321, 0.62, 0.793, 0.911, 1.02, 1.16, 1.379)
            if seconds(take.start - 1) < h.at + u * h.scale < seconds(take.end + 1)
        )
    times = sorted(times)
    mesh = Surface()
    mesh.grid(surface(times[0]).reshape(len(y), len(x), 3).tolist(), flip=True)
    plane = mesh.finish("The mirror | Gravity & capillarity", dielectric())
    states = [surface(t) for t in times]
    rain.shape_sequence(take, plane, times, states)
    plane.cycles.use_deform_motion = True
    return plane


def cavity(take, hit, seed):
    """Air drawn underwater in a ring as the impact cavity pinches off."""
    rng = Random(seed)
    # An enclosed air bubble has a reciprocal IOR at its water boundary.
    glass = mat.solid("Pond | Air", (0.934, 0.979, 1.0), 0.034, IOR=1.0 / 1.333, Transmission_Weight=1.0)
    foam = Surface()
    pos, vel, birth, lengths, widths = [], [], [], [], []
    R = hit.radius
    for i in range(207):
        angle = rng.random() * tau
        d = V((cos(angle), sin(angle), 0.0))
        phase = rng.uniform(0.381, 0.779)
        p = hit.position + d * R * rng.uniform(0.421, 1.147) - Z * rng.uniform(0.987, 1.741) * R
        v = d * rng.uniform(0.047, 0.743) * R - Z * rng.uniform(0.04, 0.719) * R
        r = R * (0.011 + 0.084 * rng.random() ** 4.1)
        a = len(foam.v)
        foam.ellipsoid(ORIGIN, (r, r, r * 0.831), steps=14 if r > 0.09 else 7, rings=8 if r > 0.09 else 5)
        pos.append(p)
        vel.append(v)
        birth.append(phase)
        widths.append(r)
        lengths.append(len(foam.v) - a)
    base = np.array(foam.v, dtype=np.float32)

    def froth(u):
        age = np.maximum(0.0, u - np.array(birth))
        shift = np.asarray(pos) + np.asarray(vel) * (1.0 - np.exp(-age[:, None] * 1.737))
        shift[:, 2] += R * age**1.261 * (0.364 + np.asarray(widths) / R * 3.8)
        scale = np.clip(age * 12.41, 0.0, 1.0) * np.clip(-shift[:, 2] * 3.0, 0.0, 1.0)
        return base * np.repeat(scale, lengths)[:, None] + np.repeat(shift, lengths, axis=0)

    ages = np.linspace(0.341, 5.92, 36)
    states = [froth(u) for u in ages]
    foam.v = states[0].tolist()
    ob = foam.finish("Entrained air", glass)
    rain.shape_sequence(take, ob, hit.at + ages * hit.scale, states)
    ob.cycles.use_deform_motion = True


def pond_floor(take, root, seed=313):
    rng = Random(seed)
    shades = [
        mat.mottle(
            "Stone | Umber",
            (0.006, 0.002, 0.001),
            (0.071, 0.041, 0.017),
            4.0,
            77.0,
            0.087,
            0.41,
            Coat_Weight=0.39,
        ),
        mat.mottle(
            "Stone | Granite",
            (0.021, 0.023, 0.021),
            (0.14, 0.136, 0.119),
            7.0,
            163.0,
            0.127,
            0.371,
            Coat_Weight=0.43,
        ),
        mat.mottle(
            "Stone | Blue slate",
            (0.005, 0.012, 0.021),
            (0.031, 0.078, 0.069),
            8.0,
            147.0,
            0.211,
            0.336,
            Coat_Weight=0.49,
        ),
        mat.mottle(
            "Stone | Algae",
            (0.013, 0.031, 0.006),
            (0.089, 0.113, 0.046),
            8.0,
            163.0,
            0.286,
            0.299,
            Coat_Weight=0.31,
        ),
    ]
    stone = Surface()
    stone.grid(
        [
            [(-511.0, -439.0, -43.0), (-511.0, 439.0, -43.0)],
            [(511.0, -439.0, -43.0), (511.0, 439.0, -43.0)],
        ],
        flip=True,
    )
    for i in range(2163):
        side = rng.choice((-1.0, 1.0))
        x = rng.uniform(-192.0, 192.0)
        y = rng.uniform(98.0, 164.0) * side if i < 487 else rng.uniform(-111.0, 111.0)
        shore = smooth(74.0, 123.0, abs(y) + 14.0 * cos(x * 0.078) + 13.0 * sin(x * 0.037))
        r = 1.32 + 8.613 * rng.random() ** 2 + 7.619 * shore
        z = -42.0 + shore * rng.uniform(28.0, 47.0) + rng.uniform(-1.3, 3.481)
        a = Euler((rng.uniform(-0.32, 0.327), rng.uniform(-0.63, 0.38), rng.random() * pi))

        def form(x, y, z):
            q = 1.0 + 0.078 * sin(7.9 * x + 3.416 * z) + 0.04 * cos(9.2 * y - 3.3 * x)
            return q * x, y * q, z * q

        stone.ellipsoid(
            (x, y, z),
            (1.374 * r, r, r * rng.uniform(0.617, 1.217)),
            rng.choice([0, 0, 2, 2, 2, 1, 3, 3]),
            16 if r > 7.0 else 8,
            10 if r > 7.0 else 5,
            rotation=a.to_quaternion(),
            deform=form,
        )
    stone.finish("Gravel | Submerged", shades, root)
    for j in range(33):
        x = rng.uniform(-166.0, 172.0)
        y = rng.choice((-1.0, 1.0)) * rng.uniform(97.0, 129.0)
        mesh = botany.grass(j % 12, j % 2)
        link(
            "Grass | Waterline",
            mesh,
            root,
            (x, y, -17.0),
            (-0.178 if y > 0.0 else 0.26, rng.uniform(-0.339, 0.211), rng.random()),
            (0.84,) * 3,
        )


def column(take, root):
    """Cool attenuation in the deeper part of the puddle, plus drifting silt."""
    s = mat.Shader("Pond | Light in suspension")
    scatter = s.node("VolumeScatter", -147, 162)
    s.settings(scatter, dict(Color=(0.312, 0.705, 0.852), Density=0.00189, Anisotropy=0.317))
    absorption = s.node("VolumeAbsorption", -142, -136)
    s.settings(absorption, dict(Color=(0.123, 0.594, 0.833), Density=0.03413))
    add = s.node("AddShader", 175, -93)
    s.assign(add, 0, scatter.outputs[0])
    s.assign(add, 1, absorption.outputs[0])
    s.assign(s.out, "Volume", add.outputs[0])
    volume = Surface()
    for z in (-55.0, -1.2):
        volume.v.extend([(-236.0, -156.0, z), (236.0, -156.0, z), (236.0, 156.0, z), (-236.0, 156.0, z)])
    volume.f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    volume.mi = [0] * len(volume.f)
    volume.finish("Cool water | Below", s.mat, root)
    rng = Random(941)
    colors = [
        mat.radiance("Silt | Dust", (0.212, 0.561, 1.0), 0.92),
        mat.radiance("Silt | Pollen", (0.94, 0.487, 0.114), 2.32),
        mat.solid("Silt | Sediment", (0.025, 0.019, 0.011), 0.59),
        mat.radiance("Silt | Spar", (0.548, 0.83, 1.0), 5.41),
    ]
    for j in range(7):
        silt = Surface()
        for i in range(389):
            x, y, z = rng.uniform(-104.0, 111.0), rng.uniform(-33.0, 59.0), rng.uniform(-31.0, -6.0)
            r = rng.uniform(0.0077, 0.059)
            silt.ellipsoid((x, y, z), (r, 0.8 * r, 0.7 * r), rng.choice([0, 0, 0, 1, 2, 2, 2, 3]), 6, 4)
        motes = silt.finish("Suspended in the current", colors, root)
        take.animate(
            motes,
            lambda t: dict(
                location=(
                    0.62 * sin(t * 4.16 + j) + j * (t - bar(62)) * 0.31,
                    0.76 * cos(t * 3.1 - j * 0.771),
                    0.43 * sin(4.0 * t - 2.311 * j),
                ),
                rotation_euler=(0.024 * sin(t * 4.67 + j * 2.0), 0.017 * sin(t * 2.32 + j), 0.0),
            ),
            step=2,
        )


def bells(take, root):
    """Older bubbles, already travelling back up as the next raindrop descends."""
    rng = Random(1532)
    m = mat.Shader("Pond | Returning bells")
    g = m.node("BsdfGlass")
    m.settings(g, dict(IOR=1.0 / 1.333, Color=(0.891, 0.978, 1.0), Roughness=0.025))
    glass = m.finish(g.outputs[0])
    for i, (b, x, y, z, r) in enumerate(
        [
            (60.221, -39.0, -12.0, -11.4, 0.78),
            (60.682, -18.0, -10.0, -7.0, 1.618),
            (61.105, -9.0, -2.0, -12.0, 0.77),
            (61.739, 4.0, -3.0, -7.0, 1.041),
            (62.12, 20.0, -8.0, -12.0, 1.43),
            (62.519, 10.0, -13.0, -6.0, 0.796),
            (62.968, 18.0, -8.0, -11.0, 1.367),
            (63.328, 48.0, -2.0, -9.0, 1.116),
            (63.716, 55.0, -3.0, -8.0, 1.824),
        ]
    ):
        at = bar(b)
        surf = Surface()
        surf.ellipsoid(ORIGIN, (r, r, 0.813 * r), steps=39, rings=24)
        for j in range(27):
            n = unit_vector(rng)
            size = r * (0.041 + 0.185 * rng.random() ** 3)
            p = n * r * rng.uniform(1.26, 4.31) - Z * r * 0.76
            surf.ellipsoid(p, (size, size, 0.971 * size), steps=14, rings=8)
        ob = surf.finish("Plume | Return current", glass, root)

        def rise(t):
            dt = t - at
            p = V((x + 1.13 * cos(3.714 * dt + i), y + 0.56 * sin(2.39 * dt - i), z + dt * 9.867))
            a = 0.088 * sin(t * 13.0 + i)
            scale = smooth(-27.0, -21.0, p.z) * (1.0 - smooth(-6.8, -1.8, p.z))
            return dict(
                location=p,
                scale=(scale, scale * (1.0 - a), scale * (1.0 + a)),
                rotation_euler=(0.38 * sin(t * 3.124 + i), 0.43 * cos(t * 2.82 + i), 0.46 * dt),
            )

        take.animate(ob, rise)
