"""The descending and ascending sequences of the first tutti."""

from math import sin, cos, pi, tau, radians, tanh
from random import Random

from mathutils import Vector as V, Euler

import bee
from border import Border, wind, shock
import botany
from flight import route, rider, light, downpour, strike, aisle
from music import bar, meter, contour
import optics
from path import phrase
import pigment as mat
import rain
from squall import burst, bow, whip
from stage import camera, X, Z, ORIGIN, group, link, oval, smooth, bell, clamp


def slalom(take):
    fly = route(
        (6.0, -61.0, 2.7, -1.94, 19.0, 1.0, 7.0),
        (6.274, -53.0, 7.0, -0.46, 38.0, 6.0, 24.0),
        (6.571, -41.5, 12.44, 5.31, -3.0, 11.0, 13.0),
        (6.819, -32.0, 9.95, 4.6, -59.0, -9.0, -19.0),
        (7.0, -25.23, 4.42, 0.18, -63.5, -24.0, -32.0),
        (7.312, -14.0, -6.93, -5.71, -19.0, -9.0, -28.0),
        (7.576, -5.41, -11.87, -7.31, 18.0, 13.0, -7.0),
        (7.87, 5.781, -7.79, -3.24, 52.78, 21.0, 21.0),
        (8.094, 14.0, 2.71, 5.16, 66.0, 29.0, 32.0),
        (8.464, 28.0, 14.13, 13.0, 14.0, 22.0, 14.0),
        (8.78, 39.16, 12.9, 14.6, -47.0, -3.0, -16.0),
        (9.0, 46.597, 6.57, 10.4, -59.0, -17.0, -36.0),
        (9.47, 63.98, -9.77, 3.16, 11.4, 6.7, -18.0),
        (9.759, 75.66, -9.61, 6.01, 31.0, 12.0, 12.0),
        (10.0, 85.0, -3.07, 8.31, 53.0, -2.0, 17.0),
        ripple=1.42,
        pitch_depth=0.94,
        gust=0.52,
    )

    def concussion(t):
        return sum(0.43 * shock(t, bar(b) + 0.049, 24.0) for b in range(6, 10))

    def focus(t, p):
        return p.point(bee.BELLY).lerp(p.position, 0.431 + 0.176 * cos(t * 4.16))

    operate = rider(
        fly,
        (6.0, -38.0, -19.0, 10.1, 5.69, 0.6, -0.626, 38.0, 14.0, -2.7),
        (6.389, -37.0, -9.4, 14.4, 7.0, 2.7, -2.31, 34.9, 14.0, -12.0),
        (6.761, -43.0, -0.15, 18.0, 9.0, 2.186, 0.154, 34.0, 13.0, -1.35),
        (7.12, -49.0, 14.0, 12.0, 8.0, -3.73, -1.19, 35.1, 12.0, 29.3),
        (7.61, -38.0, 23.0, 5.57, 6.0, -2.64, -1.91, 36.0, 13.0, 6.5),
        (8.012, -42.0, 6.0, -0.71, 6.0, 3.3, 1.72, 33.467, 15.0, -31.5),
        (8.47, -51.0, -11.0, -4.8, 6.0, 4.2, 4.09, 35.4, 14.0, -9.0),
        (8.87, -43.0, -13.0, -1.0, 6.0, 1.78, 3.31, 34.0, 15.0, 18.5),
        (9.23, -44.0, 4.8, 12.31, 9.0, -4.0, 0.62, 31.0, 14.0, 31.41),
        (9.68, -48.21, 15.51, 26.0, 8.0, -0.713, -0.02, 32.0, 15.0, -8.0),
        (10.0, -49.0, 18.0, 41.0, 11.0, 2.55, 1.0, 35.0, 16.0, -24.0),
        follow=0.778,
        focus=focus,
        shoulder=0.218,
        shake=concussion,
    )
    light((9, 0, 7), (1.0, 0.114, 0.098), gold=1.403, sky=0.353, fill=1.17, bright=1.28, shutter=0.29)
    strike(take, bar(6), direction=(0.6, 0.87, 0.5), scale=0.65)
    bee.worker(take, fly)
    camera(take, operate)
    bed = Border(take, 165, 1.213)
    aisle(bed, -106, 173, 31.1, flowers=0.87, density=0.818)
    # Each downbeat turns one blade into a moving gate. The camera follows the
    # old line for an instant after the insect has already crossed to safety.
    for k, (x, y, z, s, strength) in enumerate(
        [
            (-36.0, -62.0, -23.65, -1, 0.68),
            (1.0, 69.0, -28.0, 1, 0.786),
            (35.0, -82.0, -12.0, -1, 0.793),
            (69.0, 72.0, -22.0, 1, 0.727),
        ]
    ):
        t = bar(k + 6)
        ob, point = bow(
            take,
            botany.sedge(k),
            bed.root,
            f"Gate {k + 1}",
            (x, y, z),
            (-0.054, 0.075, s * pi * 0.5 + 0.038),
            1.276,
            whip(t + 0.134, strength, 0.688, 0.35),
            length=114.0,
            span=(-1.0, 0.21),
        )
        contact = point(t, (0.0, 0.0, 19.0))
        rain.drop(take, t, contact, 3.914, 66.0, -0.441, -0.12 * s)
        burst(take, t, contact, (-18.0, -27.0 * s, 7.0), 173, 32.0, 1.23, 672 + k, spread=(2.3, 2.3, 6.74))
        burst(
            take,
            t + 0.361,
            point(t + 0.361, (0.0, 0.0, 18.2)),
            (-24.0, -9.0 * s, 13.94),
            118,
            26.76,
            1.421,
            390 + k,
            spread=(1.0, 3.0, 8.1),
        )
    for x, y, z, lean in [
        (-54, -18, -26, 0.13),
        (-20, 30, 11, -0.193),
        (11, -27, -11, 0.16),
        (32, 34.3, -17, 0.12),
        (57.0, -29.0, 24, -0.27),
        (94.0, 18.0, 4.0, 0.282),
    ]:
        bed.spike((x, y, z), lean, lod=1, scale=0.786)
    bed.leaf((-14.0, -8.0, -39.0), (0.04, 0.106, -0.13), 118, 46, seed=1)
    bed.leaf((87.0, 6.0, -24.0), (0.116, -0.209, 0.391), 118, 48, seed=4)
    for when, x, y, size in [
        (6.496, -31, -5, 3.51),
        (7.347, -4.0, 7.0, 4.41),
        (7.825, 18.0, -16.0, 3.826),
        (8.474, 41.0, -5.3, 5.131),
        (9.61, 88.0, 6.0, 6.0),
    ]:
        rain.drop(take, bar(when), (x, y, -21), size, 71.3, -0.573, -0.126, squash=False)
    downpour(take, (17.0, 0.0, 0.0), 272, 3.284, 824, (-54, 66), tilt=-0.711, speed=155.0)


