"""Bombus terrestris, a returning worker. Local +X is forward, +Z dorsal."""

from math import cos, sin, pi, tau, exp, sqrt, radians
from random import Random
from dataclasses import dataclass

from mathutils import Vector as V, Euler, Quaternion

import pigment as mat
import cornea
import membrane
from stage import (
    X,
    Y,
    Z,
    ORIGIN,
    Surface,
    group,
    oval,
    strands,
    bezier,
    basis,
    unit_vector,
    mix,
    smooth,
    clamp,
    stable_quaternions,
)
from music import bar, seconds

HEAD = V((4.32, 0, -0.27))
BELLY = V((-4.90, 0, -0.55))
CORNEA = cornea.CENTER
EYE = HEAD + CORNEA + V((0.29, -0.56, 0))


@dataclass(frozen=True)
class Pose:
    position: V
    bank: float = 0
    pitch: float = 9
    yaw: float = 0
    reach: float = 0
    power: float = 1
    look: float = 0
    right_stall: float = 0

    def wing(self, t, side):
        q = wing_rotation(t, side, self.power)
        if self.right_stall and side < 0:
            deflected = Quaternion(Z, -0.763) @ Quaternion(X, 0.364) @ Quaternion(Y, -0.169)
            return q.slerp(deflected, self.right_stall)
        return q

    @property
    def attitude(self):
        return Euler(tuple(map(radians, (self.bank, -self.pitch, self.yaw))), 'XYZ').to_quaternion()

    def point(self, local):
        return self.position + self.attitude @ V(local)


def stroke(t):
    """Integrated phase in a high-speed shot. No folding 175 Hz into a 24 Hz clock."""
    u = t - bar(85) - 0.86
    return tau * (5.62 * u + 0.28 * sin(3.7 * u) + 0.072 * sin(7 * u) + 0.19 * sin(0.86 * u))


def colors():
    return [
        mat.pile(
            "Velvet | Coal", (0.0006, 0.0002, 0.00012), (0.004, 0.0024, 0.0018), (0.045, 0.020, 0.008), 0.43
        ),
        mat.pile("Velvet | Ochre", (0.12, 0.022, 0.001), (0.86, 0.27, 0.006), (1.0, 0.64, 0.115), 0.46),
        mat.pile(
            "Velvet | Buttermilk", (0.062, 0.041, 0.018), (0.57, 0.48, 0.36), (0.95, 0.89, 0.81), 0.48
        ),
        mat.pile("Velvet | Umber", (0.008, 0.003, 0.001), (0.094, 0.053, 0.021), (0.37, 0.23, 0.105)),
    ]


def grains():
    return [
        mat.mottle(
            'Pollen | Saffron',
            (0.49, 0.078, 0.001),
            (1.0, 0.44, 0.007),
            29,
            105,
            0.013,
            0.53,
            Sheen_Weight=0.13,
        ),
        mat.solid('Pollen | Apricot', (0.98, 0.224, 0.004), 0.6),
        mat.solid('Pollen | Custard', (1.0, 0.59, 0.039), 0.48),
    ]


def abdomen(x, y, z):
    # The six visible tergites overlap. Pull the last one down and inward.
    fold = (x + 0.97) * 3.12
    rim = 1.0 - 0.025 * exp(-(((fold - round(fold) + 0.03) / 0.079) ** 2))
    return (x, y * (1 + 0.20 * x) * rim, z * rim * (1 + 0.145 * x) - 0.087 * x * x)


def face(x, y, z):
    return (x - 0.155 * z, y * (1 + 0.122 * z), z)


