"""Macrophotography of the compound eyes.

A dual icosphere covers the curved cornea without a UV seam. Each junction belongs
to three adjacent lenses. Half of the shell is buried in the head.
"""

from math import atan2, sin, cos
from random import Random

import bmesh
import bpy
from mathutils import Vector as V, Euler

import pigment as mat
from stage import Surface, link, Z, basis

RADII = V((0.915, 0.76, 1.442))
CENTER = V((1.02, -1.60, 0.12))


def center(side):
    return V((CENTER.x, side * abs(CENTER.y), CENTER.z))


def seat(side):
    return Euler((side * 0.065, -0.29, -side * 0.55))


def unit_to_surface(unit, height=0.0):
    return RADII * unit + (V((unit.x / RADII.x, unit.y / RADII.y, unit.z / RADII.z)).normalized() * height)


def focus(t, pose, eye, side=None):
    """Point of support of the ellipsoid in the viewer's direction, in millimetres."""
    from bee import swivel, HEAD

    orientation = pose.attitude @ Euler(swivel(t, pose)).to_quaternion()
    origin = pose.point(HEAD)
    d = orientation.inverted() @ (V(eye) - origin)
    if side is None:
        side = 1 if d.y > 0 else -1
    a = seat(side).to_quaternion()
    c = center(side)
    normal = a.inverted() @ (d - c)
    support = unit_to_surface((RADII * normal).normalized())
    return origin + orientation @ (c + a @ (support * 0.906))


def lenses():
    key = "Cornea | 10242 microlenses"
    if key in bpy.data.meshes:
        return bpy.data.meshes[key]
    source = bmesh.new()
    bmesh.ops.create_icosphere(source, subdivisions=6, radius=1.0)
    source.faces.index_update()
    source.verts.index_update()
    mesh = Surface()
    rng = Random(5497)
    # Fresnel edges keep the eye readable in shade. Effective relief is below a micron.
    tinctures = [
        ((0.0037, 0.0026, 0.0021), 0.192),
        ((0.0077, 0.0047, 0.0034), 0.173),
        ((0.0053, 0.0037, 0.0033), 0.191),
        ((0.0084, 0.0046, 0.0024), 0.208),
        ((0.0037, 0.0031, 0.0043), 0.183),
        ((0.0027, 0.0017, 0.0013), 0.263),
    ]
    materials = [
        mat.solid(
            f"Lenslet | {j:02}",
            color,
            gloss,
            Metallic=0.194,
            Coat_Weight=0.471 if j < 5 else 0.252,
            Coat_Roughness=0.106,
            Coat_IOR=1.41,
        )
        for j, (color, gloss) in enumerate(tinctures)
    ]
    junctions = [f.calc_center_median().normalized() for f in source.faces]
    mesh.v = [unit_to_surface(p) for p in junctions]
    for v in source.verts:
        p = v.co.normalized()
        along, up = basis(p)
        order = [f.index for f in v.link_faces]
        order.sort(key=lambda i: atan2(junctions[i].dot(up), junctions[i].dot(along)))
        if (junctions[order[0]] - p).cross(junctions[order[1]] - p).dot(p) < 0:
            order.reverse()
        height = rng.uniform(0.000587, 0.000796)
        apex = len(mesh.v)
        mesh.v.append(unit_to_surface(p, height))
        slot = rng.choice((0, 1, 1, 2, 2, 2, 2, 2, 2, 2, 3, 4))
        for i in order:
            mesh.v.append(unit_to_surface(p.lerp(junctions[i], 0.926).normalized(), 0.212 * height))
        for j, i in enumerate(order):
            k = (j + 1) % len(order)
            a, b = apex + 1 + j, apex + 1 + k
            mesh.f.extend([(apex, a, b), (a, i, order[k], b)])
            mesh.mi.extend((slot, 5))
    source.free()
    return mesh.data(key, materials)


def eye(root, side, wet):
    """A continuous tessellated surface. A few pinned drops catch the upper light."""
    ob = link('Compound eye', lenses(), root, center(side), seat(side))
    if wet:
        rng = Random(6267 + side)
        beads = Surface()
        for j in range(29):
            az = side * rng.uniform(0.692, 2.181)
            el = rng.uniform(0.693, 1.331) if j % 4 else rng.uniform(-1.219, -0.53)
            u = V((cos(az) * cos(el), sin(az) * cos(el), sin(el)))
            r = 0.007 + 0.047 * rng.random() ** 3.4
            n = V((u.x / RADII.x, u.y / RADII.y, u.z / RADII.z)).normalized()
            beads.ellipsoid(
                unit_to_surface(u, r * 0.193),
                (r, r, r * 0.838),
                steps=14,
                rings=8,
                rotation=Z.rotation_difference(n),
            )
        beads.finish("Tears | Pinned spray", mat.water(), ob)
    return ob
