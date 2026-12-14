"""Lighting and negative. The sun is low behind the flower border."""

import bpy
from math import radians
from mathutils import Vector as V

from stage import aim, link, ORIGIN
from pigment import Shader


def device(backend="OPTIX"):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    if backend == "CPU":
        print("CYCLES DEVICE | CPU", flush=True)
        return
    prefs.compute_device_type = backend
    prefs.refresh_devices()
    devices = [d for d in prefs.devices if d.type == backend]
    if not devices:
        raise RuntimeError(f"No {backend} device available")
    for d in prefs.devices:
        d.use = d == devices[0]
    print("CYCLES DEVICE |", backend, devices[0].name, flush=True)


def format_negative(scene, width, samples, backend):
    """Change only the output format, sampling budget and local compute devices."""
    render = scene.render
    render.resolution_x = width
    render.resolution_y = round(width / 4.4) * 2
    render.resolution_percentage = 100
    render.image_settings.media_type = 'IMAGE'
    render.image_settings.file_format = 'PNG'
    render.image_settings.color_depth = '8'
    render.image_settings.color_mode = 'RGB'
    render.image_settings.compression = 15
    render.compositor_device = 'GPU' if backend != 'CPU' else 'CPU'
    render.use_sequencer = False
    c = scene.cycles
    c.device = 'GPU' if backend != 'CPU' else 'CPU'
    c.samples = samples
    c.denoising_use_gpu = backend != 'CPU'


def stock(width, samples, backend, shutter=0.48, exposure=0):
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 0.001
    scene.unit_settings.length_unit = 'MILLIMETERS'
    render = scene.render
    render.engine = 'CYCLES'
    render.fps = 24
    render.fps_base = 1
    format_negative(scene, width, samples, backend)
    render.use_motion_blur = True
    render.motion_blur_shutter = shutter
    render.motion_blur_position = 'CENTER'
    render.use_persistent_data = True
    render.hair_type = 'STRAND'
    render.hair_subdiv = 0
    c = scene.cycles
    # Every pixel must sample the moving, highly defocused specular highlights.
    # Early termination causes sparse false speckles around the brightest bokeh.
    c.use_adaptive_sampling = False
    c.use_animated_seed = False
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 8
    c.diffuse_bounces = 2
    c.glossy_bounces = 3
    c.transmission_bounces = 7
    c.transparent_max_bounces = 9
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6.5
    c.sample_clamp_direct = 45.0
    c.blur_glossy = 0.65
    c.filter_width = 1.32
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Very High Contrast'
    scene.view_settings.exposure = exposure
    return scene


