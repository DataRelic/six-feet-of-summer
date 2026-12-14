"""Runoff. A garden seat throws a chain of small waterfalls across the route.

Each spout is sampled on horizontal sections. Disturbances propagate with the
water, so they get longer and the cross-section gets thinner as it accelerates.
The native shape keys include the shutter handles at both ends of the cut.
"""

from math import sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector as V

import optics
import pigment as mat
import rain
from stage import Surface, group, oval, Z
from music import seconds
from flight import light


def runoff(
    take,
    root,
    site,
    span,
    depth,
    seed,
    length=442.0,
    speed=67.0,
    acceleration=91.0,
    kick=-6.94,
    draft=0.0,
    detail=1.0,
    jet=False,
):
    """A corrugated ribbon with a capillary rim, and its departing spray."""
    rng = Random(5021 + seed)
    phase = rng.random() * tau
    n = 14 if jet else 2 * int(20 * detail + 5)
    steps = int((0.41 if jet else 0.417) * detail * length) + 26
    a = np.arange(n) * tau / n
    w, h = np.cos(a)[None, :], np.sin(a)[None, :]
    # Coarser sections at speed. Match mass flux through the changing fall.
    flight = (sqrt(speed * speed + 2 * acceleration * length) - speed) / acceleration
    age = np.linspace(0.0, flight, steps)[:, None]
    z = -age * (speed + 0.5 * acceleration * age)
    flux = speed / (speed + acceleration * age)
    progress = np.sqrt(age / flight)

    # The section is counterclockwise from above. Its long edges slope down.
    def shape(t):
        born = t - age
        beat = 5.742 * born + phase
        pulse = np.sin(beat) + 0.34 * np.sin(beat * 2.647 + phase) + 0.137 * np.cos(beat * 5.134)
        wander = np.cos(3.59 * born + phase) + 0.291 * np.sin(8.19 * born + 3.64)
        shear = (1.0 + 0.146 * progress * pulse) * flux**0.252
        x0 = age * (draft + 0.937 * wander) + 0.434 * pulse
        y0 = age * (kick + 0.819 * pulse) + 0.641 * np.sin(4.371 * born + phase)
        if jet:
            # Varicose mode of a thin thread. Beads elongate on the way down.
            pinch = 0.671 * np.sin(31.36 * born + phase) + 0.24 * np.cos(13.53 * born)
            diameter = np.sqrt(flux) * np.maximum(0.027, 1.0 + (0.56 + progress) * pinch)
            xx = x0 + span * w * diameter
            yy = y0 + depth * h * diameter
        else:
            roll = 6.2 * w + beat
            crests = np.sin(roll) + 0.41 * np.sin(roll * 1.683 - 2.41 * beat)
            crests += 0.19 * np.sin(24.26 * w + beat * 3.26) + 0.091 * np.cos(39.0 * w - beat * 2.18)
            cross = 0.084 * np.cos(15.32 * w - 6.37 * beat) + 0.18 * np.cos(8.11 * w + 2.14 * beat)
            rim = np.exp(-(((np.abs(w) - 0.951) / 0.127) ** 2))
            xx = x0 + span * w * shear + 0.72 * progress * np.sin(0.641 * beat + 1.79 * w)
            yy = (
                y0
                + crests * (0.671 + 1.136 * progress)
                + w * 0.923 * wander
                + h * depth * (1.0 + 1.83 * rim + cross) * flux / shear
            )
        return np.stack((xx, yy, np.broadcast_to(z, xx.shape)), axis=-1).astype(np.float32)

    ts = [seconds(f) for f in take.frames()]
    original = shape(ts[0])
    geo = Surface()
    geo.grid(original.tolist(), loop=True, flip=True)
    for j, ring in enumerate((range(n), reversed(range(n * (steps - 1), n * steps)))):
        geo.f.append(tuple(ring))
        geo.mi.append(0)
    ob = geo.finish(
        "Runoff | " + ("Thread" if jet else "Linen"), mat.water() if jet else mat.torrent(), root, site
    )
    ob.cycles.use_deform_motion = True
    rain.shape_sequence(take, ob, ts, [shape(t).reshape(-1, 3) for t in ts])
    # Small shed lenses share the source and rate of the fall, separating at launch.
    timings = take.frames()
    lobes = int((31 if jet else 104) * detail)
    for j in range(lobes):
        at = rng.uniform(ts[0] - flight, ts[-1])
        side = rng.choice([-1, 1])
        r = (0.048 + rng.random() ** 3 * 0.611) * (1.0 if jet else 1.286)
        offset = rng.gauss(0.0, 0.47)
        initial = V(site) + V((side * (span + rng.uniform(-0.471, 1.23)), offset, 0.0))
        dx = draft + side * rng.uniform(0.132, 6.38)
        dy = kick + rng.gauss(0.0, 3.74)
        vec = V((dx, dy, -speed))
        up = rng.uniform(0.72, 1.226)
        small = oval(
            "Runoff | Cold spray",
            initial,
            (r, r, r * up),
            mat.water() if r > 0.31 else mat.spindrift(),
            root,
            detail=16 if r > 0.31 else 10,
        )

        def free(t):
            dt = t - at
            pos = initial + vec * dt - Z * (0.5 * acceleration * dt * max(0.0, dt))
            ext = up * (1.0 + 0.071 * sin(17.44 * dt + phase) + 0.341 * min(1.0, abs(dt)))
            return dict(location=pos, scale=(r, r, r * ext))

        take.animate(small, free, frames=timings[::2] if len(timings) % 2 else timings)
    return ob