def groom(part, parent, radii, count, seed, wet):
    """Generate guard hairs, undercoat and clumps with common, wind-combed tips."""
    rng = Random(seed)
    materials = colors()
    bundles = [[] for _ in materials]
    widths = [[] for _ in materials]
    dew, dust = Surface(), Surface()
    for _ in range(count):
        n = unit_vector(rng)
        x, y, z = n
        if part == 'Abdomen':
            xyz = abdomen(x, y, z)
            # T2 band, then dark tergites and the worker's pale tail.
            edge = x + 0.105 * z + rng.gauss(0, 0.023)
            pigment = 2 if edge < -0.58 else 1 if -0.58 <= edge < -0.50 or 0.10 < edge < 0.56 else 0
            length = 0.59 + 0.18 * z + 0.09 * sin(x * 19.0) + 0.12 * max(-x, 0)
            rake = 1.27
        elif part == 'Thorax':
            xyz = (x, y, z)
            edge = x + 0.23 * z + rng.gauss(0, 0.048)
            pigment = 1 if edge > 0.108 else 0
            if z < -0.43 and rng.random() < 0.63:
                pigment = 3
            length = 0.775 + 0.22 * z + 0.048 * sin(y * 22 + sin(z * 13)) * sin(24 * x)
            if (x + 0.11) ** 2 + (z - 0.49) ** 2 < 0.107:
                length *= 0.32
            rake = 0.74
        else:
            xyz = face(x, y, z)
            # Keep the eye, labrum and antennal sockets clean.
            if ((x - 0.44) / 0.475) ** 2 + ((abs(y) - 0.745) / 0.45) ** 2 + (
                (z - 0.07) / 0.625
            ) ** 2 < 0.96:
                continue
            if x > 0.57 and z < -0.17:
                continue
            pigment = 0 if rng.random() > 0.09 else 3
            if z > 0.49 and x < 0.0 and rng.random() < 0.32:
                pigment = 1
            length = 0.25 + 0.21 * max(z, 0) + 0.14 * max(-x, 0)
            rake = 0.48
        base = V(tuple(a * b for a, b in zip(xyz, radii)))
        n = V(tuple(a / b for a, b in zip(n, radii))).normalized()
        if part == 'Abdomen':
            n.x -= 0.14
            n.normalize()
        u, v = basis(n)
        growth = -X * rake - Z * (0.19 - 0.10 * z)
        growth -= n * growth.dot(n)
        tilt = growth + u * rng.gauss(0, 0.22) + v * rng.gauss(0, 0.21)
        length *= clamp(rng.gauss(0.93, 0.21), 0.33, 1.5)
        guard = rng.random() < 0.12
        if guard:
            length *= 1.29
        # At a wet patch neighbouring filaments are drawn into the same point.
        tuft = wet * (0.68 + 0.26 * sin(8 * x + 7 * z) * cos(6 * y))
        leader = (n * (1 - 0.22 * tuft) + tilt).normalized()
        tip = base + leader * length
        mid = base + (leader + n * 0.54) * (0.41 * length)
        bend = u * rng.gauss(0, 0.035) + v * rng.gauss(0, 0.038)
        w = rng.uniform(0.0044, 0.0095) * (0.75 if part == 'Mask' else 1.0)
        for i in range(rng.choice((2, 3, 4, 5))):
            off = u * rng.gauss(0, 0.038) + v * rng.gauss(0, 0.039)
            splay = (u * rng.gauss(0, 0.095) + v * rng.gauss(0, 0.11)) * (1 - tuft)
            end = tip + off * (1 - tuft) + splay + leader * rng.gauss(0, 0.07)
            strand = [base + off - n * 0.038, mid + off * 0.73 + bend, end.lerp(mid, 0.29) + bend, end]
            bundles[pigment].append(strand)
            root = w * rng.uniform(0.79, 1.28)
            widths[pigment].append((root, root * 0.89, root * 0.54, root * 0.078))
        if z > -0.48 and rng.random() < (0.019 if part != 'Mask' else 0.006) * wet:
            r = 0.038 + 0.165 * rng.random() ** 2
            surface = base + n * (0.49 * length + 0.235 * (1 - max(-z, 0))) + growth * 0.21
            center = surface + n * r * 0.43
            dew.ellipsoid(center, (r, r, r * 0.98), steps=16, rings=10)
            # Surface tension gathers a few of the longest hairs into the meniscus.
            # These also keep the highest droplets attached when seen in silhouette.
            for tangent in (u, -u, v):
                stem = base + tangent * 0.096 - n * 0.049
                joint = stem.lerp(center, 0.49) + n * 0.053 + bend
                bundles[pigment].append(
                    [stem, joint, joint.lerp(center, 0.716), center + tangent * r * 0.41]
                )
                widths[pigment].append((w * 1.31, w * 1.21, w * 1.02, w * 0.57))
        if rng.random() < (0.017 if part != 'Abdomen' else 0.006):
            r = rng.uniform(0.013, 0.044)
            dust.ellipsoid(tip - n * 0.06, (r, r * 0.93, r * 1.07), rng.randrange(3), 7, 4)
    for i, pack in enumerate(bundles):
        if pack:
            strands(part + ' | ' + materials[i].name.split()[-1], pack, widths[i], materials[i], parent)
    if dew.v:
        dew.finish(part + ' | Capillary beads', mat.water(), parent)
    dust.finish(part + ' | Loose pollen', grains(), parent)


