"""The last eight violin notes stand out against the sun."""

from math import sin, cos, pi, radians
from random import Random

import bpy
from mathutils import Vector as V, Quaternion, Euler

import bee
import cornea
import optics
import pigment as mat
import limbs
import rain
from flight import route
from stage import Z, ORIGIN, link, group, camera, unit_vector
from path import phrase
from music import bar
from squall import vortices

WEST = V((0.031, 0.995, 0.086)).normalized()
SIDE = WEST.cross(Z).normalized()
UP = SIDE.cross(WEST)


def afterglow():
    """Use angular distance so the apparent size of the sun changes with the lens."""
    world = bpy.data.worlds.new("Between the bands of rain")
    bpy.context.scene.world = world
    s = mat.Shader("West", world.node_tree)
    ray = s.node("TexCoord", -2167, 537).outputs["Normal"]
    dist = s.node("VectorMath", -1821, 654, operation='DISTANCE')
    s.assign(dist, 0, ray)
    s.assign(dist, 1, tuple(-WEST))
    # A half-degree disc. A broad aureole behind it, partly covered by the cloud.
    fringe = s.math("MULTIPLY", dist.outputs["Value"], 21.7, -1511, 712)
    sun = s.ramp(
        fringe,
        [
            (0.0, (18.0, 13.61, 7.31)),
            (0.081, (13.0, 7.73, 2.31)),
            (0.097, (9.0, 4.7, 1.1)),
            (0.1007, (7.1, 3.6, 0.942)),
            (0.102, (1.53, 0.394, 0.076)),
            (0.169, (0.684, 0.21, 0.041)),
            (0.299, (0.366, 0.093, 0.038)),
            (0.574, (0.171, 0.036, 0.028)),
            (1.0, (0.023, 0.012, 0.018)),
        ],
        -1181,
        656,
    )
    plane = s.node("VectorMath", -1840, 134, operation='MULTIPLY')
    s.assign(plane, 0, ray)
    s.assign(plane, 1, (1.153, 0.24, 4.72))
    n = s.noise(58.62, 6.31, 0.662, 0.617, plane.outputs[0], -1518, 209)
    haze = s.noise(216.0, 4.13, 0.572, 0.236, plane.outputs[0], -1518, -131)
    thick = s.math("MULTIPLY", haze, 0.37, -1261, -74)
    veil = s.math("ADD", thick, n, -1017, 154)
    transparency = s.ramp(
        veil,
        [
            (0.478, (1.0, 0.991, 0.956)),
            (0.608, (0.961, 0.858, 0.731)),
            (0.704, (0.516, 0.448, 0.391)),
            (0.819, (0.116, 0.086, 0.078)),
        ],
        -774,
        116,
    )
    colour = s.node("VectorMath", -426, 617, operation="MULTIPLY")
    s.assign(colour, 0, sun)
    s.assign(colour, 1, transparency)
    blue = s.node("VectorMath", -129, 511, operation="ADD")
    s.assign(blue, 0, colour.outputs[0])
    s.assign(blue, 1, (0.017, 0.023, 0.048))
    bg = s.node("Background", 241, 369)
    s.assign(bg, 0, blue.outputs[0])
    s.assign(s.out, 'Surface', bg.outputs[0])


def shreds(take):
    """The out-of-focus edges of the previous flower fall away from the sun."""
    rng = Random(1192)
    root = group("Last of the marigolds")
    for j in range(37):
        p = V((rng.uniform(27.0, 177.0), rng.uniform(-187.0, 147.0), rng.uniform(8.0, 66.0)))
        if abs(p.y + 33.0) < 22.0:
            p.y += 46.0
        if p.x > 89.0:
            p.z -= 23.0
        size = rng.uniform(0.647, 1.271)
        q = Euler(tuple(rng.uniform(-pi, pi) for _ in range(3))).to_quaternion()
        swirl = unit_vector(rng)
        omega = rng.uniform(1.7, 6.47)
        speed = V((rng.uniform(-21.0, -6.0), rng.uniform(-2.0, 2.0), rng.uniform(-19.0, -5.0)))
        ob = link("Ray | Last", limbs.ligule(take, j % 9), root, scale=(size,) * 3)
        ob.rotation_mode = 'QUATERNION'

        def flutter(t):
            u = t - bar(118.0)
            pos = p + speed * u + V((3.1 * sin(u * 3 + j), 0.0, 2.7 * cos(u * 3.36 + j)))
            return dict(location=pos, rotation_quaternion=Quaternion(swirl, omega * u) @ q)

        take.animate(ob, flutter)
    return root