def landing_leaf(take, bed, when, contact, tilt, width, length, seed, radius, duration, bias):
    """A drop and the compliant surface beneath it share the same local contact."""
    contact = V(contact)
    base = botany.dock_point(0.516, -0.082, length, width, 0.754, seed)
    blade = group("A collapsing step", bed.root)
    mat3 = Euler(tilt).to_matrix()
    foot = contact - mat3 @ (base + X * length * 0.5)

    def sway(t):
        dt = t - when
        impulse = shock(t, when, 8.046)
        wave = smooth(0.0, 0.527, dt)
        rotation = Euler(
            (
                tilt[0] + 0.167 * impulse + 0.05 * wind(t + seed),
                tilt[1] + 0.236 * impulse + bias * wave + 0.018 * sin(2.287 * t),
                tilt[2] + 0.037 * impulse,
            )
        )
        return dict(
            location=foot + rotation.to_matrix() @ (base + X * length * 0.5), rotation_euler=rotation
        )

    take.animate(blade, sway)
    link("Dock | Parachute", botany.dock(seed, length, width, 0.754, True, 2), blade, -base)
    anchor = group("Normal to the leaf", blade, (0, 0, 0.018), (0.0, 0.046, 0.0))
    hitpoint = V(sway(when)['location'])
    # A world-space fall, then merge into the film of water bonded to the moving leaf.
    rain.drop(take, when, hitpoint, radius, 67.0, -0.471, -0.084, precession=1.146)
    rain.Impact(
        take,
        when,
        (0.0, 0.0, 0.012),
        radius=radius,
        seed=4853 + seed,
        parent=anchor,
        angle=(2.17, 3.03, -2.84)[seed - 1],
        stretch=duration,
        full=False,
    )
    burst(
        take,
        when + 0.038,
        hitpoint,
        (-16.0, -5.0, 19.0),
        count=146,
        scatter=32.0,
        size=1.196,
        seed=7785 + seed,
        spread=(2.61, 1.77, 1.07),
    )
    return blade