def swivel(t, p):
    return (
        radians(-p.bank * 0.57),
        radians(p.pitch * 0.61) - 0.035 * cos(6 * t) + 0.105 * p.reach,
        radians(p.look) + 0.044 * sin(4 * t),
    )


def antenna_socket(side):
    return V((1.633, side * 0.51, 0.545))


def antenna_hinge(side):
    return V((1.21, side * 0.85, 0.98))


def antenna_tip(side):
    return antenna_hinge(side) + V((2.70, side * 1.26, -1.08))


def sensing(t, pose, side):
    return Euler(
        (
            0.07 * sin(17 * t + side),
            -0.14 * sin(3.6 * t + side) + 0.059 * sin(15 * t + side) - 0.17 * pose.reach,
            side * (0.09 * cos(4.3 * t + side) + 0.13 * pose.reach),
        )
    )


def head(take, body, poses, wet, feel):
    root = group("02.1 | Head swivel", body, HEAD)
    black = mat.cuticle("Chitin | Midnight")
    horn = mat.cuticle("Chitin | Horn", True)
    r = (1.94, 2.18, 2.06)
    shell = Surface()
    shell.ellipsoid(ORIGIN, r, steps=72, rings=48, deform=face)
    shell.finish("Frons", black, root)
    groom('Mask', root, r, 3940, 44, wet)
    brow(root, wet)
    for sign in (-1, 1):
        pos = cornea.center(sign)
        angle = cornea.seat(sign)
        oval('Orbital rim', pos * 0.973, (0.976, 0.73, 1.535), black, root, angle, 64)
        cornea.eye(root, sign, wet)
        jaw = Surface()
        jaw.tube(
            bezier(
                [
                    (1.12, sign * 0.82, -1.07),
                    (1.48, sign * 0.73, -1.81),
                    (2.15, sign * 0.44, -2.12),
                    (1.75, sign * 0.06, -2.17),
                ]
            ),
            lambda u: 0.30 * (1 - u) ** 0.72 + 0.023,
            sides=14,
            flatten=0.74,
        )
        jaw.finish("Mandible", horn, root)
        socket = antenna_socket(sign)
        oval("Torulus", socket, (0.237, 0.21, 0.196), horn, root)
        scape = group("Scape", root, socket)
        hinge = antenna_hinge(sign)
        scape_hairs(scape, hinge, sign)
        feeler = Surface()
        feeler.tube([ORIGIN, hinge * 0.18, hinge * 0.83, hinge], lambda t: 0.084 + 0.025 * t, sides=12)
        feeler.ellipsoid(hinge, (0.128, 0.115, 0.125))
        feeler.finish("Antennal shaft", black, scape)
        flag = Surface()
        chain = bezier(
            [(0, 0, 0), (1.0, sign * 0.29, 0.01), (2.03, sign * 1.11, -0.46), antenna_tip(sign) - hinge], 30
        )
        for k in range(10):
            x, y = k * 3, k * 3 + 3
            flag.tube(chain[x : y + 1], lambda u: (0.084 + 0.012 * sin(pi * u)) * (1 - 0.023 * k), sides=10)
        flag.ellipsoid(chain[-1], (0.075, 0.075, 0.078))
        flag.finish('Flagellum', black, scape, hinge)

        def antenna(t):
            free = sensing(t, poses(t), sign)
            if feel:
                return {'rotation_quaternion': feel(t, sign, free.to_quaternion())}
            return {'rotation_euler': free}

        if feel:
            scape.rotation_mode = 'QUATERNION'
        take.animate(scape, antenna, step=0.5 if feel else 1.0)
    for x, y in [(0, -0.5), (0, 0.5), (0.43, 0)]:
        oval("Ocellus", (x, y, 2.018), (0.15, 0.162, 0.126), mat.eye(), root, detail=24)
    shield(root)
    oval("Labrum", (1.805, 0, -1.44), (0.25, 0.40, 0.31), horn, root)

    def gaze(t):
        return {'rotation_euler': swivel(t, poses(t))}

    take.animate(root, gaze)
    return root


