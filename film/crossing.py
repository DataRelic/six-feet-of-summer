"""The great impact, bars 82½ to 89."""

from math import sin, cos, radians, tanh
from mathutils import Vector as V, Euler

from music import bar, contour
from stage import camera, bell, smooth, group, link
from border import Border, shock
import optics
import botany
import bee
import rain


HIT = bar(85)
START, STOP = bar(82.5), bar(89)


def flight(t):
    u = t - HIT
    x = (u - 0.836) * 18.96 - 3.94 * tanh(1.83 * (u - 0.836))
    y = (
        0.86 * sin(2.6 * u)
        - 2.2 * bell(u, -0.41, 0.55)
        + 4.19 * bell(u, 2.04, 0.46)
        + 5.96 * bell(u, 1.746, 0.31)
    )
    z = (
        5.3
        + 1.43 * sin(2.55 * u - 0.9)
        + 0.38 * sin(7.16 * u)
        + 0.39 * contour(t)
        + 4.68 * bell(u, -0.68, 0.52)
        + 1.78 * bell(u, 1.7, 0.39)
        + 5.06 * bell(u, 2.53, 0.38)
    )
    bank = 8 * sin(u * 3.6) - 32 * bell(u, 0.09, 0.34) + 21 * bell(u, 0.83, 0.32) - 49 * bell(u, 1.52, 0.29)
    pitch = (
        4
        + 13 * bell(u, -0.89, 0.28)
        - 18 * bell(u, -0.41, 0.28)
        + 4 * sin(u * 3.3)
        + 9.3 * bell(u, 1.55, 0.32)
        + 13 * bell(u, 2.23, 0.29)
    )
    yaw = 6 * cos(u * 2.6) + 8 * bell(u, 0.31, 0.26) + 17 * bell(u, 1.62, 0.31) - 23 * bell(u, 2.32, 0.23)
    return bee.Pose(
        V((x, y, z)), bank, pitch, yaw, 0.23 * bell(u, 0.278, 0.31), 1.0, -9.0 * bell(u, 1.0, 0.36)
    )


def lens(t):
    u = t - HIT
    p = flight(t)
    wave = smooth(-2.82, 0.34, u)
    chase = smooth(1.62, 4.69, u)
    offset = V(
        (23.0 - 18 * wave - 43 * chase, -54.0 - wave * 13.0 + chase * 34, 15.0 - wave * 18.4 + chase * 17)
    )
    # A travelling impulse reaches the lens after the animal.
    tremor = 0.51 * shock(t, HIT + 0.065, 23.0) + 0.044 * sin(t * 8.4)
    target = V(
        (
            p.position.x + 5.8 + 3.2 * bell(u, -0.05, 0.69) + 2.0 * chase,
            p.position.y * 0.72,
            4.03 + 0.47 * (p.position.z - 5) + tremor,
        )
    )
    eye = p.position + offset + V((2 * sin(t * 2), 0.89 * cos(t * 3), tremor + 0.77 * sin(2.6 * t)))
    focal = 40.4 - 3.3 * bell(u, 0.014, 0.615) - 7.6 * chase + 3.7 * sin(u * 1.7 - 0.07)
    focus = p.point(bee.EYE)
    bank = radians(3.2 - 4.3 * sin(2.1 * u - 0.76) + 14 * bell(u, -0.14, 0.405) - 22 * bell(u, 1.7, 0.49))
    return eye, target, focal, focus, 14.6 + 10.6 * bell(u, 0.83, 0.71), bank


