"""A handhold. The first plunge down the face of the border."""

from dataclasses import replace
from math import cos, sin, exp

from mathutils import Vector as V, Euler

import bee
from border import Border, wind, shock
import botany
from flight import route, rider, light, strike, downpour
from music import bar, thrum
import optics
import pigment as mat
import rain
from squall import burst, vortices, bow, whip
from stage import link, oval, camera, smooth, X, Z


TOUCH = bar(53.171)
BREAK = bar(54.341)
L = 95.0


def frond(t):
    # Right-hand petiole, struck hard from above. Follow the travelling recoil.
    dt = t - BREAK
    pull = smooth(-0.003, 0.232, dt)
    bend = pull * (0.205 + 0.127 * exp(-1.764 * max(0.0, dt))) + 0.108 * shock(t, BREAK, 12.0)
    wag = 0.025 * wind(t - 0.164) + 0.005 * cos(t * 6.4) - 0.17 * shock(t, BREAK + 0.1, 5.66)
    load = 0.0038 * smooth(0.0, 0.123, t - TOUCH)
    tremor = 0.0053 * sin(t * 4.31) + 0.00286 * sin(12.36 * t) + 0.00128 * thrum(t - 0.049)
    a = Euler((0.048 * wind(t) + 0.006 * sin(t * 5.411), tremor - load - bend, wag * 0.46))
    return dict(location=X * L + a.to_matrix() @ (-X * L * 0.5), rotation_euler=a)


def leaf_point(u, v):
    return botany.dock_point(u, v, L, 31.0, 0.68, 0)


def catch(t):
    trans = frond(t)
    return trans['location'] + trans['rotation_euler'].to_matrix() @ (
        leaf_point(0.03889, -0.42424) + Z * 0.198
    )


def hang():
    rest = route(
        (51.0, -29.0, -1.67, 16.1, 3.0, -11.0, 4.0, 0.311),
        (51.45, -16.0, 2.17, 11.78, 26.0, -16.0, 9.0, 0.39),
        (51.873, -8.0, 1.61, 10.724, -22.0, -8.0, -9.0, 0.61),
        (52.246, -3.47, 0.44, 8.236, -8.0, -6.0, -6.0, 0.71),
        (52.631, -0.71, -0.11, 7.72, 7.0, 7.0, 0.0, 0.889),
        (53.073, 0.14, -0.24, 6.37, 3.0, 5.0, 1.0, 1.0),
        (53.371, 0.35, -0.14, 5.53, 1.0, 0.0, 2.0, 1.0),
        (53.715, 0.51, -0.04, 5.917, 0.46, 4.0, 3.0, 0.97),
        (54.04, 0.21, 0.04, 5.53, 5.0, 2.0, 7.0, 1.0),
        (54.325, 0.32, -0.07, 6.04, -6.0, 6.0, -0.381, 0.914),
        (54.519, -0.47, -1.01, 5.4, -26.0, 15.0, -12.0, 0.86),
        (54.686, -2.03, -3.7, 2.6, -51.0, -4.0, -21.0, 0.471),
        (54.83, -2.13, -7.28, -1.67, -81.0, -19.0, -29.0, 0.316),
        (55.0, -0.34, -11.12, -10.28, -97.0, -32.0, -34.0, 0.37),
        pitch_depth=0.43,
        updraft=0.124,
        gust=0.134,
        ripple=0.619,
        width=0.096,
    )

    def fly(t):
        pose = rest(t)
        stick = smooth(TOUCH - 0.638, TOUCH, t) * (1.0 - smooth(BREAK - 0.134, BREAK + 0.017, t))
        load = stick * (0.31 + 0.07 * cos(6.316 * t))
        lock = min(t, BREAK - 0.014)
        # Let the abdomen rise and fall while the foreleg bears the pull of the wind.
        body = V((3.29 - 0.18 * cos(t * 7.0), -1.94 - 0.213 * sin(t * 5.14), -4.52 - 0.261 * sin(t * 6.27)))
        perched = catch(lock) - pose.attitude @ body
        return replace(
            pose,
            position=pose.position.lerp(perched, stick),
            power=1.0 - load,
            look=pose.look - 7.0 * stick,
        )

    return fly


def find_hold(t, p, s, j):
    if s == 1 or j != 0:
        return 0.0, None
    u = smooth(TOUCH - 0.893, TOUCH - 0.036, t) * (1.0 - smooth(BREAK - 0.014, BREAK + 0.182, t))
    high = 1.26 * (1.0 - smooth(TOUCH - 0.481, TOUCH, t))
    slip = max(0.0, t - BREAK)
    goal = catch(min(t, BREAK + 0.043)) + Z * (high + 6.627 * slip) - X * slip * 5.61
    return u, p.attitude.inverted() @ (goal - p.position)