def stairs(take):
    """Three scales in diminishing intervals. Each lower G shakes a landing loose."""
    fly = route(
        (10.0, -86.0, -4.0, 58.1, 51.0, 1.9, 22.0, 0.041),
        (10.256, -76.0, 3.7, 55.3, 26.0, -19.0, 26.0),
        (10.716, -62.0, 11.754, 34.1, -38.0, -45.0, 2.0),
        (11.0, -54.3, 9.6, 24.2, -29.0, -7.0, -9.0, 0.476),
        (11.248, -46.0, 8.4, 25.74, -6.0, 14.0, -12.0, 0.69),
        (11.672, -33.0, 4.671, 29.7, 26.0, 21.0, -2.0, 0.012),
        (11.973, -22.2, 6.0, 31.4, -21.0, 2.0, -7.0),
        (12.314, -12.0, -1.0, 23.21, -48.0, -32.0, -26.0),
        (12.733, -2.0, -10.99, 4.5, 24.0, -35.0, -13.0),
        (13.0, 4.0, -12.67, -3.124, 14.0, -1.0, 12.0, 0.37),
        (13.317, 12.0, -7.0, 0.412, 39.0, 25.0, 26.0, 0.28),
        (13.726, 24.4, 2.317, 4.1, 6.0, 13.0, 19.0),
        (14.0, 32.0, 4.0, 4.287, -12.0, 6.0, -4.0),
        (14.282, 39.82, 5.36, -1.97, 39.0, -32.0, 17.0),
        (14.821, 56.3, 13.7, -31.618, -36.0, -42.0, 6.0),
        (15.0, 61.0, 13.641, -36.0, -45.0, -3.0, -17.0, 0.272),
        (15.436, 73.7, 4.1, -32.84, -4.0, 22.0, -26.0),
        (15.74, 83.59, -3.71, -28.96, 19.0, 12.0, -9.0),
        (16.0, 92.61, -3.89, -30.3, 38.0, -3.0, 6.0),
        pitch_depth=3.17,
        width=0.122,
        ripple=1.353,
        gust=0.724,
    )
    beats = [bar(b) for b in (11, 13, 15)]
    goals = [V((-46, -6.0, 8.41)), V((12.1, 4.66, -19.1)), V((72.6, -0.5, -52.63))]

    def shock_lens(t):
        return sum((i * 0.32 + 0.32) * shock(t, hit + 0.118, 16.91) for i, hit in enumerate(beats))

    def focus(t, p):
        focal = p.position.lerp(p.point(bee.HEAD), 0.47)
        for i, (at, goal) in enumerate(zip(beats, goals)):
            focal = focal.lerp(goal + Z * 6.0, (0.24 + 0.11 * i) * bell(t, at - 0.168, 0.17))
        return focal

    operate = rider(
        fly,
        (10.0, -49.0, 18.0, 41.0, 11.0, 2.55, 1.0, 35.0, 16.0, -24.0),
        (10.481, -26.0, 8.0, 65.0, 8.2, -1.74, -2.0, 31.0, 15.0, -27.0),
        (10.893, -13.0, -8.0, 79.3, 5.0, -5.661, -5.51, 34.57, 15.0, -19.0),
        (11.433, -18.67, -27.0, 66.6, 7.1, -2.4, -0.172, 38.0, 13.7, 6.32),
        (11.934, -27.49, -46.0, 34.21, 7.51, -3.21, 3.2, 38.0, 14.0, 16.57),
        (12.44, -25.64, -34.0, 59.148, 6.17, 2.41, -4.914, 37.0, 16.5, -2.88),
        (12.953, -7.749, -18.477, 73.0, 6.0, 2.4, -4.0, 34.98, 16.0, -31.3),
        (13.434, 5.16, -28.0, 61.0, 6.64, 1.63, -2.211, 37.81, 15.0, -19.93),
        (13.773, 11.0, -49.61, 27.0, 8.0, 2.13, 1.079, 37.0, 13.0, 11.7),
        (14.175, 4.11, -58.0, 10.0, 7.719, -0.42, 1.13, 38.0, 14.0, 22.0),
        (14.781, -19.0, -52.0, 41.0, 6.175, -4.36, -6.341, 33.12, 18.0, -7.31),
        (15.131, -16.0, -42.0, 58.0, 5.0, -3.136, -4.89, 34.782, 17.0, -25.772),
        (15.621, 3.0, -57.0, 28.0, 6.0, -0.17, -2.39, 39.2, 16.0, -6.171),
        (16.0, 23.0, -53.0, 10.0, 6.0, 1.0, 1.0, 44.0, 16.0, 9.7),
        follow=1.0,
        focus=focus,
        shake=shock_lens,
        shoulder=0.21,
    )
    light(
        (4.0, 8.0, 0.0),
        (0.395, 1.0, 0.389),
        gold=1.115,
        sky=0.394,
        fill=1.38,
        bright=1.16,
        shutter=0.308,
        silk=0.466,
    )
    strike(take, bar(14.89), scale=0.642)
    bee.worker(take, fly)
    camera(take, operate)
    bed = Border(take, 269, 1.169)
    bed.thicket(327, 0.51, 0.979, -118, clear=19, direction=0.0, opening=(0.37, 0.14, -62))
    rng = Random(184)
    rand = rng.uniform
    for i in range(34):
        x, y = rand(-165, 156), rand(-164, 48)
        height = -93.0 - 0.479 * x + rand(-26, 29)
        bed.leaf(
            (x, y, height), (rand(-1, 1), rand(-0.7, 0.71), rand(-pi, pi)), 131.0, 48.0, seed=i % 4, lod=0
        )
    for j in range(29):
        x = rand(-125, 153)
        p = (x, rand(-85.0, 42.0), -84.0 - 0.51 * x + rand(-12, 29))
        bed.spike(p, rand(-0.541, 0.67), rand(-0.34, 0.34), scale=rand(0.55, 1.06), lod=0)
    for j, (goal, at) in enumerate(zip(goals, beats)):
        landing_leaf(
            take,
            bed,
            at,
            goal,
            [(0.03, 0.137, -1.183), (-0.042, 0.019, 1.484), (0.062, -0.138, -0.98)][j],
            48.1,
            93.0,
            j + 1,
            4.28 + j * 0.74,
            0.676 + 0.077 * j,
            [0.256, 0.367, 0.211][j],
        )
    for j, (x, y, z, a) in enumerate(
        [
            (-84, -35, 21, -0.32),
            (-67.0, 39.0, 44.0, 0.34),
            (-6, 39, 13, 0.23),
            (5.0, -32, -29, -0.27),
            (43.0, 34, -8.0, -0.34),
            (101, 33, -32, 0.42),
        ]
    ):
        bed.spike((x, y, z), a, scale=0.78 + 0.039 * j, lod=1, hit=bar(10.85 + j * 0.766))
    # Rain falls almost straight into the lens's line of sight at the steepest dive.
    for j, (b, x, y, z, size) in enumerate(
        [
            (10.63, -74.0, -14.0, -31.0, 3.71),
            (11.21, -14.0, 19.0, -17.0, 4.244),
            (12.39, -26.6, -21.0, 2.0, 4.019),
            (12.62, -18.0, 0.81, -23.0, 2.673),
            (13.83, 18.0, -22.0, -48.0, 4.556),
            (14.21, 52.0, 19.0, -29.0, 3.13),
            (15.109, 39.0, -12.0, -51.0, 5.27),
            (15.595, 91.0, -23.0, -65.0, 4.2),
        ]
    ):
        rain.drop(take, bar(b), (x, y, z), size, 87.83, -0.279, 0.054, squash=False)
    downpour(take, (4.0, 0.0, 11.0), 299, 1.636, 1812, (-63, 66), -0.253, 154.0, 254, 109.0)