def load_center(start, end, s):
    return start.lerp(end, 0.54) + V((0, s * 0.41, 0.02))


def pollen_basket(root, s, start, end, close=None):
    rng = Random(151 + s)
    # The outer face of the broadened tibia carries a compact loaf of pollen.
    center = load_center(start, end, s)
    q = X.rotation_difference((end - start).normalized())
    size = V((1.52, 0.59, 0.771)) * (1.0 if s < 0 else 0.91)

    def lobe(x, y, z):
        k = 1 + 0.056 * sin(10 * x + 6 * z) + 0.028 * cos(16 * x + 9 * y + 11 * z) - 0.21 * x**4
        return (x, y * k, z * k + 0.1 * x)

    load = Surface()
    load.ellipsoid(ORIGIN, size, steps=56, rings=34, deform=lobe)
    for _ in range(1160):
        u = unit_vector(rng)
        v = V(lobe(*u))
        pos = V((v.x * size.x, v.y * size.y, v.z * size.z))
        r = rng.uniform(0.026, 0.083)
        radii = (r, r * rng.uniform(0.8, 1.12), r)
        slot = rng.choices([0, 1, 2], [7, 3, 1])[0]
        if close and s < 0 and close(load, pos, radii, slot, q):
            continue
        load.ellipsoid(pos, radii, slot, 7, 4)
    load.finish("Corbicula | Pollen", grains(), root, center, q)


def stance(hip, knee, tip, target, side, pair):
    """Plant the claw using a two-segment chain and an outward knee pole."""
    femur, shank = knee - hip, tip - knee
    a, b = femur.length, shank.length
    ray = target - hip
    d = clamp(ray.length, abs(a - b) + 0.001, a + b - 0.001)
    ray.normalize()
    along = (a * a - b * b + d * d) / (2.0 * d)
    pole = V(([1.17, 0.2, -0.21][pair], side * 0.92, 0.74))
    pole = (pole - ray * ray.dot(pole)).normalized()
    elbow = ray * along + pole * sqrt(max(0.0, a * a - along * along))
    upper = femur.rotation_difference(elbow)
    lower = shank.rotation_difference(ray * d - elbow)
    return upper, upper.inverted() @ lower


def leg_points(s, j):
    # Hip, knee, ankle and distal tarsus positions at cruising attitude.
    plans = [
        [
            (2.09, 1.03, -1.5),
            (3.31, 1.41, -2.14),
            (2.32, 1.51, -3.14),
            (1.46, 1.64, -3.49),
            (0.81, 1.54, -3.70),
        ],
        [
            (0.61, 1.35, -1.81),
            (0.19, 2.65, -2.01),
            (-1.35, 2.34, -2.98),
            (-2.49, 2.17, -3.62),
            (-3.14, 2.04, -3.81),
        ],
        [
            (-1.73, 1.44, -1.48),
            (-2.44, 2.91, -1.27),
            (-5.71, 3.06, -2.28),
            (-7.38, 2.60, -3.35),
            (-8.52, 2.10, -3.78),
        ],
    ]
    return [V((x, y * s, z)) for x, y, z in plans[j]]


def joints(t, ext, s, j):
    hip = (
        s * (0.105 * ext + 0.062 * sin(t * 5 + j + s)),
        [0.61, -0.54, -0.285][j] * ext + 0.039 * sin(t * 10 + j + s) + 0.013 * sin(t * 23 + j),
        s * (0.092 * ext + 0.046 * sin(t * 7 + j)),
    )
    knee = (
        s * 0.061 * sin(t * 8 + s + j),
        -[1.79, 0.48, 0.245][j] * ext + 0.053 * cos(6.4 * t + j + s),
        0.0,
    )
    return hip, knee


def basket(t, p, s=-1):
    """World space, sharing the two animated joints with the corresponding hindleg."""
    hip, knee, ankle = leg_points(s, 2)[:3]
    a, b = (Euler(r).to_quaternion() for r in joints(t, p.reach, s, 2))
    joint = p.point(hip + a @ (knee - hip))
    frame = p.attitude @ a @ b
    return joint + frame @ load_center(ORIGIN, ankle - knee, s), frame


