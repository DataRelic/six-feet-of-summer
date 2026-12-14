"""An electrical sky behind the garden. Angular clouds and branching return strokes."""

from math import sin
from random import Random

import bpy
from mathutils import Vector as V

import optics
import pigment as mat
from music import seconds
from stage import Surface, group, ORIGIN, basis, bell, unit_vector


def shelf(direction, blue=1.0, heat=1.0):
    """Silver under the anvil, a little apricot left along the west."""
    world = bpy.context.scene.world
    s = mat.Shader("Shelf cloud", world.node_tree)
    co = s.node("TexCoord", -2110, 372).outputs["Normal"]
    axis = s.node("VectorMath", -1865, 612, operation='DOT_PRODUCT')
    s.assign(axis, 0, co)
    s.assign(axis, 1, tuple(-V(direction).normalized()))
    height = s.node('SeparateXYZ', -1924, 154)
    s.assign(height, 0, co)
    altitude = s.math('MULTIPLY', height.outputs['Z'], -1.0, -1668, 151)
    scud = s.node('VectorMath', -1909, -261, operation="MULTIPLY")
    s.assign(scud, 0, co)
    s.assign(scud, 1, (1.4, 1.4, 4.37))
    cloud = s.noise(3.49, 7.0, 0.65, 0.286, scud.outputs[0], -1594, -247)
    wisps = s.noise(10.13, 4.36, 0.564, 0.219, scud.outputs[0], -1594, -589)
    veil = s.math("MULTIPLY", wisps, 0.144, -1321, -516)
    thickness = s.math("ADD", veil, cloud, -1067, -312)
    wind = s.math("MULTIPLY", altitude, 0.271, -1319, 76)
    theta = s.math("SUBTRACT", 1.0, axis.outputs["Value"], -1504, 632)
    broad = s.math("POWER", theta, 0.548, -1228, 624)
    haze = s.math("ADD", wind, thickness, -847, -115)
    celeste = s.ramp(
        haze,
        [
            (0.244, (0.29 * blue, 0.527 * blue, 0.62 * blue)),
            (0.421, (0.456 * blue, 0.644 * blue, 0.799 * blue)),
            (0.529, (0.211 * blue, 0.328 * blue, 0.477 * blue)),
            (0.616, (0.061 * blue, 0.13 * blue, 0.246 * blue)),
            (0.731, (0.031 * blue, 0.057 * blue, 0.12 * blue)),
            (0.844, (0.012 * blue, 0.009 * blue, 0.031 * blue)),
        ],
        -511,
        -232,
    )
    bg = s.node('Background', 133, -218)
    s.assign(bg, 'Color', celeste)
    irregular = s.math("SUBTRACT", thickness, 0.567, -826, 153)
    penumbra = s.math("MULTIPLY", irregular, 0.411, -707, 369)
    bank = s.math("ADD", broad, penumbra, -555, 695)
    flare = s.ramp(
        bank,
        [
            (0.0, (72.0, 34.0, 8.0)),
            (0.023, (9.0, 3.5, 0.63)),
            (0.078, (1.53, 0.663, 0.151)),
            (0.148, (0.436, 0.151, 0.048)),
            (0.241, (0.068, 0.031, 0.039)),
            (0.36, (0.0, 0.0, 0.0)),
        ],
        -248,
        518,
    )
    low = s.node('Background', 117, 243)
    s.assign(low, 'Color', flare)
    s.assign(low, 'Strength', heat)
    add = s.node('AddShader', 419, 78)
    s.assign(add, 0, bg.outputs[0])
    s.assign(add, 1, low.outputs[0])
    s.assign(s.out, 'Surface', add.outputs[0])


def lightning(take, moment, base, bolt, width, seed, energy=1.0):
    """Moving ionisation channel and a delayed reflection from inside the clouds."""
    rng = Random(748 + seed)
    root = group("Distant storm", loc=base)
    vec = V(bolt)
    side, up = basis(vec)

    def channel(a, b, depth):
        if not depth:
            return [a, b]
        center = a.lerp(b, rng.uniform(0.381, 0.592))
        k = (b - a).length
        center += side * rng.gauss(0.0, 0.142 * k) + up * rng.gauss(0.0, 0.106 * k)
        return channel(a, center, depth - 1)[:-1] + channel(center, b, depth - 1)

    strokes = [Surface() for _ in range(4)]
    points = channel(ORIGIN, vec, 9)
    for j in range(4):
        segment = points[j * 128 : (j + 1) * 128 + 1]
        w = width * 0.265 * (1.0 - 0.134 * j)
        strokes[j].tube(segment, lambda u: w * (1.0 + 0.093 * sin(u * 18.26)), sides=7)
        for k in range([7, 4, 4, 2][j]):
            origin = rng.choice(segment)
            reach = rng.uniform(0.09, 0.476) * vec.length
            end = (
                origin
                + (vec.normalized() * 0.477 + side * rng.choice([-0.711, 0.896]) + unit_vector(rng) * 0.26)
                * reach
            )
            arm = channel(origin, end, 6)
            strokes[j].tube(arm, lambda u: w * 0.39 * (1.0 - u) ** 0.66, sides=5)
            for _ in range(rng.randint(2, 7)):
                offshoot = rng.choice(arm[7:42])
                span = offshoot + (vec.normalized() + unit_vector(rng) * 1.24) * reach * 0.118
                strokes[j].tube(channel(offshoot, span, 4), lambda u: w * 0.125 * (1.0 - u), sides=4)
    for j, geo in enumerate(strokes):
        s = mat.Shader("Lightning | Stepped leader")
        s.mat.cycles.emission_sampling = 'NONE'
        white = s.node('Emission', -12, 205)
        s.assign(white, "Color", (0.506, 0.767, 1.0))
        clear = s.node('BsdfTransparent', 37, -240)
        add = s.node('AddShader', 381, -81)
        s.assign(add, 0, clear.outputs[0])
        s.assign(add, 1, white.outputs[0])
        ob = geo.finish("Fork", s.finish(add.outputs[0]), root)
        ob.visible_shadow = ob.visible_diffuse = ob.visible_volume_scatter = False
        frames = take.frames(0.5)

        def luminance(t):
            dt = t - moment
            return energy * (
                1.29 * bell(dt, -0.093 + 0.019 * j, 0.037)
                + 21.34 * bell(dt, 0.0, 0.052)
                + 7.23 * bell(dt, 0.154, 0.057)
                + 0.37 * bell(dt, 0.312, 0.123)
            )

        key = white.inputs["Strength"].path_from_id("default_value")
        take.write(s.tree, frames, {key: [luminance(seconds(f)) for f in frames]})
    source = optics.lamp(
        "Cloud | Reflection", (0, 0, 26), V(base) + vec * 0.5, (0.394, 0.66, 1.0), 0.0, 16.0
    )

    def flash(t):
        dt = t - moment
        return dict(
            energy=energy
            * (
                1.42 * bell(dt, -0.068, 0.138)
                + 14.3 * bell(dt, 0.023, 0.069)
                + 6.3 * bell(dt, 0.174, 0.061)
                + 1.963 * bell(dt, 0.277, 0.224)
            )
        )

    take.animate(source.data, flash)