def headwind(take):
    """Turn into the storm. A falling lens picks up her face for a fraction of a bar."""
    from squall import vortices

    fly = route(
        (16.0, -62.0, -4.0, 4.783, 37.0, -3.0, 7.1),
        (16.396, -48.3, 0.91, 1.39, 36.0, -12.0, 14.44),
        (16.839, -36.9, 4.7, -6.57, -12.0, -18.0, 2.0),
        (17.032, -31.33, 3.19, -6.139, -17.0, 7.0, -15.31),
        (17.49, -22.0, -2.74, 0.68, -4.0, 22.0, -19.6),
        (17.879, -13.4, -5.6, 5.6, 9.0, 13.0, -4.7),
        (18.12, -10.9, -5.72, 5.72, 2.45, 9.0, -6.0),
        (18.438, -7.83, -5.13, 5.14, 9.0, 8.0, -3.67),
        (18.698, -4.367, -4.78, 2.361, 34.0, -6.0, 9.0),
        (19.01, 2.96, 0.876, -3.847, 62.0, -17.0, 22.0),
        (19.471, 13.78, 6.204, -6.781, -16.0, 19.0, -9.0),
        (19.861, 22.325, 2.81, -0.72, -46.0, 22.0, -23.0),
        (20.107, 28.0, -2.19, -1.041, -11.0, 7.18, -1.91),
        (20.396, 37.44, 3.234, 0.183, 55.0, -3.0, 15.134),
        (20.711, 47.26, -1.316, 1.334, -51.0, 16.0, -13.0),
        (21.0, 57.76, -6.732, 5.21, -11.0, 18.0, 4.741),
        pitch_depth=1.91,
        width=0.147,
        ripple=1.06,
        gust=0.372,
    )
    pass_at = bar(18.315)
    drop_radius = 4.286

    def brace(t):
        return sum(
            0.362 * shock(t, onset + 0.044, 19.89)
            for onset in (bar(16.96), bar(19.0), bar(20), bar(20 + 1 / 3), bar(20 + 2 / 3))
        )

    def focus(t, p):
        face = p.point(bee.EYE)
        stop = smooth(17.35, 17.98, meter(t)) * (1.0 - smooth(18.79, 19.94, meter(t)))
        face = face.lerp(p.point(bee.HEAD + V((1.47, 0.0, 0.12))), stop)
        u = t - pass_at
        reach = smooth(-0.249, -0.085, u) * (1.0 - smooth(0.094, 0.332, u))
        return face.lerp(image + X * (-5.64 * u), reach)

    raw = rider(
        fly,
        (16.0, 26.0, -52.0, 9.0, 5.76, 1.0, 1.0, 43.0, 16.0, 9.3),
        (16.316, 34.0, -39.0, -1.41, 4.72, -0.86, 0.836, 46.0, 16.0, -0.457),
        (16.91, 41.0, -10.0, -1.27, 3.425, 0.77, 1.28, 51.0, 18.0, -17.49),
        (17.261, 38.0, -3.0, 1.91, 2.0, -0.41, 1.0, 45.0, 18.0, -9.0),
        (17.83, 41.9, -1.46, 5.4, 4.221, -0.611, 0.989, 39.0, 19.0, 3.78),
        (18.133, 59.0, -3.0, 4.47, 4.42, -0.48, 0.69, 42.0, 44.0, 5.57),
        (18.291, 61.0, -2.73, 4.08, 4.43, -0.34, 0.39, 42.0, 79.0, 5.17),
        (18.424, 60.38, -2.42, 3.72, 4.31, -0.31, 0.33, 42.0, 82.0, 4.12),
        (18.772, 47.0, -1.912, -0.264, 2.61, 0.846, 0.992, 44.0, 19.0, -9.62),
        (19.331, 35.0, -12.0, -4.0, 1.763, 0.461, 1.26, 41.0, 17.0, -22.0),
        (19.824, 33.0, -17.0, 3.76, 3.34, -1.428, 1.0, 39.0, 17.0, 7.31),
        (20.361, 43.0, -15.0, 6.0, 3.24, 2.39, 2.384, 36.0, 17.0, -12.37),
        (20.806, 36.0, -37.0, -0.671, 2.1, 0.0, 2.263, 34.0, 15.0, 17.81),
        (21.0, 17.3, -48.0, -7.0, 4.774, 0.51, 2.374, 34.0, 15.0, 7.11),
        follow=1.0,
        focus=focus,
        shake=brace,
        shoulder=0.17,
    )
    # Thin-lens estimate for a sphere of water. The focus pull lands on the aerial
    # image beyond its near skin, not on a second rendering of the bee.
    image = ORIGIN
    eye, axis, *_ = raw(pass_at)
    ray = (eye - axis).normalized()
    origin = axis + ray * 31.167
    focal = 2.0 * drop_radius
    image = origin + ray * (1.0 / (1.0 / focal - 1.0 / 31.167))
    glass = oval("An instant upside down", origin, (drop_radius,) * 3, mat.water(), detail=94)

    def fall(t):
        u = t - pass_at
        r = 0.007 * sin(16.1 * u)
        fall = 6.573 * u + 24.51 * (u - 0.169 * tanh(u / 0.169))
        return dict(
            location=origin + V((-6.3 * u, 1.09 * u, -fall)),
            scale=(
                drop_radius * (1.0 - r * 0.726),
                drop_radius * (1.0 - r * 0.453),
                drop_radius * (1.0 + r),
            ),
        )

    take.animate(glass, fall)
    camera(take, raw)
    bee.worker(take, fly, 1.12)
    lamps = light(
        (-5.0, 0.0, 3.0),
        (-0.826, 0.619, 0.296),
        gold=0.775,
        sky=0.533,
        fill=1.36,
        bright=1.218,
        shutter=0.193,
        silk=0.597,
    )
    lamps[3].visible_glossy = False
    optics.lamp(
        "Rake | Under the brow",
        (-12.0, -4.0, 4.0),
        (1.0, 0.58, 0.577),
        (0.682, 0.88, 1.0),
        41257,
        28.0,
        83.0,
        0.21,
    )
    strike(take, bar(19.92), (-1.0, 0.0, 0.0), (-0.84, -0.661, 0.239), 0.931)
    bed = Border(take, 16146, 1.199)
    aisle(bed, -96.0, 134.0, 34.0, high=12.0, flowers=0.741, direction=-1, density=0.637)
    for x, y, z, angle in [
        (-89, 4, 21, -0.036),
        (-63, 26.0, -3.0, -0.56),
        (-42, -21.0, -26, 0.372),
        (-1, 21.0, 0.0, 0.19),
        (18, 23.0, -18.0, -0.18),
        (58.0, -27.0, 24.0, -0.317),
        (79.0, 24.0, 3.0, 0.19),
    ]:
        bed.spike((x, y, z), angle, scale=0.834)
    for j, t in enumerate((bar(20), bar(20 + 1 / 3), bar(20 + 2 / 3))):
        pos = fly(t).position + V((17.0, (1 if j % 2 else -1) * 15.0, -23.0))
        rain.drop(take, t + 0.199, pos, 3.6 - 0.34 * j, 87.0, -0.42, squash=False)
        burst(take, t, pos + Z * 14.0, (-27.0, 0.0, 11.0), 99, 20.9, 0.928, 981 + j)
    for at, x, y, scale in [
        (16.37, -41, 13, 3.02),
        (17.3, -27, -17, 4.7),
        (17.83, -55.0, 12.0, 4.27),
        (19.0, 13.0, 14.0, 3.08),
    ]:
        rain.drop(take, bar(at), (x, y, -27.0), scale, 77.0, -0.481, squash=False)
    vortices(take, fly, 728, 952, 1.47)
    downpour(take, (0.0, 0.0, 3.1), 208.0, 2.434, 297, (-43, 44), -0.579, 143.0, 184)


