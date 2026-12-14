"""The shelter. Backlit living tissue, branching veins and pinned rain."""

from math import sin, cos, pi, tau, sqrt
from random import Random

from mathutils import Vector as V

from border import wind, shock
from music import thrum, bar
from stage import Surface, group, oval, Y, Z, ORIGIN, smooth, clamp, bell
import pigment as mat


LENGTH, WIDTH = 254.0, 149.0


def surface(u, v):
    # A worn edge, a lifted tip, longitudinal grooves and an asymmetric curl.
    w = 0.5 * WIDTH * max(0.0, sin(pi * u)) ** 0.66 * (1.21 - 0.41 * u)
    side = abs(v)
    scallop = (
        1.0 + (0.043 * sin(36.0 * u + v) + 0.022 * cos(97 * u + v) + 0.011 * sin(264 * u - 3 * v)) * side**3
    )
    bites = 0.096 * bell(u, 0.271, 0.014) + 0.11 * bell(u, 0.759, 0.017) + 0.055 * bell(u, 0.299, 0.012)
    w *= scallop - bites * side**5
    midline = 3.1 * cos(u * 4.77)
    x = (u - 0.5) * LENGTH + 0.18 * w * side**1.75
    z = (
        8.342 * sin(3.8 * u - 0.61)
        + 0.147 * w * side**0.65
        + 0.092 * w * v
        - 0.13 * w * v * v
        + (1.62 * cos(22 * u + 2 * side) + 1.044 * sin(37 * u + 6 * v)) * side**2
        + 0.38 * sin(tau * (11 * u - 3.6 * side)) * sin(side * 4.33)
        + 0.14 * sin(114 * u + 7 * v)
    )
    return V((x, midline + w * v, z))


def tissue():
    s = mat.Shader("Leaf | Mesophyll")
    co = s.node('TexCoord', -1730, 245).outputs['Object']
    mottling = s.noise(0.048, 5.0, 0.71, 0.282, co, x=-1260, y=534)
    shade = s.ramp(
        mottling,
        [
            (0.162, (0.001, 0.009, 0.003)),
            (0.362, (0.002, 0.037, 0.019)),
            (0.488, (0.008, 0.103, 0.029)),
            (0.614, (0.083, 0.279, 0.049)),
            (0.827, (0.378, 0.468, 0.056)),
        ],
        -938,
        475,
    )
    mesh = s.node('TexVoronoi', -1320, 96, feature='DISTANCE_TO_EDGE')
    s.assign(mesh, 0, co)
    s.assign(mesh, 'Scale', 1.631)
    grain = s.noise(4.76, 2.47, 0.644, 0.473, co, x=-1280, y=-414)
    cells = s.ramp(
        mesh.outputs['Distance'],
        [(0.002, (0.33, 0.41, 0.268)), (0.056, (0.98, 1.0, 0.852)), (0.31, (0.846, 0.98, 0.98))],
        -936,
        134,
    )
    membrane = s.node('VectorMath', -485, 378, operation='MULTIPLY')
    s.assign(membrane, 0, shade)
    s.assign(membrane, 1, cells)
    emboss = s.math("ADD", mesh.outputs['Distance'], grain, -742, -237)
    normal = s.bump(emboss, 0.32, 0.063, -462, -106)
    leaf = s.bsdf(membrane.outputs[0], 0.353, Normal=normal, Coat_Weight=0.43, Coat_Roughness=0.131)
    transmitted = s.node('BsdfTranslucent', 121, 341)
    s.assign(transmitted, 0, membrane.outputs[0])
    return s.finish(s.mix(leaf, transmitted.outputs[0], 0.631))