def eclipse(take):
    """Compress the last ascent with an extreme telephoto. Let the weather fall quiet."""
    fly = route(
        (118.0, 68.0, -35.0, 32.0, 21.0, 9.0, 12.0),
        (118.23, 74.0, -33.0, 33.0, 8.0, 17.0, 6.0),
        (118.542, 83.0, -34.0, 38.0, -33.0, 27.0, -11.0),
        (118.747, 89.0, -36.0, 41.0, -24.0, 32.0, -13.0),
        (119.0, 96.0, -37.0, 46.0, 11.0, 26.0, -2.0),
        (119.234, 102.0, -36.0, 48.0, 27.0, 21.0, 13.0),
        (119.453, 108.0, -34.0, 52.0, 31.0, 16.0, 13.0),
        (119.657, 112.0, -32.0, 54.3, 11.0, 9.0, 5.0),
        (119.806, 115.0, -32.0, 55.14, -7.0, 6.0, -4.0),
        (119.914, 117.0, -33.0, 55.63, -11.0, 9.0, -6.0),
        (120.0, 121.0, -35.0, 54.7, -23.0, -13.0, -12.0),
        pitch_depth=1.143,
        width=0.089,
        updraft=0.187,
        gust=0.207,
        ripple=0.71,
    )
    arc = phrase(
        # Lens to animal, angle offset on the subject plane, lead, height, lens, stop and roll.
        (118.0, 1457.0, 29.0, 22.0, 7.0, 0.3, 1097.0, 492.0, -7.0),
        (118.369, 1513.0, 24.0, 15.0, 6.0, 0.83, 1219.0, 671.0, -11.0),
        (118.694, 1611.0, 18.0, 11.0, 5.6, 1.17, 1293.0, 756.0, -8.0),
        (119.0, 1731.0, 14.0, 7.0, 4.0, 1.36, 1351.0, 827.0, -4.0),
        (119.47, 1824.0, 7.0, 3.0, 3.6, 0.7, 1507.0, 981.0, 1.4),
        (119.752, 1916.0, 1.3, 0.5, 2.0, 0.0, 1534.0, 1047.0, 2.1),
        (119.943, 1973.0, -2.0, -0.21, 0.74, 0.0, 1512.0, 1069.0, 0.0),
        (120.0, 1991.0, -4.0, -0.7, 0.52, -0.61, 1492.0, 1047.0, -0.6),
    )

    def operate(t):
        p = fly(t)
        distance, dx, dz, lead, rise, lens, iris, roll = arc(t)
        a = p.position + SIDE * (dx + 0.123 * sin(t * 6.0)) + UP * (dz + 0.077 * sin(t * 4.3))
        eye = a - WEST * distance
        aim = p.position + SIDE * lead + UP * rise
        focus = p.position.lerp(cornea.focus(t, p, eye), 0.339)
        return eye, aim, lens, focus, iris, radians(roll)

    camera(take, operate, blades=11)
    bee.worker(take, fly, 1.311)
    afterglow()
    bpy.context.scene.render.motion_blur_shutter = 0.348
    optics.lamp("Last direct light", ORIGIN, WEST, (1.0, 0.497, 0.117), 17.13, 0.542)
    optics.lamp(
        "Corona | Upper",
        (102.0, -31.0, 49.0),
        (-0.27, 1.0, 0.34),
        (1.0, 0.536, 0.119),
        78630,
        26.0,
        89.0,
        0.422,
    )
    optics.lamp(
        "Corona | Lower",
        (113.0, -34.0, 52.0),
        (0.7, 0.67, -0.06),
        (1.0, 0.29, 0.056),
        33735,
        16.0,
        86.0,
        0.377,
    )
    optics.lamp(
        "Eye | First blue",
        (108.0, -31.0, 49.0),
        (0.619, -0.77, 0.39),
        (0.371, 0.531, 1.0),
        8634.0,
        14.0,
        97.0,
        0.09,
    )
    shreds(take)
    # Dark, refracting rain in front of the disc with a few very bright solar edges.
    rain.curtain(take, (93.0, -33.0, 48.0), 87.0, (-137.0, 218.0), 643, 0.289, 71.0, -0.313, -89.0, 96.0)
    rain.air(
        take,
        (108.0, -34.0, 52.0),
        61.0,
        173,
        618,
        [
            mat.water(),
            mat.radiance("Pollen | Backlit", (1.0, 0.723, 0.381), 6.71),
            mat.solid("Dust | Umber", (0.47, 0.109, 0.006), 0.267),
        ],
        size=0.761,
        height=34.0,
    )
    rng = Random(315)
    for j in range(63):
        x = rng.uniform(64.0, 155.0)
        y = rng.uniform(-139.0, 124.0)
        if abs(y + 33.0) < 16.0:
            y += 36.0
        b = rng.uniform(117.72, 120.14)
        center = x, y, rng.uniform(26.0, 51.0)
        rain.drop(
            take, bar(b), center, rng.uniform(0.224, 1.274), rng.uniform(52.0, 91.0), -0.334, -0.074, False
        )
    vortices(take, fly, 117, 458, 0.821)
