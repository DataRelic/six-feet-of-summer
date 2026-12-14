"""CC0 scans in the garden. Meter glTF assets enter the scene in millimetres."""

import bpy
from mathutils import Matrix

from music import ROOT
from pigment import Shader
from stage import link

SOURCE = ROOT / 'local-media/haven'


class Nursery:
    """Load the members of a set once, dropping the catalogue layout."""

    def __init__(self, parent):
        self.root = parent
        self.plants = {}

    def meshes(self, name):
        if name not in self.plants:
            src = SOURCE / name / (name + '.gltf')
            if not src.is_file():
                raise FileNotFoundError(f"Restore {name} with python tools/assets.py")
            # Blender's glTF importer honors scene.unit_settings.scale_length.
            # Read in metres once before freezing the transform into each datablock.
            units = bpy.context.scene.unit_settings
            restore = units.scale_length
            try:
                units.scale_length = 1.0
                bpy.ops.import_scene.gltf(filepath=str(src), import_pack_images=True)
            finally:
                units.scale_length = restore
            plants = []
            for ob in sorted(bpy.context.selected_objects, key=lambda o: o.name):
                assert ob.type == 'MESH' and ob.parent is None
                data = ob.data
                data.transform(Matrix.Scale(1000, 4) @ ob.matrix_world.to_3x3().to_4x4())
                plants.append(data)
                bpy.data.objects.remove(ob, do_unlink=True)
            self.plants[name] = plants
        return self.plants[name]

    def place(self, name, position, size=1.0, angle=0.0, index=0, parent=None, lean=0.0):
        meshes = self.meshes(name)
        data = meshes[index % len(meshes)]
        scale = (size,) * 3 if isinstance(size, (int, float)) else size
        return link(data.name, data, parent or self.root, position, (0.0, lean, angle), scale)


def surface(
    name,
    image_set,
    scale,
    tint=(1, 1, 1),
    grain=1,
    wet=0.0,
    spin=0.0,
    shift=(0, 0, 0),
    coat=0.0,
    world=False,
):
    """Object-space box projection keeps the physical texture size across instances."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    s = Shader(name)
    c = s.node('TexCoord', -1560, 250).outputs['Object']
    if world:
        c = s.node('NewGeometry', -1560, 250).outputs['Position']
    m = s.node('Mapping', -1340, 245)
    s.settings(
        m, dict(Vector=c, Scale=tuple(1.0 / v for v in scale), Rotation=(0.0, 0.0, spin), Location=shift)
    )

    def tile(key, height):
        path = SOURCE / image_set / (key + '.jpg')
        image = bpy.data.images.load(str(path), check_existing=True)
        image.name = image_set + ' – ' + key
        if key != "Diffuse":
            image.colorspace_settings.name = 'Non-Color'
        n = s.node('TexImage', -1050, height, image=image, projection='BOX', projection_blend=0.14)
        s.assign(n, 0, m.outputs[0])
        return n.outputs['Color']

    diffuse = tile("Diffuse", 495)
    rough = tile("Rough", 90)
    disp = tile("Displacement", -310)
    mult = s.node('VectorMath', -550, 475, operation='MULTIPLY')
    s.assign(mult, 0, diffuse)
    s.assign(mult, 1, tint)
    polished = s.math("MULTIPLY", rough, 1.0 - wet, -510, 80)
    return s.finish(
        s.bsdf(
            mult.outputs[0],
            polished,
            Normal=s.bump(disp, 0.72, grain),
            Coat_Weight=coat,
            Coat_Roughness=0.172,
        )
    )