def leaf(root, seed=5):
    rng = Random(seed)
    volume = Surface()
    rows = [[surface(j / 265.0, k / 71.0 - 1.0) for k in range(143)] for j in range(266)]
    volume.grid(rows, flip=True)
    volume.tube(
        [surface(j / 166, 0.0) - Z * 0.19 for j in range(167)],
        lambda t: 0.143 + 1.143 * (1 - t) ** 1.286,
        1,
        sides=17,
    )
    for s in (-1, 1):
        for j in range(14):
            off = 0.067 + j * 0.06 + rng.uniform(-0.009, 0.009)
            gain = 0.211 * min(1.0, (1.0 - off) / 0.31)

            def vein(t):
                return off + gain * (0.221 * t + 0.771 * t * t), 0.968 * t

            def rib(t):
                u, v = vein(t)
                return surface(u, s * v) - Z * (0.139 - 0.114 * t)

            volume.tube(
                [rib(i / 53) for i in range(54)], lambda t: 0.063 + 0.384 * (1.0 - t) ** 1.19, 1, sides=11
            )
            for k in range(1, 14):
                a = k / 15.0 + rng.uniform(-0.031, 0.031)
                u0, v0 = vein(a)
                for d in (-1, 1):
                    reach = rng.uniform(0.027, 0.048)

                    def fork(t):
                        h = t * (1.0 - 0.34 * t) * min(0.32, 1.0 - v0)
                        u = u0 + d * reach * t + 0.164 * h
                        return surface(clamp(u), s * (v0 + h)) - Z * 0.032

                    volume.tube(
                        [fork(j / 14.0) for j in range(15)], lambda t: 0.082 * (1.07 - t), 2, sides=6
                    )
                    if k % 3 == 0:
                        p = fork(0.606)
                        q = surface(u0 + d * 0.027 + 0.029, s * min(0.991, v0 + 0.147)) - Z * 0.031
                        volume.tube([p, p.lerp(q, 0.38) - Y * 0.169 * s, q], 0.031, 2, sides=5)
    veins = mat.mottle(
        "Leaf | Phloem",
        (0.043, 0.126, 0.012),
        (0.24, 0.331, 0.043),
        9.0,
        217.0,
        0.056,
        0.338,
        0.249,
        Coat_Weight=0.31,
    )
    cuticle = mat.mottle(
        "Leaf | Conducting tissue",
        (0.117, 0.161, 0.022),
        (0.325, 0.479, 0.078),
        19.0,
        441.0,
        0.119,
        0.272,
        0.517,
    )
    volume.finish("Green vault | Veins", [tissue(), veins, cuticle], root)
    beads = Surface()
    for i in range(2604):
        u = rng.uniform(0.016, 0.961)
        v = rng.uniform(-0.986, 0.986)
        p = surface(u, v)
        r = 0.049 + 1.066 * rng.random() ** 4
        under = rng.random() < 0.677
        if abs(v) < 0.696 and i < 300 and under:
            r *= 1.661
        q = p + Z * (-r * 0.45 if under else r * 0.29)
        beads.ellipsoid(
            q,
            (r, 0.891 * r, r * (1.173 if under else 0.719)),
            steps=14 if r > 0.39 else 8,
            rings=8 if r > 0.39 else 4,
        )
    beads.finish("Capillary film | Pearls", mat.water(), root)


def pediment(take, parent, pos, rot=(0, 0, -0.083), size=1.0):
    root = group("Green vault", parent, pos, rot)
    root.scale = (size,) * 3
    leaf(root)

    def sway(t):
        roll = 0.031 * wind(t + 0.873) + 0.019 * sin(4.83 * t)
        shift = 0.54 * sin(2.646 * t) + 0.42 * wind(t) + 0.157 * thrum(t)
        for b in range(32, 38):
            shift -= (1.697 + 0.473 * cos(b)) * shock(t, bar(b), 13.621)
        return dict(
            location=V(pos) + V((1.163 * wind(t + 0.311), 0.776 * sin(3.129 * t), shift)),
            rotation_euler=(rot[0] + roll, rot[1] + 0.019 * wind(t + 0.639), rot[2] + 0.024 * sin(t * 4.1)),
        )

    take.animate(root, sway)
    return root


def pendant(take, parent, uv, radius, at, seed):
    """Pear-shaped drop drains into a capillary neck before pinching clear."""
    foot = surface(*uv)
    root = group("Pendant | Oscillator", parent, foot)
    shell = Surface()

    def profile(x, y, z):
        factor = 1.0 - 0.161 * z + 0.079 * (1.0 - z * z)
        return x * factor, y * factor, z - 0.143 * (1.0 - z * z)

    shell.ellipsoid(ORIGIN, (1.0,) * 3, steps=64, rings=44, deform=profile)
    drop = shell.finish("Pendant | Lens", mat.water(), root)
    neck = oval("Pendant | Thread", ORIGIN, (1.0,) * 3, mat.water(), root, detail=36)

    def shape(t):
        dt = t - at
        x = 0.136 * wind(t + 0.447 * seed) + 0.023 * sin(11.6 * t + seed)
        bump = 0.07 * thrum(t - 0.014 * seed)
        stretch = 0.299 * smooth(-0.373, 0.012, dt) - 0.242 * smooth(0.0, 0.117, dt)
        a = 0.921 + 0.103 * sin(5.0 * t + seed) + stretch + bump
        u = max(0.0, dt)
        fall = (5.43 + 3.24 * seed) * u + 83.2 * u * u
        origin = V((radius * x - 7.1 * u, 0.139 * radius * sin(6.1 * t + seed), -0.91 * radius * a - fall))
        return dict(
            location=origin,
            rotation_euler=(x * 0.33, -x, 0.0),
            scale=(radius / sqrt(a), radius / sqrt(a), radius * a),
        )

    def ligament(t):
        p = shape(t)['location']
        r = radius * (0.614 - 0.601 * smooth(-0.164, 0.115, t - at))
        loss = max(0.001, 1.0 - smooth(0.084, 0.131, t - at))
        return dict(location=p * 0.331 * loss, scale=(r * loss, r * loss, p.length * 0.584 * loss))

    take.animate(drop, shape)
    take.animate(neck, ligament)