def legs(take, body, poses, footwork=None, close=None, loaded=True):
    mats = [mat.cuticle("Chitin | Midnight"), mat.cuticle("Chitin | Horn", True)]
    for s in (-1, 1):
        for j in range(3):
            rng = Random(135 + j + s)
            pts = leg_points(s, j)
            hip = group(["Foreleg", "Midleg", "Hindleg"][j], body, pts[0])
            knee = group("Tibial hinge", hip, pts[1] - pts[0])
            limb, shin = Surface(), Surface()
            for i in range(4):
                geo = limb if i == 0 else shin
                a = pts[i] - pts[0 if i == 0 else 1]
                b = pts[i + 1] - pts[0 if i == 0 else 1]
                heaviest = j == 2 and i == 1
                r = [0.27, 0.183, 0.116, 0.068][i] * (1 + j * 0.14)
                if heaviest:
                    r = 0.492
                tang = (b - a).normalized()
                u, v = basis(tang)
                bend = V((0, s * 0.045, 0.106))
                nodes = [a.lerp(b, k / 12) + bend * sin(pi * k / 12) for k in range(13)]

                def shape(t):
                    return r * (0.76 + 0.37 * sin(pi * t) + (0.4 * t if heaviest else 0))

                geo.tube(nodes, shape, int(i > 1), sides=15, flatten=0.65 if heaviest else 1)
                geo.ellipsoid(a, (r * 0.805,) * 3, int(i > 1))
                if i == 3:
                    for k in (3, 6, 9, 12):
                        geo.ellipsoid(nodes[k], (r * 1.17,) * 3, 1, steps=9, rings=6)
                for _ in range([67, 126, 72, 18][i]):
                    t, rot = rng.random(), rng.random() * tau
                    n = u * cos(rot) + v * sin(rot)
                    p = a.lerp(b, t) + bend * sin(pi * t) + n * shape(t) * 0.76
                    q = p + (n * 0.72 + tang * 0.76) * rng.uniform(0.12, 0.44)
                    geo.tube(
                        [p, p.lerp(q, 0.58) + n * 0.035, q],
                        lambda t: 0.016 * (1.03 - t),
                        int(rng.random() < 0.3),
                        sides=4,
                        cap=False,
                    )
            tip = pts[-1] - pts[1]
            for d in (-1, 1):
                shin.tube(
                    [tip, tip + V((-0.14, 0.07 * d, -0.095)), tip + V((-0.102, 0.11 * d, -0.18))],
                    lambda t: 0.044 * (1.07 - t),
                    1,
                )
            limb.finish("Coxa & femur", mats, hip)
            shin.finish("Tibia, tarsi & claws", mats, knee)
            if j == 2 and loaded:
                pollen_basket(knee, s, ORIGIN, pts[2] - pts[1], close)

            def hip_pose(t):
                return {'rotation_euler': joints(t, poses(t).reach, s, j)[0]}

            def knee_pose(t):
                return {'rotation_euler': joints(t, poses(t).reach, s, j)[1]}

            if footwork is None:
                take.animate(hip, hip_pose)
                take.animate(knee, knee_pose)
            else:
                top, lower = [], []
                frames = take.frames(0.5)
                for f in frames:
                    t = seconds(f)
                    pose = poses(t)
                    weight, claw = footwork(t, pose, s, j)
                    a = Euler(hip_pose(t)['rotation_euler']).to_quaternion()
                    b = Euler(knee_pose(t)['rotation_euler']).to_quaternion()
                    if weight:
                        u, v = stance(pts[0], pts[1], pts[-1], claw, s, j)
                        a, b = a.slerp(u, weight), b.slerp(v, weight)
                    top.append(a)
                    lower.append(b)
                for bone, samples in [(hip, top), (knee, lower)]:
                    bone.rotation_mode = 'QUATERNION'
                    take.write(bone, frames, {'rotation_quaternion': stable_quaternions(samples)})


