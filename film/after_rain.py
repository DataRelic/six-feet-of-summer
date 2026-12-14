"""Human-scale details in the last yards of the camera move."""

from math import sin, cos, pi, tau
from random import Random

from mathutils import Vector as V, Euler

import limbs
import optics
import pigment as mat
from path import Path
from stage import Surface, Take, link, oval, smooth, bell, X, Y, Z
from music import frame, TEA


def kitchen(take):
    """A heavy linen curtain diffuses the light when someone comes in."""
    s = mat.Shader("Kitchen | Linen and lamplight")
    uvw = s.node("TexCoord", -2216, 495).outputs["Generated"]
    xyz = s.node('SeparateXYZ', -1981, 758)
    s.assign(xyz, 0, uvw)
    cloud = s.noise(2.176, 6.0, 0.57, 0.14, uvw, -1760, 402)
    x = s.math('MULTIPLY', xyz.outputs['X'], 49.0, -1713, 838)
    fold = s.math('ADD', x, s.math('MULTIPLY', cloud, 4.0, -1408, 472), -1221, 826)
    light = s.math("SINE", fold, 0.0, -989, 777)
    veil = s.math('ADD', s.math('MULTIPLY', light, 0.109, -823, 779), cloud, -587, 574)
    dist = s.node('VectorMath', -1663, 52, operation='DISTANCE')
    s.assign(dist, 0, uvw)
    s.assign(dist, 1, (0.548, 0.0, 0.416))
    y = s.math('MULTIPLY', dist.outputs[1], 0.798, -1251, 127)
    heat = s.math('SUBTRACT', veil, y, -389, 456)
    tint = s.ramp(
        heat,
        [
            (0.0, (0.112, 0.076, 0.059)),
            (0.166, (0.48, 0.214, 0.076)),
            (0.342, (1.0, 0.554, 0.211)),
            (0.663, (1.87, 1.21, 0.546)),
        ],
        -189,
        431,
    )
    emit = s.node("Emission", 233, 182)
    s.assign(emit, 'Color', tint)
    take.write(
        s.tree,
        [frame(t) for t in (169.71, 169.97, 170.18, 170.57, 171.44, 174.0)],
        {emit.inputs['Strength'].path_from_id('default_value'): [0.385, 0.385, 1.745, 1.591, 1.623, 1.623]},
    )
    return s.finish(emit.outputs[0])


def seat(j, x, offset):
    """Surface and slope of a seat board at a given distance from its centre."""
    a = -0.102 * cos(pi * j / 5)
    q = Euler((a, 0.0, 0.0)).to_quaternion()
    return V((x, 119.0 + j * 78.0, 426.0 - 14.0 * sin(pi * j / 5.0))) + q @ V((0.0, offset, 16.5)), q


def gather(take, root):
    """Water clings to the timber. A handful of florets mark the gust that passed."""
    rng = Random(2991)
    wet = Surface()
    for j in range(6):
        for i in range(461):
            p, q = seat(j, rng.uniform(-891.0, 891.0), rng.uniform(-28.0, 28.0))
            r = 0.311 + 1.82 * rng.random() ** 3
            wet.ellipsoid(p + Z * (r * 0.123), (r * 1.31, r, r * 0.754), 0, 9, 6, rotation=q)
        for i in range(14):
            p, q = seat(j, rng.uniform(-876.0, 876.0), -32.0)
            wet.ellipsoid(p - Z * 28.0, (2.411, 2.638, rng.uniform(2.0, 4.91)), 0, 12, 7)
    wet.finish("Water on oak", mat.water(), root)
    for i in range(24):
        x = rng.uniform(147.0, 923.0)
        if i % 3:
            x = rng.uniform(613.78, 848.11)
        j = rng.randrange(5)
        if 362.0 < x < 526.0 and j < 3:
            continue
        p, q = seat(j, x, rng.uniform(-22.0, 22.0))
        spin = Euler((0.0, 0.0, rng.uniform(0.0, tau))).to_quaternion()
        link(
            "Fallen on the seat",
            limbs.ligule(take, i % 6),
            root,
            p - Z * 0.261,
            q @ spin,
            (rng.uniform(0.673, 1.41),) * 3,
        )
    for j in range(16):
        # A bead swells for a moment and then falls away under a seat board.
        anchor, _ = seat(0, rng.uniform(-746.0, 753.0), -32.0)
        when = rng.uniform(167.4, 174.2)
        size = rng.uniform(1.53, 2.673)
        ob = oval("Drip | Seat", anchor, (1.0,) * 3, mat.water(), root, detail=16)

        def drip(t):
            u = t - when
            v = max(0.0, u)
            f = 1.0 - smooth(0.34, 0.46, v)
            r = 0.0001 + size * smooth(-1.7, -0.057, u) * f
            return {
                'location': anchor
                - Z * (31.0 + 2.74 * smooth(-0.27, 0.0, u) + 3856.0 * v * v)
                - X * 136.0 * v * v,
                'scale': (r, r, r * (1.0 + 0.69 * bell(u, 0.0, 0.067))),
            }

        take.animate(ob, drip)
    # A single ray floret from the high gust lands in the tea. Its final
    # orientation is level with the waterline. The last two ripples rock it.
    fall = Path(
        [
            (165.71, 1306.0, -316.0, 1667.0, 0.8, 0.2, 0.0),
            (167.95, 1161.0, -177.0, 1128.0, 7.1, -3.2, 1.46),
            (169.123, 909.0, 18.0, 911.0, 12.3, -0.46, 2.8),
            (169.714, 721.0, 114.0, 846.0, 16.1, 0.161, 3.55),
            (170.27, 673.0, 134.0, 751.0, 17.83, 1.48, 4.77),
            (170.747, 568.0, 208.0, 718.0, 20.95, 2.33, 5.3),
            (171.242, 486.0, 217.0, 634.0, 23.7, 0.382, 5.867),
            (171.71, 519.0, 228.0, 527.0, 24.94, -0.56, 5.474),
            (172.13, 457.0, 212.0, 492.0, 25.132, 0.0, 5.641),
            (172.24, 455.0, 213.0, 490.83, 25.119, 0.042, 5.676),
            (172.39, 453.0, 215.0, 491.566, 25.14, -0.027, 5.71),
            (173.0, 446.0, 219.0, 491.47, 25.132, 0.0, 5.857),
            (174.37, 441.0, 224.0, 491.47, 25.132, 0.0, 5.962),
            (180.0, 441.0, 224.0, 491.47, 25.132, 0.0, 5.962),
        ]
    )
    last = link("One last petal", limbs.ligule(take, 123), root, scale=(1.316,) * 3)

    def settle(t):
        x, y, z, a, b, c = fall(t)
        return dict(location=(x, y, z), rotation_euler=(a, b, c))

    take.animate(last, settle, step=0.5)