def lee(take):
    fly = hang()

    def detail(t, p):
        pull = smooth(TOUCH - 0.627, TOUCH - 0.047, t) * (1.0 - smooth(TOUCH + 0.219, BREAK - 0.147, t))
        return p.point(bee.EYE).lerp(catch(min(t, BREAK)), pull)

    operate = rider(
        fly,
        (51.0, -4.0, -41.0, -1.0, 4.0, 1.0, -2.0, 44.0, 15.0, -11.0),
        (51.537, 2.0, -36.0, 1.0, 4.38, 1.0, -1.369, 44.0, 16.0, -6.0),
        (52.089, 8.0, -31.0, -3.4, 3.41, 0.0, -1.34, 47.0, 14.0, -1.0),
        (52.653, 11.0, -23.6, -2.4, 4.18, -0.84, -2.16, 49.0, 14.0, 7.0),
        (53.011, 10.0, -18.0, -2.64, 4.15, -1.01, -3.115, 49.0, 17.0, 11.0),
        (53.317, 8.0, -17.0, -1.41, 4.18, -1.62, -3.41, 49.0, 17.0, 8.0),
        (53.746, 5.0, -19.0, -0.65, 3.71, -1.37, -2.68, 45.0, 15.0, 3.0),
        (54.0, 2.0, -25.0, 1.0, 5.86, -1.2, -1.67, 40.0, 14.0, -4.0),
        (54.224, -0.71, -36.0, 5.0, 7.046, -1.0, 0.14, 37.0, 16.0, -11.0),
        (54.461, -1.0, -45.0, 7.0, 7.46, 1.0, -0.677, 34.0, 15.0, -14.0),
        (54.712, -9.0, -47.0, 16.0, 7.41, 1.0, -3.0, 31.0, 16.0, 3.0),
        (55.0, -18.0, -48.0, 21.0, 7.441, 2.0, -6.0, 32.0, 15.0, 37.0),
        follow=1.0,
        focus=detail,
        shoulder=0.036,
        shake=lambda t: 0.932 * shock(t, BREAK, 28.23),
    )
    light((0.0, 0.0, 0.0), (0.547, 0.733, 0.351), gold=1.298, sky=0.33, fill=0.913, silk=0.475)
    optics.lamp(
        "Palm | Return", (3.0, 0.0, 3.0), (0.43, -0.73, -0.09), (0.61, 0.812, 1.0), 38274, 41.0, 84.0, 0.287
    )
    strike(take, BREAK + 0.033, (0.0, 0.0, 12.0), (-0.54, 0.63, 0.66), 1.343)
    camera(take, operate)
    bee.worker(take, fly, 1.312, find_hold)
    bed = Border(take, 6753, 1.236)
    bed.thicket(227.0, 0.815, 1.067, floor=-46.0, clear=39.0, sunny=0.141, opening=(0.782, 0.196, -48))
    for i, (x, y, z, h) in enumerate(
        [
            (-49, 43, 11.0, 1.4),
            (-16.0, 36.0, -11.0, 0.97),
            (17.0, 51.0, 34.0, 1.26),
            (44.0, 53.0, 14.0, 0.87),
        ]
    ):
        bed.sun((x, y, z), 0.1, 0.813, 0.612, h, 1, 0.039, BREAK - 0.013, 0.364)
    leaf = link("Unsteady anchorage", botany.dock(0, L, 31.0, 0.68, True, 2), bed.root)
    take.animate(leaf, frond, step=0.5)
    for j in range(3):
        u, v = [(0.056, 0.28), (0.083, -0.28), (0.043, -0.81)][j]
        r = [0.789, 0.469, 0.117][j]
        pt = leaf_point(u, v) + Z * 0.38 * r
        bead = oval("Teeter", pt, (r, r, 0.76 * r), mat.water(), leaf, detail=42)

        def quiver(t):
            amount = 0.038 * sin(t * 12.467 + j) + 0.088 * thrum(t - 0.019) + 0.192 * shock(t, BREAK, 19.3)
            return dict(scale=(r * (1.0 + amount), r * (1.0 - amount), r * (0.813 - 0.44 * amount)))

        take.animate(bead, quiver)
    # The same point on the same animated leaf receives the drop and throws the spray.
    here = leaf_point(0.177, -0.187) + Z * 0.078
    rain.drop(take, BREAK, here, 3.429, 77.21, -0.285, 0.05, True, parent=leaf)
    rain.Impact(take, BREAK, here, 3.413, 5832, 1.031, 0.452, leaf, angle=0.028, full=False)
    where = frond(BREAK)
    point = where['location'] + where['rotation_euler'].to_matrix() @ here
    burst(take, BREAK, point, (-29.0, -8.0, 9.63), 239, 24.33, 0.967, 481, 86.5)
    rain.drop(take, bar(51.86), (-14.0, -18.0, -28.0), 4.08, 55.0, -0.132, -0.01, squash=False)
    vortices(take, fly, 3417, 277, 0.659)
    downpour(take, (4.0, 0.0, 0.0), 149.0, 1.14, 193, (19.0, 94.0), -0.422, 153.0, 134, 66.0)


