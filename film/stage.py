"""Shared Blender construction tools. One scene unit is one millimetre."""

from math import cos, sin, pi, tau, exp, sqrt

import bpy
import numpy as np
from mathutils import Vector as V, Quaternion

from music import FPS, seconds

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
ORIGIN = V((0, 0, 0))


def clamp(x, low=0.0, high=1.0):
    return min(high, max(low, x))


def smooth(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def bell(t, peak, sigma):
    return exp(-0.5 * ((t - peak) / sigma) ** 2)


def mix(a, b, t):
    return a + (b - a) * t


def arc(a, b, c, t):
    return a * (1 - t) ** 2 + b * (2 * t * (1 - t)) + c * t**2


def cubic(a, b, c, d, t):
    return a * (1 - t) ** 3 + b * (3 * t * (1 - t) ** 2) + c * (3 * t * t * (1 - t)) + d * t**3


def bezier(points, n=16):
    return [cubic(*map(V, points), j / n) for j in range(n + 1)]


def link(name, data, parent=None, loc=ORIGIN, rotation=None, scale=None):
    obj = bpy.data.objects.new(name, data)
    if parent is not None:
        collection = parent.users_collection[0]
        obj.parent = parent
    else:
        collection = bpy.context.scene.collection
    collection.objects.link(obj)
    obj.location = loc
    if rotation is not None:
        if isinstance(rotation, Quaternion):
            obj.rotation_mode = 'QUATERNION'
            obj.rotation_quaternion = rotation
        else:
            obj.rotation_euler = rotation
    if scale is not None:
        obj.scale = scale
    return obj


def group(name, parent=None, loc=ORIGIN, rotation=None):
    obj = link(name, None, parent, loc, rotation)
    obj.empty_display_size = 0.45
    return obj


def unit_vector(rng):
    u, a = rng.uniform(-1, 1), rng.random() * tau
    r = sqrt(1 - u * u)
    return V((r * cos(a), r * sin(a), u))


def basis(direction):
    axis = V(direction).normalized()
    side = axis.cross(Z if abs(axis.z) < 0.95 else X).normalized()
    return side, axis.cross(side)


def sphere_mesh(rings, steps):
    verts = [(0, 0, -1)]
    faces = []
    for i in range(1, rings):
        a = pi * i / rings
        for j in range(steps):
            b = tau * j / steps
            verts.append((sin(a) * cos(b), sin(a) * sin(b), -cos(a)))
            x = 1 + (i - 1) * steps + j
            y = 1 + (i - 1) * steps + (j + 1) % steps
            if i == 1:
                faces.append((0, y, x))
            else:
                faces.append((x - steps, y - steps, y, x))
    end = len(verts)
    verts.append((0, 0, 1))
    for j in range(steps):
        faces.append((end - steps + j, end - steps + (j + 1) % steps, end))
    return verts, faces


class Surface:
    """Batch fine detail into a few meshes. Keep moving parts separate."""

    def __init__(self):
        self.v, self.f, self.mi = [], [], []

    def add(self, vertices, faces, slot=0):
        offset = len(self.v)
        self.v.extend(vertices)
        for face in faces:
            self.f.append(tuple(x + offset for x in face))
            self.mi.append(slot)

    def grid(self, rows, slot=0, loop=False, flip=False):
        start = len(self.v)
        size = len(rows[0])
        for row in rows:
            self.v.extend(row)
        for i in range(len(rows) - 1):
            k = start + i * size
            for j in range(size if loop else size - 1):
                u, v = k + j, k + (j + 1) % size
                face = (u, v, v + size, u + size)
                self.f.append(face[::-1] if flip else face)
                self.mi.append(slot)

    def ellipsoid(self, center, radii, slot=0, steps=12, rings=7, rotation=None, deform=None):
        vertices, faces = sphere_mesh(rings, steps)
        rx, ry, rz = radii
        C = V(center)
        points = []
        for xyz in vertices:
            x, y, z = deform(*xyz) if deform else xyz
            p = V((rx * x, ry * y, rz * z))
            points.append(C + (rotation @ p if rotation else p))
        self.add(points, faces, slot)

    def tube(self, centers, radius, slot=0, sides=8, cap=True, flatten=1.0):
        pts = [V(c) for c in centers]
        last = len(pts) - 1
        axis = (pts[1] - pts[0]).normalized()
        u, v = basis(axis)
        rows = []
        for i, p in enumerate(pts):
            tangent = (pts[min(last, i + 1)] - pts[max(0, i - 1)]).normalized()
            if tangent.length > 0.1:
                u = axis.rotation_difference(tangent) @ u
                v = tangent.cross(u)
                axis = tangent
            r = radius(i / last) if callable(radius) else radius
            rows.append(
                [
                    p + u * (r * cos(tau * k / sides)) + v * (r * flatten * sin(tau * k / sides))
                    for k in range(sides)
                ]
            )
        start = len(self.v)
        self.grid(rows, slot, loop=True)
        if cap:
            self.f.extend(
                [
                    tuple(reversed(range(start, start + sides))),
                    tuple(range(len(self.v) - sides, len(self.v))),
                ]
            )
            self.mi.extend([slot, slot])

    def data(self, name, materials, smooth_shade=True):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        if smooth_shade:
            mesh.polygons.foreach_set("use_smooth", np.ones(len(self.f), dtype=bool))
        if not isinstance(materials, (tuple, list)):
            materials = [materials]
        for mat in materials:
            if mat:
                mesh.materials.append(mat)
        if len(materials) > 1:
            mesh.polygons.foreach_set("material_index", np.array(self.mi, dtype=np.int32))
        mesh.update()
        return mesh

    def finish(self, name, materials, parent=None, loc=ORIGIN, rotation=None, smooth_shade=True):
        return link(name, self.data(name, materials, smooth_shade), parent, loc, rotation)


def sphere_data(material, detail=24):
    name = f"Lens • {material.name} • {detail}"
    if name not in bpy.data.meshes:
        s = Surface()
        s.add(*sphere_mesh(max(3, detail // 2), detail))
        return s.data(name, material)
    return bpy.data.meshes[name]


def oval(name, loc, radii, mat, parent=None, rotation=None, detail=32):
    return link(name, sphere_data(mat, detail), parent, loc, rotation, radii)


def strands(name, positions, radii, mat, parent):
    """Native Cycles curves from an array of shape (filaments, points, 3)."""
    pos = np.asarray(positions, dtype=np.float32)
    data = bpy.data.hair_curves.new(name)
    data.add_curves([pos.shape[1]] * pos.shape[0])
    data.attributes['position'].data.foreach_set("vector", pos.ravel())
    width = data.attributes.new("radius", 'FLOAT', 'POINT')
    width.data.foreach_set("value", np.asarray(radii, dtype=np.float32).ravel())
    data.materials.append(mat)
    return link(name, data, parent)


class Take:
    """Bake sampled motion to portable, editable actions, including shutter handles."""

    def __init__(self, start, end, events=()):
        self.start, self.end = start, end
        self.events = events

    def at(self, *times):
        """Include the instants of contact on both sides of a collision."""
        return Take(self.start, self.end, (*self.events, *times))

    def frames(self, step=1):
        # Retain handles so the shutter remains open across hard edits.
        ticks = np.arange(self.start - 1, self.end + 1.00001, step)
        for instant in self.events:
            f = instant * FPS + 1
            if ticks[0] < f < ticks[-1] and np.min(abs(ticks - f)) > 0.001:
                ticks = np.insert(ticks, np.searchsorted(ticks, f), f)
        return ticks

    def animate(self, obj, sample, step=1, frames=None):
        frames = self.frames(step) if frames is None else np.asarray(frames)
        poses = [sample(seconds(float(f))) for f in frames]
        self.write(obj, frames, {key: [p[key] for p in poses] for key in poses[0]})

    @staticmethod
    def write(obj, frames, channels):
        ad = obj.animation_data_create()
        if not ad.action:
            act = bpy.data.actions.new(obj.name + ' | Performance')
            slot = act.slots.new(obj.id_type, obj.name)
            ad.action = act
            ad.action_slot = slot
            strip = act.layers.new('Animation').strips.new(type='KEYFRAME')
            bag = strip.channelbags.new(slot)
        else:
            bag = ad.action.layers[0].strips[0].channelbag(ad.action_slot)
        count = len(frames)
        linear = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
        for path, values in channels.items():
            if path == 'rotation_quaternion':
                # Quaternions q and -q describe the same orientation. Stay on one arc at
                # release, including when the world transform replaces a parent's rotation.
                values = stable_quaternions([Quaternion(q) for q in values])
            data = np.asarray(values, dtype=np.float32).reshape(count, -1)
            for j, vals in enumerate(data.T):
                c = bag.fcurves.new(path, index=j)
                points = c.keyframe_points
                points.add(count)
                points.foreach_set('co', np.column_stack((frames, vals)).astype(np.float32).ravel())
                points.foreach_set('interpolation', np.full(count, linear, dtype=np.int32))
                c.update()


def aim(direction, roll=0):
    return V(direction).to_track_quat('-Z', 'Y') @ Quaternion(Z, roll)


def stable_quaternions(seq):
    out = []
    for q in seq:
        if out and out[-1].dot(q) < 0:
            q = -q
        out.append(q)
    return out


def camera(take, path, blades=9):
    """path(t) returns eye, target, focal length, focus point, iris, bank."""
    data = bpy.data.cameras.new('Heliotrope | Macro')
    cam = link('01 | Camera', data)
    cam.rotation_mode = 'QUATERNION'
    data.clip_start, data.clip_end = 0.035, 30000
    data.dof.use_dof = True
    data.dof.aperture_blades = blades
    data.dof.aperture_rotation = 0.21
    data.dof.aperture_ratio = 1.08
    frames = take.frames()
    poses = [path(seconds(f)) for f in frames]
    qs = [aim(V(center) - V(eye), roll) for eye, center, _, _, _, roll in poses]
    take.write(
        cam, frames, {'location': [p[0] for p in poses], 'rotation_quaternion': stable_quaternions(qs)}
    )
    focus = [(V(p[3]) - V(p[0])).dot((V(p[1]) - V(p[0])).normalized()) for p in poses]
    take.write(
        data,
        frames,
        {
            'lens': [p[2] for p in poses],
            'dof.focus_distance': focus,
            # Cycles computes aperture in metres irrespective of the UI unit scale.
            'dof.aperture_fstop': [p[4] * 0.001 for p in poses],
        },
    )
    bpy.context.scene.camera = cam
    return cam
