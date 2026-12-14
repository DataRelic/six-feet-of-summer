"""Optical materials. Colour triples here are scene-linear."""

import bpy


class Shader:
    def __init__(self, name, tree=None):
        self.mat = None if tree else bpy.data.materials.new(name)
        self.tree = tree or self.mat.node_tree
        self.tree.nodes.clear()
        self.out = self.node('OutputWorld' if tree else 'OutputMaterial', 660, 0)

    def node(self, kind, x=0, y=0, **attrs):
        node = self.tree.nodes.new("ShaderNode" + kind)
        node.location = x, y
        for k, v in attrs.items():
            setattr(node, k, v)
        return node

    def assign(self, node, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, node.inputs[socket])
        else:
            if isinstance(value, tuple) and len(value) == 3 and node.inputs[socket].type == 'RGBA':
                value = (*value, 1.0)
            node.inputs[socket].default_value = value

    def settings(self, node, props):
        for k, v in props.items():
            self.assign(node, k.replace('_', ' '), v)
        return node

    def ramp(self, fac, stops, x=-360, y=100, interpolation='EASE'):
        r = self.node('ValToRGB', x, y)
        r.color_ramp.interpolation = interpolation
        elements = r.color_ramp.elements
        elements.remove(elements[1])
        for i, (p, c) in enumerate(stops):
            e = elements[0] if i == 0 else elements.new(p)
            e.position, e.color = p, (*c, 1)
        self.assign(r, 0, fac)
        return r.outputs[0]

    def math(self, op, a, b, x=-460, y=0, clamp=False):
        n = self.node('Math', x, y, operation=op, use_clamp=clamp)
        self.assign(n, 0, a)
        self.assign(n, 1, b)
        return n.outputs[0]

    def noise(self, scale, detail=3, roughness=0.6, distortion=0.0, vector=None, x=-780, y=50):
        n = self.node('TexNoise', x, y)
        self.settings(n, dict(Scale=scale, Detail=detail, Roughness=roughness, Distortion=distortion))
        if vector is not None:
            self.assign(n, 'Vector', vector)
        return n.outputs[0]

    def bump(self, height, strength, distance, x=-220, y=-310):
        n = self.node('Bump', x, y)
        self.settings(n, dict(Height=height, Strength=strength, Distance=distance))
        return n.outputs[0]

    def bsdf(self, color, roughness, x=20, y=0, **opts):
        n = self.node("BsdfPrincipled", x, y)
        self.settings(n, dict(Base_Color=color, Roughness=roughness, **opts))
        return n.outputs[0]

    def mix(self, a, b, fac, x=365, y=0):
        n = self.node('MixShader', x, y)
        for i, v in enumerate((fac, a, b)):
            self.assign(n, i, v)
        return n.outputs[0]

    def finish(self, surface):
        self.assign(self.out, 'Surface', surface)
        return self.mat


def solid(name, color, rough=0.45, **options):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    return s.finish(s.bsdf(color, rough, **options))


