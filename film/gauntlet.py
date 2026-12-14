"""Bars 67–74. Behind the ocelli, then four trees come down in the grass."""

from math import sin, cos, radians

from mathutils import Vector as V, Quaternion, Euler

import bee
import botany
from border import Border, shock
import charged
from flight import route, rider, light, downpour
from music import bar
from path import phrase
import rain
from squall import vortices, burst, bow, whip
from stage import link, camera, mix, smooth, X, Y, Z


def aisle(take, start, end, seed, width, direction=1):
    bed = Border(take, seed, 1.731)
    rng = bed.rng
    # Dense, tapering bands with an upwind lean on both sides.
    for side in (-1, 1):
        for i in range(267):
            x = rng.uniform(start - 74.0, end + 114.0)
            y = side * (width + rng.uniform(7.0, 153.0))
            z = rng.uniform(-126.0, -38.0)
            size = rng.uniform(0.794, 1.69) * (1.23 if i % 6 == 0 else 1.0)
            lean = rng.uniform(-0.57, 0.186)
            bed.blade(
                (x, y, z),
                lean,
                -side * rng.uniform(0.054, 0.271),
                rng.uniform(-0.117, 0.131),
                size,
                int(abs(y) < width + 28.0),
                bend=0.124,
            )
        for i in range(48):
            x = rng.uniform(start - 66.0, end + 79.0)
            y = side * (width + rng.uniform(17.0, 141.0))
            z = rng.uniform(-86.0, 91.0)
            bed.spike(
                (x, y, z),
                rng.uniform(-0.619, 0.112),
                -side * 0.117,
                rng.uniform(-0.11, 0.131),
                rng.uniform(0.927, 1.738),
                int(abs(y) < width + 48.0),
                bend=0.096,
            )
        for i in range(26):
            center = (
                rng.uniform(start - 91.0, end + 47.0),
                side * (width + rng.uniform(9.0, 87.0)),
                rng.uniform(-73.0, -21.0),
            )
            bed.leaf(
                center,
                (0.451 * side, rng.uniform(-0.551, 0.303), rng.uniform(-0.11, 0.22)),
                121.0,
                48.0,
                1.66,
                int(i < 3),
                seed=i % 5,
            )
    for j in range(16):
        x = rng.uniform(start - 127.0, end + 193.0)
        bed.leaf(
            (x, rng.uniform(-45.0, 43.0), rng.uniform(-82.0, -41.0)),
            (0.134, 0.172, rng.uniform(-0.174, 0.397)),
            134.0,
            67.0,
            1.051,
            0,
            seed=j % 3,
        )
    for j in range(103):
        s = rng.choice((-1, 1))
        a = rng.uniform(end + 101.0, end + 401.0)
        x = a if direction > 0 else start - a + end
        y = s * (rng.uniform(81.0, 327.0))
        bed.blade(
            (x, y, -114.0), -0.24, -0.113 * s, rng.uniform(-0.2, 0.211), rng.uniform(0.747, 1.862), 0, 0.134
        )
    return bed