def wing_rotation(t, s, power=1.0):
    phase = stroke(t) + s * 0.042
    sweep = mix(1.47, 0.442 + 0.886 * cos(phase) + s * 0.07 * sin(t * 4.6), power)
    elevation = mix(-0.036, 0.45 + 0.31 * cos(phase - 0.62), power)
    feather = (-0.137 + 0.675 * sin(phase - 0.32)) * power
    return Quaternion(Z, s * sweep) @ Quaternion(X, s * elevation) @ Quaternion(Y, feather)


def coefficients(t, s, pose):
    return membrane.response(stroke(t) + s * 0.042, pose.power, pose.right_stall if s < 0 else 0.0)


def wing_point(t, s, pose, u, v):
    pivot = V((-0.27, s * 2.15, 1.57))
    flexed = membrane.flex(membrane.point(u, v, s), coefficients(t, s, pose))
    return pose.point(pivot + pose.wing(t, s) @ flexed)


def tip(t, s, pose):
    return wing_point(t, s, pose, 1.0, 0.5)


def wing_pair(take, parent, s, poses):
    """The fore- and hindwings interlock at the trailing edge in flight."""
    hinge = group("Left wing" if s > 0 else "Right wing", parent, (-0.27, s * 2.15, 1.57))
    hinge.rotation_mode = 'QUATERNION'
    materials = [
        mat.membrane(),
        mat.cuticle("Chitin | Horn", True),
        mat.solid("Venation | Amber", (0.14, 0.064, 0.017), 0.28, Coat_Weight=0.22),
        mat.water(),
    ]
    frames = take.frames(0.2)
    states = [(seconds(f), poses(seconds(f))) for f in frames]
    weights = [coefficients(t, s, pose) for t, pose in states]
    for hind in (True, False):
        wing = Surface()

        def surface(u, v):
            return membrane.point(u, v, s, hind)

        wing.grid([[surface(i / 60, j / 12) for j in range(13)] for i in range(61)], 0, flip=s > 0)

        def vein(path, width, slot=1):
            nodes = []
            for a, b in zip(path, path[1:]):
                n = max(3, int(49 * abs(b[0] - a[0])))
                nodes += [surface(mix(a[0], b[0], k / n), mix(a[1], b[1], k / n)) for k in range(n)]
            nodes.append(surface(*path[-1]))
            wing.tube(nodes, lambda t: width * (1 - 0.63 * t), slot, sides=6, cap=False)

        vein([(0.0, 0.0), (1.0, 0.0)], 0.053)
        vein([(0.0, 1.0), (1.0, 1.0)], 0.023, 2)
        vein([(0.0, 0.29), (0.34, 0.25), (0.63, 0.19), (0.82, 0.19), (0.956, 0.095)], 0.037)
        vein([(0.0, 0.59), (0.36, 0.54), (0.54, 0.63), (0.715, 0.54), (0.878, 0.43), (0.96, 0.095)], 0.034)
        vein([(0.04, 0.82), (0.28, 0.78), (0.5, 0.815), (0.658, 0.85), (0.795, 1.0)], 0.024)
        vein([(0.34, 0.25), (0.36, 0.54), (0.28, 0.78), (0.32, 1.0)], 0.022)
        vein([(0.54, 0.63), (0.575, 0.33), (0.63, 0.19), (0.655, 0.0)], 0.024)
        if not hind:
            vein([(0.715, 0.54), (0.75, 0.406), (0.74, 0.19), (0.786, 0.0)], 0.022)
            vein([(0.82, 0.19), (0.83, 0.35), (0.878, 0.43), (0.856, 0.67), (0.96, 1.0)], 0.019, 2)
            vein([(0.5, 0.815), (0.54, 0.63)], 0.016, 2)
            vein([(0.658, 0.85), (0.695, 0.69), (0.715, 0.54)], 0.021, 2)
            vein([(0.12, 0.28), (0.31, 0.12), (0.66, 0)], 0.021, 2)
            wing.ellipsoid(surface(0.693, 0.047), (0.112, 0.408, 0.036), 2, 15, 9)
        membrane.fringe(wing, s, hind)
        obj = wing.finish("Hindwing" if hind else "Forewing", materials, hinge)
        obj.cycles.motion_steps = 3
        membrane.bake(take, obj, frames, weights)
    oval("Tegula", (-0.22, s * 2.25, 1.54), (0.52, 0.359, 0.433), materials[1], parent)
    take.write(
        hinge, frames, {'rotation_quaternion': stable_quaternions([pose.wing(t, s) for t, pose in states])}
    )