def mottle(name, dark, light, scale=5, grain=90, relief=0.012, rough=0.37, translucency=0, **options):
    """Coarse pigment and much finer surface relief vary independently."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    fac = s.noise(scale, 4, 0.64, 0.22, y=180)
    color = s.ramp(fac, [(0.24, dark), (0.75, light)], y=220)
    if relief:
        micro = s.noise(grain, 2, 0.58, y=-290)
        options['Normal'] = s.bump(micro, 0.32, relief)
    base = s.bsdf(color, rough, **options)
    if translucency:
        thin = s.node('BsdfTranslucent', 50, -490)
        s.assign(thin, 0, color)
        base = s.mix(base, thin.outputs[0], translucency)
    return s.finish(base)


def water():
    """Two-sided air / water boundaries. Direct shadow rays transmit skylight."""
    name = "Rain | n 1.333"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    g = s.node("BsdfGlass", -50, 0)
    s.settings(g, {'IOR': 1.333, 'Color': (0.984, 0.996, 1.0), 'Roughness': 0.018})
    sh = s.node('LightPath', -110, 420).outputs['Is Shadow Ray']
    t = s.node("BsdfTransparent", -50, -220)
    s.assign(t, 0, (0.82, 0.89, 0.9))
    return s.finish(s.mix(g.outputs[0], t.outputs[0], sh))


def cuticle(name, amber=False):
    return mottle(
        name,
        (0.013, 0.004, 0.002) if amber else (0.0015, 0.001, 0.001),
        (0.102, 0.038, 0.011) if amber else (0.018, 0.011, 0.008),
        grain=68,
        relief=0.008,
        rough=0.32,
        Coat_Weight=0.33,
        Coat_Roughness=0.22,
    )


def eye():
    name = "Ommatidia | Midnight"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    cells = s.node('TexVoronoi', -1060, 180, feature='DISTANCE_TO_EDGE')
    s.assign(cells, 'Scale', 52.0)
    s.assign(cells, 'Randomness', 0.67)
    pigment = s.ramp(
        cells.outputs['Distance'],
        [(0.01, (0.019, 0.009, 0.004)), (0.1, (0.005, 0.0028, 0.0022)), (0.41, (0.009, 0.005, 0.0028))],
        -600,
        300,
    )
    bump = s.bump(cells.outputs['Distance'], 0.36, 0.009)
    return s.finish(
        s.bsdf(
            pigment,
            0.195,
            Normal=bump,
            Metallic=0.18,
            Coat_Normal=bump,
            Coat_Weight=0.41,
            Coat_Roughness=0.108,
            Coat_IOR=1.41,
        )
    )


def pile(name, shadow, gold, sun, roughness=0.44):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    info = s.node('HairInfo', -1030, 255)
    height = s.math('MULTIPLY', info.outputs['Intercept'], 0.48, -800, 30)
    rand = s.math('MULTIPLY', info.outputs['Random'], 0.52, -800, 255)
    val = s.math('ADD', height, rand, -600, 140)
    pigment = s.ramp(val, [(0.09, shadow), (0.59, gold), (0.97, sun)], -380, 175)
    hair = s.node('BsdfHairPrincipled', 80, 0, parametrization='COLOR')
    s.settings(
        hair,
        dict(Color=pigment, Roughness=roughness, Radial_Roughness=0.53, Coat=0.12, Random_Roughness=0.22),
    )
    return s.finish(hair.outputs[0])


def membrane():
    name = "Wing | Opaline cuticle"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    thickness = s.math('MULTIPLY', s.noise(9, 3, 0.65, 0.35), 515.0, -375, 200)
    # A translucent film with flashes of blue-violet and bronze at grazing angles.
    n = s.noise(122, 2, 0.52, y=-315)
    core = s.bsdf(
        (0.22, 0.104, 0.055),
        0.205,
        Metallic=0.32,
        IOR=1.47,
        Normal=s.bump(n, 0.13, 0.003),
        Thin_Film_Thickness=thickness,
        Thin_Film_IOR=1.29,
        Coat_Weight=0.4,
        Coat_Roughness=0.16,
    )
    tr = s.node('BsdfTransparent', 40, -420)
    s.assign(tr, 0, (0.93, 0.92, 0.895))
    edge = s.node("Fresnel", -360, 455)
    s.assign(edge, 0, 1.46)
    ratio = s.math('ADD', edge.outputs[0], 0.135, 0, 410, True)
    return s.finish(s.mix(tr.outputs[0], core, ratio))


def radiance(name, color, power):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    lamp = s.node('Emission', 0, 0)
    s.settings(lamp, dict(Color=color, Strength=power))
    s.mat.cycles.emission_sampling = 'NONE'
    return s.finish(lamp.outputs[0])


def torrent():
    """A disturbed capillary surface, distinct from smooth water in free fall."""
    name = 'Rain | Surface waves'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    co = s.node('TexCoord', -1240, 35).outputs["Object"]
    ripple = s.noise(0.914, 3.6, 0.55, 0.39, co, x=-924)
    n = s.bump(ripple, 0.43, 0.106, -520, 35)
    g = s.node('BsdfGlass', -50, 0)
    s.settings(g, {'IOR': 1.333, 'Color': (0.934, 0.975, 1.0), 'Roughness': 0.023, 'Normal': n})
    sh = s.node('LightPath', -110, 420).outputs['Is Shadow Ray']
    tr = s.node('BsdfTransparent', -50, -220)
    s.assign(tr, 0, (0.818, 0.901, 0.923))
    return s.finish(s.mix(g.outputs[0], tr.outputs[0], sh))


def spindrift():
    """Sub-millimetre droplets pick up a very bright, small rim from the sun."""
    name = 'Rain | Silver spray'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    g = s.node("BsdfGlass", -115, -150)
    s.settings(g, {'IOR': 1.333, 'Color': (0.972, 0.985, 1.0), 'Roughness': 0.058})
    rim = s.node('Fresnel', -921, 125)
    s.assign(rim, 0, 1.333)
    grey = s.math('MULTIPLY', rim.outputs[0], 0.972, -520, 125)
    em = s.node('Emission', -153, 150)
    s.settings(em, dict(Color=(0.87, 0.91, 1.0), Strength=grey))
    add = s.node('AddShader', 168, 0)
    s.assign(add, 0, g.outputs[0])
    s.assign(add, 1, em.outputs[0])
    s.mat.cycles.emission_sampling = 'NONE'
    return s.finish(add.outputs[0])