def ocelli(take):
    """Run up over the white tail and between the wings, then ride the head."""
    fly = route(
        (67.0, -94.0, 4.0, 3.0, 19.0, 17.0, 16.0),
        (67.41, -69.0, 9.0, 13.0, 31.0, 23.0, 3.0),
        (67.781, -46.0, 2.0, 21.0, -31.0, 14.0, -23.0),
        (68.0, -32.0, -5.0, 26.0, -48.0, 9.0, -25.0),
        (68.39, -9.0, -12.0, 26.7, -16.0, -6.0, -5.0),
        (68.679, 8.0, -11.0, 21.8, 32.0, -13.0, 17.0),
        (68.983, 26.0, -1.0, 15.4, 47.0, -16.0, 31.0),
        (69.279, 44.0, 8.0, 12.8, 33.0, 1.0, 19.0),
        (69.541, 61.0, 9.0, 14.6, -17.0, 8.0, -9.0),
        (69.861, 81.0, 2.0, 16.6, -39.0, 11.0, -24.0),
        (70.0, 90.0, -0.8, 18.11, -26.0, 11.0, -16.0),
        pitch_depth=1.64,
        updraft=0.21,
        gust=0.386,
        ripple=0.931,
        width=0.089,
    )
    guide = phrase(
        # Shoulder the thorax, clear the pile and settle above the forehead.
        (67.0, -37.0, -19.0, 6.7, 6.43, 1.0, 4.73, 32.0, 16.0, 17.0),
        (67.312, -31.0, -7.0, 11.9, 9.84, 2.0, 7.91, 27.0, 13.0, 4.0),
        (67.654, -20.0, -0.3, 11.7, 12.0, -1.0, 3.6, 22.47, 14.0, -14.0),
        (67.981, -11.0, 0.0, 7.62, 14.5, -1.0, 1.24, 18.47, 17.3, -13.0),
        (68.239, -2.0, 0.0, 5.78, 16.0, 0.0, 3.07, 16.8, 19.3, -7.0),
        (68.529, 3.61, 0.0, 2.964, 21.71, 0.0, 2.36, 14.46, 23.0, 0.0),
        (68.964, 4.53, 0.0, 2.26, 21.0, 0.0, 0.72, 14.44, 26.0, 0.0),
        (69.47, 4.86, 0.0, 2.092, 21.0, 0.0, -0.144, 15.63, 26.0, 0.0),
        (70.0, 4.94, 0.0, 2.33, 21.0, 0.0, 0.213, 16.13, 24.0, 0.0),
    )

    def operate(t):
        p = fly(t)
        a = p.position
        dx, dy, dz, ax, ay, az, lens, iris, roll = guide(t)
        attach = smooth(bar(67.61), bar(68.224), t)
        lean = smooth(bar(68.169), bar(68.944), t)
        glide = Quaternion(Z, radians(p.yaw * 0.641 * attach))
        ride = glide @ Quaternion(Y, radians(-p.pitch * 0.871 * attach))
        h = ride @ Quaternion(X, radians(attach * p.bank * 0.781))
        eye = a + h @ V((dx, dy, dz))
        target = a + ride @ V((ax, ay, az))
        gaze = p.attitude @ Euler(bee.swivel(t, p)).to_quaternion()
        head = p.point(bee.HEAD) + gaze @ V((1.137, 0.0, 2.236))
        weight = smooth(bar(68.047), bar(68.529), t)
        eye = eye.lerp(head, weight)
        target = target.lerp(head + gaze @ V((31.0, 0.0, -2.836)), weight)
        lens, iris = mix(lens, 12.6, weight), mix(iris, 106.0, weight)
        d = (target - eye).normalized()
        focus = p.point(bee.BELLY).lerp(p.position, 0.676 * attach)
        focus = focus.lerp(
            eye + d * (mix(31.0 + 14.0 * sin(3.186 * t), 13.417, weight)),
            smooth(bar(67.836), bar(68.427), t),
        )
        return eye, target, lens, focus, iris, radians(roll - p.bank * attach * mix(0.34, 0.734, lean))

    sunlight = (0.961, -0.149, 0.173)
    light((0.0, 0.0, 27.0), sunlight, gold=0.811, sky=0.431, fill=1.312, bright=1.431, silk=0.471)
    charged.shelf(sunlight, 1.06, 0.217)
    camera(take, operate)
    bee.worker(take, fly, 1.392)
    bed = aisle(take, -92.0, 181.0, 4982, 26.0)
    for i, (x, y, z, a, r) in enumerate(
        [
            (-29.0, 23.0, -76.0, -0.12, 1.492),
            (13.0, 7.1, -73.0, 0.077, 1.696),
            (46.0, -19.0, -81.0, -0.13, 1.521),
            (108.0, 16.0, -62.0, 0.077, 1.714),
            (138.0, -16.0, -63.0, -0.081, 1.113),
        ]
    ):
        bed.blade((x, y, z), a, -0.013, -0.14, r, 1, 0.061)
    # Half-fallen leaves give nearby points of reference, alternating with open sky.
    for i, (x, y, z, s, lean, twist) in enumerate(
        [
            (-53.0, 21.0, 17.0, 0.86, -0.29, -0.22),
            (-3.0, 24.0, 31.0, 1.11, -0.45, -0.31),
            (21.0, -34.0, 27.0, 1.31, -0.48, 0.21),
            (56.0, 30.0, 26.0, 1.09, -0.419, -0.33),
            (87.0, -23.0, 16.0, 1.251, -0.476, 0.187),
            (139.0, 24.0, 18.0, 1.127, -0.438, -0.415),
        ]
    ):
        k = link(
            "Blade | Verge", botany.sedge(117 + i), bed.root, (x, y, z), (twist, lean, 0.194), (s,) * 3
        )
        bed.sway(k, 96.0 * s, 0.053)
    for i, (b, x, y, z, r) in enumerate(
        [
            (67.19, -69.0, -14.0, -36.0, 4.16),
            (67.897, -18.0, 9.0, -18.0, 3.41),
            (68.394, 32.0, 4.0, 9.0, 4.431),
            (68.673, 26.0, 24.0, -9.0, 3.613),
            (69.039, 46.0, -9.0, 1.0, 4.74),
            (69.454, 76.0, 22.0, -6.0, 4.17),
            (69.646, 96.0, -6.0, 3.0, 4.72),
            (69.917, 122.0, -11.0, 13.0, 5.069),
        ]
    ):
        rain.drop(take, bar(b), (x, y, z), r, 89.4, -0.31, -0.016, squash=False)
    charged.lightning(take, bar(69.604), (1377.0, 14.0, 1136.0), (-15.0, 196.0, -1286.0), 3.74, 861, 0.97)
    vortices(take, fly, 1526, 418, 1.121)
    downpour(take, (0.0, 0.0, 26.0), 436.0, 1.416, 976, (-77.0, 78.0), -0.473, 193.0, 536, 112.0)