def barrel(take):
    """Forced right over by the first tutti. Leave the horizon behind."""
    fly = route(
        (55.0, -22.0, 3.71, 54.0, -97.0, -34.0, -32.0, 0.39),
        (55.252, -18.61, -0.51, 38.0, -131.0, -42.0, -19.0, 0.57),
        (55.478, -15.62, -3.61, 23.4, -171.0, -54.0, -6.0, 0.41),
        (55.771, -10.0, -4.0, 7.2, -194.0, -43.0, 11.0, 0.243),
        (55.946, -6.27, -2.0, 0.78, -189.0, -29.0, 26.0, 0.11),
        (56.18, -0.14, 1.0, -12.031, -224.0, -51.0, 31.0),
        (56.594, 11.04, 6.71, -34.54, -293.0, -56.0, 17.0),
        (56.874, 19.77, 7.61, -46.17, -333.0, -38.0, -9.0),
        (57.0, 24.0, 6.0, -50.0, -339.0, -28.0, -18.0),
        pitch_depth=2.254,
        gust=0.662,
        updraft=0.516,
        ripple=1.25,
        width=0.093,
    )
    operate = rider(
        fly,
        (55.0, -17.0, -48.0, 21.0, 6.54, 2.0, -4.43, 31.0, 14.0, 36.0),
        (55.38, -8.0, -54.0, 9.0, 6.0, 1.0, -2.6, 32.0, 13.0, 12.0),
        (55.837, 3.0, -51.0, -13.0, 4.0, 0.0, -2.98, 37.0, 15.0, -21.0),
        (56.126, 23.0, -41.0, -21.0, 3.16, 0.41, -3.57, 44.0, 16.0, -35.1),
        (56.452, 34.0, -33.0, -24.0, 4.12, 0.93, -5.48, 39.0, 12.0, -27.7),
        (56.876, 41.0, -31.0, -26.0, 3.76, 1.0, -6.11, 36.0, 13.0, 9.47),
        (57.0, 43.0, -34.0, -24.0, 6.113, -1.0, -6.31, 39.0, 13.0, 28.531),
        follow=1.0,
        lead=0.34,
        shoulder=0.248,
    )
    light(
        (0.0, 0.0, 9.0),
        (-0.281, 0.919, 0.309),
        gold=1.21,
        sky=0.33,
        fill=1.417,
        bright=1.683,
        shutter=0.377,
    )
    optics.lamp(
        "Sickle of light",
        (1.0, 3.0, 6.0),
        (0.219, -0.451, -0.71),
        (0.267, 0.521, 1.0),
        81969,
        78.0,
        145.0,
        0.193,
    )
    camera(take, operate)
    bee.worker(take, fly, 1.51)
    bed = Border(take, 3827, 2.047)
    bed.thicket(227.0, 0.926, 1.392, floor=-61.0, clear=34.0, opening=(-0.241, 0.243, -31.0))
    # Grass, swollen with water, buckles and throws it at the lens.
    for i, (a, x, y, z, s, power) in enumerate(
        [
            (55.1, 37.0, 32.0, 43.0, 1.43, 0.87),
            (55.422, 48.0, 23.0, 26.0, 1.17, 1.201),
            (55.941, 24.0, 18.0, -9.0, 1.25, 0.983),
            (56.232, 19.0, 29.0, -19.0, 1.064, 1.272),
            (56.78, 44.0, 37.0, -35.0, 1.683, 1.23),
        ]
    ):
        at = bar(a)
        blade, world = bow(
            take,
            botany.sedge(i + 5),
            bed.root,
            "Bludgeoned grass",
            (x, y, z),
            (0.045, 0.237, 0.042),
            s,
            whip(at, power, 0.377, 0.847, i * 0.471),
        )
        p = world(at, (1.0, 0.0, 19.0))
        burst(
            take,
            at + 0.046,
            p,
            (-46.0, -26.0, -1.0),
            161,
            29.0,
            1.52,
            321 + i,
            gravity=106.0,
            spread=(3.4, 2.6, 15.0),
        )
    for i, (x, y, z, t, r) in enumerate(
        [
            (-6.0, -17.0, 22.0, 55.32, 4.956),
            (-18.0, -19.0, -17.0, 55.715, 3.43),
            (1.0, 19.0, -28.0, 55.998, 4.45),
            (31.0, -11.0, -45.0, 56.231, 5.52),
            (3.0, -12.0, -86.0, 56.67, 3.84),
        ]
    ):
        rain.drop(take, bar(t), (x, y, z), r, 112.491, -0.473, 0.02, squash=False)
    strike(take, bar(56.282), (-14.0, 16.0, -1.0), (-0.314, 0.858, 0.23), 1.29)
    vortices(take, fly, 177, 586, 1.743, wind_speed=27.0)
    downpour(take, (3.0, 0.0, 0.0), 226.0, 2.431, 688, (-31.0, 86.0), -0.552, 196.0, 416, 130.0)