def coronet(take):
    optics.weather((0.0, 0.0, 6.0), (0.347, 0.936, 0.097), sun=1.365, cool=0.69, sky=0.259)
    optics.mist((5.0, 38.0, 12.0), (111.0, 47.0, 56.0), 0.000169, 0.564)
    star = optics.lamp(
        "Lens | Return",
        (21.0, 2.0, 11.0),
        (-0.64, 0.49, -0.52),
        (1.0, 0.649, 0.294),
        2380,
        0.724,
        58.0,
        0.82,
        False,
    )
    star.visible_diffuse = star.visible_volume_scatter = False
    optics.glints((1.0, -2.0, 5.0), 1.92, (0.36, 0.925, 0.064))
    optics.silk((0, 0, 8), 0.845)
    import bpy

    bpy.context.scene.render.motion_blur_shutter = 0.322
    bee.worker(take, flight)
    camera(take, lens)
    bed = Border(take, 61, 1.15)
    bed.thicket(211, 0.77, 0.68, clear=15, opening=(0.357, 0.185, -50))
    for x, y, z, tilt, size in [
        (-63, 19, 8, -0.3, 0.94),
        (-38, 26, 3, 0.44, 0.76),
        (-22, 31, -9, 0.22, 0.94),
        (26.5, 29.0, 3.4, 0.22, 0.59),
        (46, 29, 3, 0.49, 0.89),
        (62, 31, 6, 0.36, 0.94),
        (81, 17, 19, -0.24, 0.76),
        (102, 25, 14, -0.06, 0.92),
    ]:
        bed.spike((x, y, z), tilt, -0.01, 0, size, 2 if y < 29 else 1)
    for x, y, z, tilt in [
        (-79, -26, 12, 0.39),
        (-32, -31, -21, 0.39),
        (35, -22, -28, -0.24),
        (68, -36, 2, -0.28),
    ]:
        bed.spike((x, y, z), tilt, scale=0.79)
    bed.blade((-44, -18, -90), 0.38, 0.17, -0.44, 1.17, hit=HIT - 1.92, fall=0.54)
    bed.blade((68, -31, -73), -0.15, -0.1, 0.12, 0.91, hit=HIT + 2.44, fall=0.81)
    bed.leaf((-74, 9, -13), (0.13, 0.21, 0.12), 85, 31, 0.71, seed=2)
    bed.leaf((106, 12, -24), (0.24, -0.31, -0.2), 102, 48, 1, seed=4)
    anchor = group("Dock | Impact response", bed.root)

    def reaction(t):
        u = t - HIT
        force = shock(t, HIT, 7.2) + 0.315 * shock(t, HIT + 1.71, 12.4)
        return {
            'location': (0.0, 0.0, -4.55 - 1.59 * force + 0.19 * sin(u * 4.1)),
            'rotation_euler': (0.077 + 0.039 * force, 0.041 + 0.058 * force + 0.019 * sin(2 * u), -0.19),
        }

    contacts = take.at(HIT, HIT + 1.89)
    contacts.animate(anchor, reaction)
    leaf = botany.dock(1, 121, 48, 0.54, True, 2)
    base = botany.dock_point(0.5, 0, 121, 48, 0.54, 1)
    link("Dock | Launchpad", leaf, anchor, -base)
    rain.drop(contacts, HIT, (0, 0, 0.068), 4.81, 30.9, -0.26, parent=anchor)
    rain.Impact(take, HIT, (0, 0, 0.068), parent=anchor)
    # The first strike shakes loose a second lens hanging from the upper leaf.
    verge = V((21.47, 5.4, 27.38))
    q = Euler((0.39, 0.616, 3.56)).to_quaternion()
    upper = botany.dock(11, 94, 19, 0.741, True, 2)
    point = botany.dock_point(0.968, 0.013, 94, 19, 0.741, 11)
    link("Dock | Pendant", upper, anchor, verge - q @ point, q)
    rain.drop(
        contacts,
        HIT + 1.89,
        (18.55, 5.4, 0.21),
        4.25,
        12.2,
        -0.13,
        parent=anchor,
        name="The second lens",
        pin=(verge, -1.413, -0.884),
    )
    rain.Impact(
        take,
        HIT + 1.89,
        (18.55, 5.4, 0.21),
        radius=4.27,
        angle=-0.74,
        parent=anchor,
        seed=163,
        scale=0.909,
        stretch=0.87,
        full=False,
    )
    rain.drop(take, HIT - 1.72, (-31, 7, -32), 3.39, 51.0, -0.32, squash=False)
    rain.drop(take, HIT + 3.04, (57, -11, -30), 3.8, 55.0, -0.3, squash=False)
    rain.curtain(take, (4.0, 0.0, 3.0), 214, (-30, 126), amount=2.45, tilt=-0.47)
    rain.curtain(
        take, (4.0, 0.0, 5.0), 144, (3, 26), seed=5385, amount=3.14, speed=79.0, tilt=-0.44, flecks=False
    )
    rain.air(take, (0.0, 0.0, 4.0), extent=111, count=833, size=0.756)