def collapse(take):
    """The four Gs of the opening return a fifth higher in the storm's path."""
    from squall import bent

    fly = route(
        (70.0, -101.0, -0.8, 18.11, -26.0, 11.0, -16.0),
        (70.219, -91.0, -4.0, 21.3, -43.0, 23.0, -21.0),
        (70.547, -76.0, -10.0, 12.44, -52.0, -33.0, -11.0),
        (70.817, -63.0, -9.0, 9.77, 31.0, 7.0, 21.0),
        (71.0, -54.0, -5.0, 14.13, 46.0, 17.0, 29.0),
        (71.344, -37.0, 6.0, 10.1, 62.0, -21.0, 31.0),
        (71.68, -21.0, 13.0, 5.412, 19.0, -7.0, 11.0),
        (71.969, -7.0, 9.0, 12.86, -49.0, 23.0, -23.0),
        (72.276, 8.0, 0.37, 8.14, -67.0, -23.0, -31.0),
        (72.582, 24.0, -9.1, 2.55, -43.0, -6.0, -23.0),
        (72.823, 37.0, -11.0, 4.21, 16.0, 19.0, 3.0),
        (73.0, 47.0, -9.0, 6.71, 39.0, 18.0, 24.0),
        (73.239, 59.0, -2.0, 4.54, 57.0, -17.0, 29.0),
        (73.514, 74.0, 5.0, -2.16, 69.0, -28.0, 21.0),
        (73.831, 91.0, 11.0, -17.611, 19.0, -42.0, 3.0),
        (74.0, 99.0, 9.0, -21.0, -17.0, -16.0, -17.0),
        pitch_depth=1.136,
        updraft=0.491,
        gust=0.593,
        ripple=1.19,
        width=0.091,
    )
    operate = rider(
        fly,
        (70.0, -37.0, 2.0, -9.0, 14.0, -2.0, 6.0, 22.0, 17.0, -7.0),
        (70.324, -36.0, -6.0, -17.0, 17.0, 4.0, 21.0, 19.0, 19.0, 23.0),
        (70.633, -49.0, -18.0, -14.0, 21.0, 4.0, 16.0, 20.0, 21.0, 37.0),
        (70.989, -51.0, -21.0, -15.0, 26.0, 1.0, 14.7, 21.0, 21.0, 11.0),
        (71.28, -47.0, -36.0, -23.0, 26.0, 5.0, 16.0, 20.0, 18.0, -24.0),
        (71.632, -33.0, -49.0, -31.0, 29.0, -1.0, 21.0, 19.0, 17.0, -32.0),
        (72.0, -16.0, -54.0, -33.0, 31.0, 3.0, 19.0, 19.0, 18.0, -13.0),
        (72.377, -8.0, -49.0, -21.0, 23.0, -3.0, 7.0, 20.0, 17.0, 18.6),
        (72.718, 7.0, -57.0, -26.0, 23.0, 1.0, 7.0, 22.0, 19.0, 19.0),
        (73.0, 21.0, -61.0, -22.0, 18.0, 1.0, 7.0, 23.0, 19.0, 2.0),
        (73.367, 23.0, -58.0, -12.0, 16.0, 1.0, 3.0, 26.0, 16.0, -16.8),
        (73.697, 16.0, -46.0, 11.0, 9.0, 1.0, -2.0, 31.0, 15.0, -11.0),
        (74.0, -7.0, -39.0, 11.0, 4.5, -1.0, -3.0, 38.0, 12.6, 9.0),
        follow=0.993,
        lead=0.37,
        shoulder=0.297,
        shake=lambda t: sum(1.206 * shock(t, bar(b) + 0.127, 25.3) for b in range(70, 74)),
    )
    sunlight = (0.811, 0.62, 0.379)
    light(
        (0.0, 0.0, 41.0),
        sunlight,
        gold=0.447,
        fill=1.226,
        sky=0.314,
        bright=1.27,
        silk=0.427,
        shutter=0.311,
    )
    charged.shelf(sunlight, 1.39, 0.52)
    camera(take, operate)
    bee.worker(take, fly, 1.471)
    bed = Border(take, 663, 1.61)
    bed.thicket(433.0, 0.41, 1.246, floor=-104.0, clear=47.0, opening=(1.0, 0.45, -54.0))
    rng = bed.rng
    for i in range(155):
        x = rng.uniform(-211.0, 313.0)
        y = rng.uniform(61.0, 163.0)
        s = rng.uniform(1.176, 2.167)
        bed.blade(
            (x, y, -118.0),
            rng.uniform(-0.267, 0.091),
            -0.156,
            0.127,
            s,
            int(y < 88.0),
            bend=0.109,
            hit=bar(70.0 + (x + 177.0) * 0.008),
            fall=0.344,
        )
    # Foot placement derived from the bent tips, rather than guessed in the posed frame.
    # Each stroke comes closer to the corridor. The last one folds between lens and animal.
    for j, (b, size, swing, power, gap, height) in enumerate(
        [
            (70.0, 1.04, 0.217, 1.946, 22.0, 18.317),
            (71.0, 1.121, 0.253, 2.012, 18.0, 16.472),
            (72.0, 1.178, 0.336, 2.158, 13.0, 8.969),
            (73.0, 1.241, -0.249, 2.214, -13.0, 4.03),
        ]
    ):
        at = bar(b)
        response = whip(at, power, 0.487, 0.862, 0.266 * j)
        t0 = at + 0.127
        p = fly(t0).position
        goal = p + V((18.0, gap, height))
        angle = (0.0, 0.024, swing)
        local = V(bent([(0.0, 0.0, 42.0)], 134.0, response(t0), -115.0)[0])
        root = goal - Euler(angle).to_matrix() @ (local * size)
        ob, world = bow(
            take,
            botany.sedge(520 + j, width_scale=1.426 if j == 3 else 2.89),
            bed.root,
            "Falling tower",
            root,
            angle,
            size,
            response,
            length=134.0,
            span=(-2.42, 0.23),
            steps=24,
        )
        for k, h in enumerate([39.0, 19.0, -11.0]):
            when = t0 + 0.119 * k
            center = world(when, (0.0, 0.0, h))
            delta = (world(when + 0.015, (0.0, 0.0, h)) - world(when - 0.015, (0.0, 0.0, h))) / 0.03
            velocity = delta * 0.19 + V((-17.0, -26.0, 13.42))
            burst(
                take,
                when,
                center,
                velocity,
                129 if not k else 72,
                29.7,
                1.513,
                2389 + 7 * j + k,
                110.0,
                (4.0, 3.0, 12.0),
                1.369,
            )
    for i, (b, x, y, z, r) in enumerate(
        [
            (70.121, -68.0, 14.0, -4.0, 4.191),
            (70.37, -31.0, -29.0, -11.0, 4.43),
            (70.826, -47.0, 23.0, -16.0, 5.613),
            (71.31, -47.0, -17.0, -13.0, 6.266),
            (71.82, 12.0, -15.0, -31.0, 4.147),
            (72.34, 29.0, 22.0, -24.0, 6.167),
            (72.774, 71.0, -33.0, -44.0, 5.941),
            (73.22, 93.0, 21.0, -36.0, 5.643),
            (73.64, 111.0, -7.0, -43.0, 4.631),
        ]
    ):
        rain.drop(take, bar(b), (x, y, z), r, 91.7, -0.417, -0.031, squash=False)
    for j, (b, site, path, w) in enumerate(
        [
            (70.29, (918.0, 236.0, 2621.0), (0.0, -141.0, -2643.0), 3.286),
            (72.21, (486.0, 1130.0, 2119.0), (-212.0, 171.0, -2250.0), 4.717),
        ]
    ):
        charged.lightning(take, bar(b), site, path, w, 451 + j, 1.129 if j else 0.826)
    for j in range(7):
        bed.leaf(
            (125.0 + j * 6.714, (-1) ** j * (43.0 + 4 * j), -44.0 + 8.0 * cos(3.524 * j)),
            (0.217, -0.197, 0.516 * j),
            89.0,
            36.0,
            1.319,
            1,
            j % 3,
            bend=0.086,
        )
    vortices(take, fly, 526, 964, 1.871, wind_speed=24.6)
    downpour(take, (0.0, 0.0, 37.0), 382.0, 2.084, 216, (-61.0, 137.0), -0.542, 193.0, 621, 133.0)
