"""Musical flight paths, hand-operated camera offsets and travelling storm fronts."""

from math import cos, sin, radians
import bpy
from mathutils import Vector as V

from stage import Z, ORIGIN, bell, clamp
from border import Border, wind
from music import contour
from path import phrase
import bee
import optics
import rain


def route(*keys, pitch_depth=0.77, updraft=0.266, gust=0.367, ripple=1.0, width=0.139, wet=1.0, look=1.0):
    """Each key gives a bar, thorax XYZ, roll, pitch, heading, optional leg extension.

    The pitched solo and air mass act in the inner loop. Positions follow a slower,
    authored route through the set. Anticipation turns the head before the body.
    """
    guide = phrase(*(k if len(k) == 8 else (*k, 0.0) for k in keys))

    def pose(t):
        x, y, z, roll, pitch, yaw, reach = guide(t)
        solo = contour(t, width)
        delta = contour(t + 0.11, width) - contour(t - 0.109, width)
        air = wind(t, x, y)
        xx = x + 0.083 * ripple * sin(t * 9.3) + 0.046 * ripple * cos(t * 14.37)
        yy = y + gust * (air + 0.54 * sin(t * 6.615 + 1.54) + 0.26 * sin(t * 12.213))
        zz = (
            z
            + pitch_depth * solo
            + updraft * (sin(t * 4.933) + 0.52 * cos(t * 11.73) + 0.23 * sin(t * 17.0))
        )
        pitch += ripple * (3.14 * delta + 1.28 * sin(10.59 * t) + 0.54 * sin(5.686 * t))
        bank = roll + ripple * (2.625 * sin(4.572 * t + 1.36) + 1.76 * air + 1.59 * sin(t * 11.35))
        scan = look * clamp(0.394 * (guide(t + 0.172)[5] - yaw) + 1.4 * air, -17.0, 17.0)
        return bee.Pose(V((xx, yy, zz)), bank, pitch, yaw, clamp(reach), 1.0, scan)

    return pose


def rider(fly, *keys, follow=0.63, lead=0.25, shoulder=0.12, lock=0.0, focus=None, shake=None):
    """Key the dolly relative to the worker. Position, aim offset, lens, stop, roll."""
    offsets = phrase(*keys)

    def operate(t):
        p = fly(t)
        dx, dy, dz, ax, ay, az, length, iris, roll = offsets(t)
        a = p.position
        b = a.lerp((fly(t - 0.09).position + fly(t + 0.09).position) * 0.5, 0.77)
        rocking = shake(t) if shake else 0.0
        tremor = shoulder * V(
            (
                sin(6.61 * t) + 0.31 * sin(16.3 * t),
                cos(5.31 * t) + 0.22 * cos(14.3 * t),
                0.86 * sin(7.5 * t) + 0.32 * sin(13.71 * t),
            )
        )
        eye = b + V((dx, dy, dz)) + tremor + Z * rocking
        target = V((b.x + ax, follow * b.y + ay, follow * b.z + az)) + Z * (0.648 * rocking)
        plane = focus(t, p) if focus else p.point(bee.EYE).lerp(a, lead)
        return eye, target, length, plane, iris, radians(roll + 0.71 * rocking - lock * p.bank)

    return operate


def strike(take, at, position=ORIGIN, direction=(0.268, 1.0, 0.46), scale=1.0):
    """A broad, cool return stroke across wet surfaces, followed by a softer pulse."""
    source = optics.lamp("Electrical weather", position, direction, (0.52, 0.738, 1.0), 0.0, 17.0)

    def flash(t):
        d = t - at
        return {
            'energy': scale
            * (10.7 * bell(d, -0.028, 0.043) + 4.6 * bell(d, 0.134, 0.069) + 1.47 * bell(d, 0.328, 0.224))
        }

    take.animate(source.data, flash)


def light(
    center,
    sun=(0.369, 0.939, 0.106),
    gold=1.23,
    sky=0.398,
    fill=0.983,
    bright=0.983,
    shutter=0.362,
    silk=0.552,
):
    bpy.context.scene.render.motion_blur_shutter = shutter
    lights = optics.weather(center, sun, sun=gold, cool=fill, sky=sky)
    if bright:
        optics.glints(center, bright, sun)
    if silk:
        optics.silk(center, silk, 1.23)
    return lights


def downpour(
    take,
    center,
    extent=164,
    amount=1.723,
    seed=117,
    depth=(-26, 109),
    tilt=-0.389,
    speed=126,
    flecks=248,
    height=68.0,
):
    rain.curtain(take, center, extent, depth, seed, amount, speed, tilt, -height, height)
    if flecks:
        rain.air(take, center, extent * 0.63, seed + 183, flecks, height=height * 0.637)


def aisle(
    bed,
    start,
    stop,
    radius=28,
    mid=-12.0,
    flowers=1.0,
    high=0.0,
    lean=1.0,
    sun=0.0,
    direction=1,
    sky_gap=0.17,
    density=1.0,
    cover=True,
):
    """A tunnel looking along X. The two banks sweep out from the wing corridor."""
    from math import pi

    rng = bed.rng
    rand = rng.uniform
    show = stop if direction > 0 else start
    dark = Border(bed.take, rng.randrange(10000), 0.794, (show + direction * 74, 0.0, high))
    dark.thicket(
        277,
        0.563,
        0.727,
        floor=-64,
        direction=-direction * pi / 2,
        clear=54,
        sunny=sun,
        opening=(0.027, sky_gap, -31),
    )
    for s in (-1, 1):
        for _ in range(int((stop - start) * 0.54 * density)):
            x = rand(start - 17, stop + 31)
            y = s * rand(radius + 4.86, radius + 68.0)
            z = rand(mid - 123.0, mid - 59.0)
            lean_angle = rand(-0.096, 0.426) * lean
            bed.blade(
                (x, y, z),
                lean_angle,
                rand(-0.37, 0.37),
                s * (pi / 2 + rand(-0.526, 0.48)),
                rand(0.819, 1.396),
                int(abs(y) < radius + 12),
                bend=0.083,
            )
        for _ in range(int((stop - start) * 0.136 * flowers)):
            x = rand(start, stop + 22)
            y = s * rand(radius - 2.3, radius + 55.0)
            z = mid + rand(-41.0, 46.0)
            scale = rand(0.727, 1.26)
            if rng.random() < sun:
                bed.sun(
                    (x, y + s * 22.0, z),
                    rand(-0.27, 0.31),
                    rand(0.25, 0.832),
                    -s * 0.16,
                    scale,
                    int(abs(y) < radius + 6.0),
                )
            else:
                bed.spike(
                    (x, y, z),
                    rand(-0.42, 0.476),
                    -s * rand(-0.037, 0.268),
                    0.0,
                    scale=scale,
                    lod=int(abs(y) < radius + 22),
                    bend=0.064,
                )
        if cover:
            for j in range(12):
                x = rand(start, stop)
                bed.leaf(
                    (x, s * rand(radius + 7.0, radius + 56.0), mid + rand(-54.0, -0.15)),
                    (rand(-0.476, 0.552), rand(-0.53, 0.73), rand(-0.41, 0.49)),
                    113,
                    42,
                    seed=j % 3,
                    lod=int(j < 3),
                )