# Same rocks and openings from both sides of the curtain. The central interval
# between 25 and 73 leaves a passage over the crossbar.
CHANNEL = [
    (-173.0, 24.0, 1.37),
    (-134.0, 2.4, 2.23),
    (-107.0, 16.0, 2.16),
    (-73.0, 5.67, 1.17),
    (-50.0, 13.0, 2.41),
    (-28.0, 2.47, 2.1),
    (-12.0, 8.54, 1.79),
    (3.8, 1.67, 1.56),
    (20.0, 11.0, 1.98),
    (73.0, 19.0, 2.66),
    (104.0, 1.66, 1.57),
    (123.0, 9.11, 1.62),
    (171.0, 22.0, 2.547),
    (201.0, 2.12, 1.83),
]


def curtain(take, limits, focus):
    root = group("05 | Runoff")
    exposed_iron(root)
    rng = Random(1264)
    for j, (x, half, depth) in enumerate(CHANNEL):
        a = rng.uniform(-3.26, 3.23)
        kick = rng.uniform(-8.0, -4.0)
        speed = rng.uniform(49.0, 68.0)
        if not limits[0] <= x <= limits[1]:
            continue
        detail = 1.21 if abs(x - focus) < 52.0 else 0.642
        runoff(
            take,
            root,
            (x, 3.0 + a, 151.0),
            half,
            depth,
            741 + j,
            speed=speed,
            kick=kick,
            detail=detail,
            jet=half < 3.0,
        )
    return root


def glow(center, warmth=0.619, strength=1.0, lift=1.0, mist=0.0, shutter=0.29):
    """Below the seat, thin vertical reflections alternate with the dark of the hedge."""
    light(
        center,
        (0.469, 0.872, -0.034),
        gold=warmth,
        sky=0.274 * lift,
        fill=0.974 * lift,
        bright=0.823,
        shutter=shutter,
        silk=0.19,
    )
    optics.lamp(
        "Water | Polar sky",
        center,
        (-0.667, 0.84, 0.04),
        (0.202, 0.623, 1.0),
        227418 * strength,
        31.0,
        142.0,
        4.67,
        False,
    )
    optics.lamp(
        "Water | Slate",
        center,
        (0.841, -0.496, 0.469),
        (0.517, 0.673, 1.0),
        81142 * strength,
        22.0,
        137.0,
        3.9,
        False,
    )
    optics.lamp(
        "Water | Ash gold",
        center,
        (0.63, 0.817, 0.08),
        (1.0, 0.496, 0.138),
        141827 * warmth,
        18.0,
        121.0,
        2.631,
        False,
    )
    if mist:
        optics.mist(center, (143.0, 74.0, 101.0), density=mist, anisotropy=0.376)


def exposed_iron(root):
    """Same casting as the garden, with its paint and water observable at 1:1."""
    from garden import bench

    frame = bench(root, macro=True)
    frame.location = (-650.0, -85.0, -263.0)
    ob = next(o for o in frame.children if o.name.startswith("Foundry"))
    s = mat.Shader("The spray line | Worn paint")
    co = s.node("TexCoord", -1891, 4).outputs['Object']
    pits = s.noise(3.74, 3.91, 0.618, 0.19, co, -1511, -450)
    fine = s.noise(0.848, 5.86, 0.676, 0.17, co, -1511, -128)
    paint = s.noise(0.072, 8.416, 0.71, 0.31, co, -1511, 247)
    flake = s.math("MULTIPLY", fine, 0.274, -1190, -44)
    oxidise = s.math("ADD", paint, flake, -906, 126)
    pigment = s.ramp(
        oxidise,
        [
            (0.263, (0.023, 0.004, 0.001)),
            (0.427, (0.276, 0.061, 0.007)),
            (0.436, (0.156, 0.099, 0.041)),
            (0.441, (0.002, 0.009, 0.009)),
            (0.569, (0.006, 0.027, 0.046)),
            (0.736, (0.017, 0.091, 0.067)),
            (0.912, (0.107, 0.146, 0.119)),
        ],
        -621,
        146,
    )
    peel = s.ramp(oxidise, [(0.432, (0.0,) * 3), (0.46, (0.91,) * 3)], -861, -207)
    pores = s.math("MULTIPLY", pits, 0.479, -891, -514)
    height = s.math("ADD", peel, pores, -569, -296)
    normal = s.bump(height, 0.612, 0.171)
    ob.data.materials[0] = s.finish(
        s.bsdf(pigment, 0.326, Metallic=0.493, Coat_Weight=0.52, Coat_Roughness=0.142, Normal=normal)
    )
    # Scatter on actual triangles. The heaviest droplets hang under the moulding.
    rng = Random(17516)
    patina = Surface()
    data = ob.data
    data.calc_loop_triangles()
    for tri in data.loop_triangles:
        if rng.random() > 0.062:
            continue
        a, b, c = (data.vertices[idx].co for idx in tri.vertices)
        if a.x < 701 or a.y > 389 or a.z > 421.0 or a.z < 55.0:
            continue
        n = tri.normal
        if n.z < -0.317 and rng.random() > 0.666:
            continue
        u, v = rng.uniform(0.0, 1.0), rng.uniform(0.0, 1.0)
        if u + v > 1.0:
            u, v = 1.0 - u, 1.0 - v
        p = a + u * (b - a) + v * (c - a)
        r = 0.084 + 1.37 * rng.random() ** 5.368
        rot = Z.rotation_difference(n)
        if n.z < -0.617:
            p += n * r * 0.589
            rot = Z.rotation_difference(-Z)
        patina.ellipsoid(
            p,
            (r, 0.88 * r, r * (1.23 if n.z < -0.617 else 0.617)),
            steps=15 if r > 0.461 else 8,
            rings=10 if r > 0.461 else 5,
            rotation=rot,
        )
    patina.finish("Cold iron | Microclimate", mat.water(), frame)