def spiral(take):
    """Four runs around one flower. The pitches set the height of each step."""
    from squall import vortices

    # The extended rests at the tops of these figures are a place to change grip.
    climbs = (21, 22, 23, 24)
    bank = phrase(
        (21.0, -12.0, 19.0, 0.0),
        (21.32, 28.0, 31.0, -0.2),
        (21.78, 47.0, 14.0, 0.1),
        (22.0, -11.0, 1.0, 0.56),
        (22.51, 31.0, 36.0, 0.09),
        (22.92, 61.0, 13.0, 0.082),
        (23.31, 39.0, 21.0, 0.0),
        (23.764, 16.0, 24.0, 0.432),
        (24.0, -7.0, 4.0, 0.57),
        (24.334, 22.0, 32.0, 0.11),
        (24.813, 58.0, 24.0, 0.041),
        (25.0, -13.0, 1.0, 0.017),
    )

    def turn(t):
        return (t - bar(21)) / (bar(25) - bar(21)) * tau - 0.5 * pi

    def sway(t):
        return V((2.31 * wind(t - 0.274), 0.974 * sin(t * 3.271), 0.11 * sin(t * 6.57)))

    def fly(t):
        a = turn(t)
        roll, pitch, reach = bank(t)
        z = -45.6 + sum(
            length * smooth(bar(n + 0.043), bar(n + 0.802), t)
            for n, length in zip(climbs, (18.67, 19.31, 20.64, 24.08))
        )
        z += 3.18 * contour(t, 0.103) + 0.16 * sin(15.1 * t)
        d = 24.31 + 3.42 * sin(2.11 * a) + 2.33 * cos(3.117 * a) - 2.34 * reach
        loc = V((d * cos(a), d * sin(a), z)) + sway(t) * 0.374
        yaw = (a + pi * 0.5) * 180 / pi + 6.24 * sin(t * 4.3)
        return bee.Pose(
            loc,
            roll + 2.8 * sin(t * 9.1),
            pitch,
            yaw,
            clamp(reach),
            1.0,
            5.41 * sin(t * 4.323) + 12.0 * reach,
        )

    dolly = phrase(
        (21.0, 49.0, 0.317, -7.0, 36.0, 15.0, 8.7),
        (21.673, 54.0, -0.313, -12.86, 29.32, 14.0, -13.54),
        (22.261, 49.76, -0.717, -13.96, 32.62, 13.0, -23.68),
        (22.813, 57.1, -0.594, 5.394, 38.0, 16.0, -11.03),
        (23.366, 46.0, -0.034, 12.39, 42.0, 15.0, 9.81),
        (24.0, 42.0, 0.497, 1.42, 39.0, 14.0, 16.0),
        (24.614, 52.0, 0.286, -16.741, 34.0, 16.0, -9.52),
        (25.0, 53.0, -0.843, -19.71, 36.0, 15.0, -16.48),
    )

    def lens(t):
        p = fly(t)
        d, offset, height, focal, iris, roll = dolly(t)
        a = turn(t)
        eye = p.position + V((d * cos(a + offset), d * sin(a + offset), height))
        target = p.position + V(
            (-4.87 * sin(a), 4.87 * cos(a), 1.462 - 0.583 * cos(4 * a) - 0.719 * bell(t, bar(23.18), 0.29))
        )
        target -= V((cos(a), sin(a), 0)) * 3.36
        return (eye, target, focal, p.point(bee.EYE).lerp(p.position, 0.24), iris, radians(roll))

    light((0.0, 0.0, 14.0), (0.359, 0.781, 0.456), 1.189, 0.514, 1.134, 1.42, 0.322)
    optics.lamp(
        "Lavender | Violet edge", ORIGIN, (-0.961, -0.391, 0.384), (0.61, 0.523, 1.0), 78423, 57, 132, 0.211
    )
    strike(take, bar(22.143), direction=(-0.943, -0.12, 0.32), scale=0.671)
    camera(take, lens)
    bee.worker(take, fly, 1.12)
    bed = Border(take, 339, 1.46)
    spire = link("Spiral stair | Lavandula", botany.lavender(2, 2), bed.root, scale=(1.534, 1.534, 1.578))
    take.animate(
        spire,
        lambda t: {
            'location': sway(t),
            'rotation_euler': (0.052 * sin(t * 2.47), 0.086 * wind(t), 0.082 * sin(t * 3.16)),
        },
    )
    rng = Random(7391)
    rand = rng.uniform
    for i in range(252):
        a = rand(0.0, tau)
        d = rand(113.0, 308.0)
        x, y = d * cos(a), d * sin(a)
        z = rand(-114, 65)
        scale = rand(1.127, 2.06)
        if i < 92:
            bed.spike((x, y, z), rand(-0.51, 0.51), rand(-0.427, 0.473), a, scale, lod=int(d < 134.0))
        else:
            bed.blade((x, y, z - 113), rand(0.0, 0.637), rand(-0.33, 0.431), a, scale, 0)
    for j in range(4):
        bed.hedge(221, j * pi / 2, 0.836, 153, -68, (0.411, 0.216, -57))
    for j in range(20):
        a = rand(-pi, pi)
        r = rand(24, 105)
        bed.leaf(
            (r * cos(a), r * sin(a), rand(-168, -86)),
            (rand(-0.7, 0.71), rand(-0.617, 0.67), a),
            132,
            47,
            lod=0,
            seed=j % 4,
        )
    for j in range(4):
        t = bar(21.76 + j)
        a = turn(t) + 0.147
        reach = 8.68 - j * 0.63
        spot = sway(t) + V((reach * cos(a), reach * sin(a), [-28.6, -5.6, 15.88, 36.21][j]))
        rain.drop(take, t, spot, 2.41 + 0.28 * j, 41.8, -0.726, -0.394)
        burst(
            take,
            t,
            spot,
            (-18.0 * sin(a), 18.0 * cos(a), 6.67),
            132,
            23.647,
            0.923,
            372 + j,
            spread=(2.0, 2.0, 3.0),
        )
    for j, q in enumerate([21.419, 22.29, 23.096, 23.932, 24.365, 24.893]):
        t = bar(q)
        a = turn(t) - 0.461
        radius = rand(39.0, 45.0)
        rain.drop(
            take,
            t + 0.261,
            (radius * cos(a), radius * sin(a), fly(t).position.z - 20),
            rand(2.4, 5.3),
            56.0,
            -0.287,
            0.118,
            squash=False,
        )
    vortices(take, fly, 3202, 551, 1.234)
    downpour(take, (0.0, 0.0, 0.0), 158.0, 1.676, 3851, (-84, 94), -0.457, 139.0, 267, 115.0)