def worker(take, poses, wet=1.0, footwork=None, close=None, *, loaded=True, feel=None):
    body = group("02 | Bombus terrestris")
    body.rotation_mode = 'QUATERNION'
    black = mat.cuticle("Chitin | Midnight")
    r = (3.02, 2.796, 2.72)
    oval("Thoracic plates", ORIGIN, r, black, body, detail=72)
    groom('Thorax', body, r, 7900, 42, wet)
    hip = group("Petiole", body, (-1.66, 0, -0.11))
    tail = group("Gaster", hip, BELLY - hip.location)
    r = (4.2, 2.94, 2.80)
    shell = Surface()
    shell.ellipsoid(ORIGIN, r, steps=106, rings=80, deform=abdomen)
    shell.finish("Tergites", black, tail)
    groom('Abdomen', tail, r, 8200, 43, wet)
    head(take, body, poses, wet, feel)
    # Strung along the longer hairs, where they can gather light above the pile.
    for i, (x, y, z, r) in enumerate(
        [
            (1.24, -0.92, 3.17, 0.234),
            (0.88, -1.31, 3.19, 0.117),
            (0.66, -0.44, 3.53, 0.151),
            (1.85, -1.51, 2.54, 0.173),
            (1.97, -0.67, 2.8, 0.113),
            (1.52, 0.63, 3.15, 0.149),
            (-1.23, -2.7, 0.21, 0.164),
            (2.22, -2.36, 0.56, 0.122),
        ]
    ):
        if wet > 0:
            r *= wet**0.45
            oval("Bead %02d" % i, (x, y, z), (r, r, r * 0.99), mat.water(), body, detail=28)
    legs(take, body, poses, footwork, close, loaded)
    for side in (-1, 1):
        wing_pair(take, body, side, poses)
    take.animate(
        hip,
        lambda t: {
            'rotation_euler': (
                0,
                -0.042 + 0.048 * sin(6.3 * t) - 0.16 * poses(t).reach,
                0.047 * sin(4.5 * t) + radians(0.08 * poses(t).bank),
            )
        },
    )
    frames = take.frames()
    path = [poses(seconds(f)) for f in frames]
    take.write(
        body,
        frames,
        {
            'location': [p.position for p in path],
            'rotation_quaternion': stable_quaternions([p.attitude for p in path]),
        },
    )
    return body