def tea(take, root):
    """Quiet punctuation, now in real time. Five-centimetre splashes on the tea."""
    rng = Random(31514)
    water = mat.spindrift()
    impacts = [(-21.0, 13.0, 1.41), (-7.0, -24.0, 1.61), (14.0, 16.0, 2.233), (16.0, -12.0, 1.87)]
    for j, ((t, _), (x, y, r)) in enumerate(zip(TEA, impacts)):
        p = V((x, y, 57.38))
        incoming = oval("Drop | Tea", p, (r,) * 3, mat.water(), root, detail=16)

        def arrive(when):
            u = when - t
            v = min(0.0, u)
            s = r * (1.0001 - smooth(0.0, 0.017, u))
            return dict(location=p + V((-325.0, 53.0, -2416.0)) * v, scale=(s, s, s * 1.17))

        take.animate(incoming, arrive, step=0.5)
        for n in range(9 if j == 2 else 5):
            child = oval("Silver | Tea", p, (1.0,) * 3, water, root, detail=10)
            a = rng.uniform(0.0, tau)
            dz = rng.uniform(339.0, 613.0) * (1.18 if j == 2 else 0.78)
            velocity = Z * dz + (X * cos(a) + Y * sin(a)) * rng.uniform(37.0, 128.0)
            radius = rng.uniform(0.63, 1.43)

            def splash(when):
                u = max(0.0, min(0.31, when - t))
                delta = velocity * u - Z * 3911.0 * u * u
                s = 0.0001 + radius * smooth(0.0, 0.018, u) * smooth(0.0, 1.73, delta.z)
                return dict(location=p + delta, scale=(s, s, s * 1.461))

            take.animate(child, splash, step=0.5)


def light(take):
    """Light through an opening in the canopy travels across the wet wood."""
    lamp = optics.lamp(
        "Sunset | Under the trees",
        (0.0, 356.0, 418.0),
        (0.86, 0.54, 0.296),
        (1.0, 0.626, 0.266),
        0.0,
        164.0,
        1920.0,
        0.42,
    )
    warm = optics.lamp(
        "Kitchen | Return",
        (-696.0, 194.0, 424.0),
        (-0.37, 0.89, 0.427),
        (1.0, 0.504, 0.169),
        0.0,
        918.0,
        1652.0,
        0.72,
    )
    frames = [frame(i) for i in (168.08, 169.4, 170.11, 170.61, 171.84, 173.611, 175.0)]
    take.write(
        lamp.data,
        frames,
        {"energy": [0.0, 11200000.0, 22300000.0, 28400000.0, 32100000.0, 38600000.0, 44700000.0]},
    )
    take.write(
        warm.data, frames, {"energy": [0.0, 0.0, 4510000.0, 8710000.0, 9360000.0, 9271000.0, 9271000.0]}
    )


def last_gust(root, cup):
    take = Take(frame(165.91), frame(175.33))
    gather(take, root)
    tea(take, cup)
    light(take)