def bloom(power=0.36):
    scene = bpy.context.scene
    tree = bpy.data.node_groups.new("Lens | halation", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    src = tree.nodes.new('CompositorNodeRLayers')
    src.location = (-470, 60)
    end = tree.nodes.new('NodeGroupOutput')
    end.location = (390, 60)
    glow = tree.nodes.new('CompositorNodeGlare')
    glow.location = (-105, 60)
    for key, value in [
        ('Type', 'Fog Glow'),
        ('Quality', 'High'),
        ('Threshold', 1.35),
        ('Strength', power),
        ('Size', 0.54),
        ('Smoothness', 0.23),
        ('Tint', (1, 0.865, 0.74, 1)),
    ]:
        glow.inputs[key].default_value = value
    tree.links.new(src.outputs['Image'], glow.inputs['Image'])
    tree.links.new(glow.outputs['Image'], end.inputs['Image'])


def storm_sky(direction, sky=0.36, blaze=1):
    world = bpy.data.worlds.new("A break in the rain")
    bpy.context.scene.world = world
    s = Shader("Sky", world.node_tree)
    co = s.node("TexCoord", -1700, 240).outputs["Normal"]
    dp = s.node("VectorMath", -1470, 430, operation='DOT_PRODUCT')
    s.assign(dp, 0, co)
    s.assign(dp, 1, tuple(-V(direction).normalized()))
    # Sun, warm penumbra and storm blue. The same directional sky lives in every reflection.
    dist = s.math('SUBTRACT', 1.0, dp.outputs['Value'], -1250, 430)
    angle = s.math('POWER', dist, 0.42, -1060, 450)
    clouds = s.noise(6.2, 6, 0.63, 0.45, co, x=-1400, y=-50)
    breakup = s.math('SUBTRACT', clouds, 0.525, -1110, -70)
    texture = s.math('MULTIPLY', breakup, 0.46, -895, 5)
    mask = s.math('ADD', angle, texture, -690, 355)
    color = s.ramp(
        mask,
        [
            (0.0, (18.0 * blaze, 9.0 * blaze, 2.35 * blaze)),
            (0.038, (2.48 * blaze, 1.26 * blaze, 0.54 * blaze)),
            (0.084, (1.20 * sky, 1.07 * sky, 1.025 * sky)),
            (0.148, (0.439 * sky, 0.636 * sky, 0.86 * sky)),
            (0.265, (0.139 * sky, 0.301 * sky, 0.458 * sky)),
            (0.68, (0.085 * sky, 0.175 * sky, 0.201 * sky)),
            (1.0, (0.09 * sky, 0.127 * sky, 0.126 * sky)),
        ],
        -430,
        340,
    )
    bg = s.node("Background", 205, 80)
    s.assign(bg, "Color", color)
    disk = s.ramp(
        angle,
        [
            (0.0, (200.0, 116.0, 32.0)),
            (0.018, (46.0, 17.0, 2.2)),
            (0.044, (0.53, 0.21, 0.017)),
            (0.093, (0.0, 0.0, 0.0)),
        ],
        -435,
        -125,
    )
    sun = s.node("Background", 117, -144)
    s.assign(sun, 'Color', disk)
    s.assign(sun, 'Strength', blaze)
    add = s.node('AddShader', 433, 77)
    s.assign(add, 0, bg.outputs[0])
    s.assign(add, 1, sun.outputs[0])
    s.assign(s.out, 'Surface', add.outputs[0])


def lamp(name, center, direction, color, energy, size=0, distance=0, aspect=1, shadow=True):
    direction = V(direction).normalized()
    data = bpy.data.lights.new(name, 'AREA' if distance else 'SUN')
    data.color = color
    data.energy = energy
    data.use_shadow = shadow
    if distance:
        data.shape = 'ELLIPSE'
        data.size, data.size_y = size, size * aspect
    else:
        data.angle = radians(size)
    ob = link(name, data, loc=V(center) + direction * (distance or 120), rotation=aim(-direction))
    return ob


def weather(center=ORIGIN, direction=(0.42, 0.87, 0.31), sun=1.0, cool=1.0, sky=0.52):
    storm_sky(direction, sky, sun)
    key = lamp("Sunbreak", center, direction, (1.0, 0.585, 0.241), 8.6 * sun, 2.25)
    rim = lamp(
        "Gold • soft return", center, (-0.43, 0.62, 0.63), (1.0, 0.658, 0.355), 192000 * sun, 62, 120, 0.25
    )
    lift = lamp(
        "Sky • long silver", center, (0.31, -0.44, 0.86), (0.47, 0.682, 1.0), 113000 * cool, 65, 122, 0.53
    )
    bounce = lamp(
        "Leaf • bounce", center, (0.91, -0.45, 0.14), (1.0, 0.788, 0.536), 53400 * sun, 56, 95, 0.25
    )
    return key, rim, lift, bounce


def mist(center, extent=(215.0, 184.0, 145.0), density=0.00174, anisotropy=0.54):
    """Suspended spray. Keep the participating medium finite and homogeneous."""
    from stage import oval

    s = Shader('Air | Scattered spray')
    scatter = s.node("VolumeScatter")
    s.settings(scatter, dict(Color=(0.585, 0.758, 0.986), Density=density, Anisotropy=anisotropy))
    s.assign(s.out, 'Volume', scatter.outputs[0])
    return oval("06 | Scattering", center, extent, s.mat, detail=32)


def glints(center=ORIGIN, strength=1.0, direction=(0.3, 1, 0.2)):
    """Small sources carve streaks in the water and catch the edges of the coat."""
    rows = [
        ((-0.85, 0.35, 0.35), (1.0, 0.63, 0.32), 27300, 24, 0.048),
        ((0.18, 0.86, 0.86), (0.64, 0.87, 1.0), 27800, 21, 0.084),
        ((-0.69, -0.65, 0.37), (0.58, 0.79, 1.0), 11700, 28, 0.053),
        (direction, (1.0, 0.79, 0.51), 48200, 9, 0.35),
    ]
    for d, hue, power, size, aspect in rows:
        ob = lamp("Spark | Reflection", center, d, hue, strength * power, size, 74, aspect)
        ob.data.diffuse_factor = 0.085
        ob.data.volume_factor = 0.0
        ob.visible_diffuse = False
        ob.visible_volume_scatter = False


def silk(center, power=1.0, scale=1.0):
    """Broken sky reflected in water. A studio scrim above and behind the lens."""
    from stage import Surface
    from math import cos, sin

    s = Shader("Sky | Light through wet branches")
    co = s.node('TexCoord', -1470, 40).outputs['Generated']
    n1 = s.noise(11.5, 5, 0.586, 1.05, co, -1100, 300)
    n2 = s.noise(4.7, 3, 0.67, 0.42, co, -1100, -210)
    clouds = s.math("MULTIPLY", n1, n2, -690, 245)
    color = s.ramp(
        clouds,
        [
            (0.15, (0.008, 0.014, 0.026)),
            (0.246, (0.088, 0.141, 0.196)),
            (0.313, (1.13, 1.72, 2.3)),
            (0.362, (7.5, 8.36, 10.2)),
            (0.409, (38.0, 29.0, 18.0)),
            (0.431, (126.0, 93.0, 60.0)),
        ],
    )
    em = s.node('Emission')
    s.settings(em, dict(Color=color, Strength=power))
    m = s.finish(em.outputs[0])
    m.cycles.emission_sampling = 'NONE'
    scrim = Surface()
    rows = []
    for i in range(21):
        v = -0.47 + 1.73 * i / 20
        rows.append(
            [
                V((sin(a) * cos(v), -cos(a) * cos(v), sin(v))) * 150 * scale
                for a in (-2.67 + 5.34 * j / 52 for j in range(53))
            ]
        )
    scrim.grid(rows)
    obj = scrim.finish("Sky • reflection silk", m, loc=center)
    obj.visible_camera = obj.visible_diffuse = obj.visible_shadow = False
    obj.visible_volume_scatter = obj.visible_transmission = False
    return obj