def brow(root, wet):
    """Comb up between the scapes and down to either side of the mouth.

    Isolated guard hairs stand proud of the short velvet. Bundles break up at
    their roots and converge again where water has drawn the tips together.
    """
    adhesion = max(0.81, wet)
    rng = Random(9223)
    mats = [
        colors()[0],
        colors()[3],
        mat.pile(
            "Velvet | Cheeks", (0.0016, 0.0009, 0.0003), (0.041, 0.02, 0.01), (0.164, 0.075, 0.021), 0.445
        ),
    ]
    pack, radii = [[] for _ in mats], [[] for _ in mats]
    drops = Surface()
    flecks = Surface()

    def rooted(p, direction, length, slot, curvature, density=3):
        u, v = basis(direction)
        mid = p + direction * length * 0.48 + curvature * length * 0.68
        end = p + direction * length
        w = rng.uniform(0.0021, 0.0059)
        for _ in range(density):
            q = p + rng.gauss(0, 0.016) * u + rng.gauss(0, 0.022) * v
            m = mid.lerp(q, 0.12) + u * rng.gauss(0.0, 0.014) + v * rng.gauss(0.0, 0.012)
            r = end + u * rng.gauss(0.0, 0.022 / adhesion) + v * rng.gauss(0.0, 0.021 / adhesion)
            r += direction * rng.gauss(0, 0.039)
            pack[slot].append([q - X * 0.026, m, m.lerp(r, 0.61) + w * v, r])
            radii[slot].append((w, w * 0.879, w * 0.47, w * 0.027))
        return end

    for j in range(2146):
        side = rng.choice((-1, 1))
        z = rng.uniform(-1.447, 1.927)
        y = side * rng.uniform(0.0, 1.394)
        b = y / (2.18 * (1.0 + 0.122 * z / 2.06))
        h = 1.0 - b * b - (z / 2.06) ** 2
        if h <= 0:
            continue
        x = 1.94 * (sqrt(h) - 0.155 * z / 2.06)
        # The corneal edge and the two antennal sockets.
        if (y * side > 1.12 - 0.237 * max(0.0, 1.0 - abs(z - 0.14))) and (z - 0.12) ** 2 < 1.541:
            continue
        if (y * side - 0.51) ** 2 + (z - 0.545) ** 2 < 0.046:
            continue
        if z < -0.31 and abs(y) < 0.62:
            continue
        pos = V((x, y, z))
        broad = smooth(0.13, 0.93, z)
        guard = rng.random() < 0.144
        size = rng.uniform(0.143, 0.328) * (0.871 + 0.721 * broad) * (1.31 if guard else 1.0)
        span = 0.192 + smooth(0.34, 0.776, abs(y)) * 0.274
        up = (-0.861 if z < 0.037 else 0.613) + 0.317 * broad
        comb = V((0.67, side * span, up))
        comb.x += rng.gauss(0.0, 0.17)
        comb.y += rng.gauss(0.0, 0.222)
        tip = rooted(
            pos,
            comb.normalized(),
            size,
            rng.choice((0, 0, 0, 0, 0, 1, 2, 2)),
            V((0.214, -0.104 * side, 0.044)),
            rng.randint(2, 4),
        )
        if rng.random() < 0.007:
            r = rng.uniform(0.014, 0.046)
            drops.ellipsoid(tip.lerp(pos, 0.21), (r, r, r * 0.98), steps=14, rings=10)
        if rng.random() < 0.011:
            r = rng.uniform(0.009, 0.029)
            flecks.ellipsoid(tip.lerp(pos, 0.343), (r, r, r), rng.randrange(3), 10, 6)
    for s in (-1, 1):
        for _ in range(184):
            a = rng.random()
            p = V((1.902 + 0.114 * sin(a * pi), s * (0.669 * a + 0.087), -1.476 + 0.23 * a * a))
            p.x -= 0.221 * a * a
            advance = V((0.25 + rng.random() * 0.61, 0.41 * s + rng.gauss(0.0, 0.23), -0.97))
            rooted(
                p,
                advance.normalized(),
                rng.uniform(0.129, 0.346),
                rng.choice((1, 2, 0)),
                V((0.17, s * 0.126, 0.0)),
                2,
            )
    for i in range(3):
        strands("Brow | " + mats[i].name, pack[i], radii[i], mats[i], root)
    if drops.v and wet:
        drops.finish("Brow | Mist", mat.water(), root)
    if flecks.v:
        flecks.finish("Brow | Dust", grains(), root)


def shield(root):
    """Two low ridges flanking a shallow groove in the clypeus."""
    hide = mat.mottle(
        "Chitin | Mouth",
        (0.0014, 0.0012, 0.001),
        (0.026, 0.011, 0.005),
        12.0,
        92.0,
        0.021,
        0.341,
        Coat_Weight=0.287,
        Coat_Roughness=0.216,
    )
    mask = Surface()

    def form(x, y, z):
        y *= 1.0 + 0.304 * z
        x += 0.211 * exp(-(((abs(y) - 0.43) / 0.237) ** 2)) * (1.0 - z * z)
        x += 0.047 * sin(y * 17.0 + z * 2.0) + 0.031 * cos(y * 29.0)
        return x, y, z

    mask.ellipsoid(ORIGIN, (0.371, 0.807, 0.744), steps=80, rings=44, deform=form)
    mask.finish("Clypeus", hide, root, rotation=(0.0, -0.174, 0.0), loc=(1.744, 0.0, -0.814))


def scape_hairs(parent, axis, side):
    rng = Random(166 + side)
    u, v = basis(axis)
    pos, rad = [], []
    for j in range(319):
        a = rng.uniform(0.066, 0.97)
        phi = tau * rng.random()
        n = u * cos(phi) + v * sin(phi)
        p = axis * a + n * (0.071 + 0.024 * a)
        d = (axis.normalized() * 0.67 + n * 0.52) * rng.uniform(0.04, 0.111)
        pos.append((p, p + d * 0.477 + n * 0.006, p + d))
        rad.append((0.003, 0.0021, 0.00019))
    strands("Scape | Sensilla", pos, rad, colors()[0], parent)
