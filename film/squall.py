"""Flexible stems and the beads stripped from them. Meshes bend in arc length."""

from math import cos, exp
from random import Random

import numpy as np
from mathutils import Vector as V, Euler

from stage import Surface, X, Y, Z, ORIGIN, link, clamp, smooth, unit_vector
from music import seconds, thrum
from border import wind
from rain import shape_sequence
import pigment as mat


def bent(points, length, bend, foot=-115):
    """Circular elastic arc followed by a stiff, tangent flower head.

    points are object coordinates. length excludes the comparatively rigid head.
    """
    x, y, z = np.asarray(points, dtype=np.float32).T
    if abs(bend) < 1e-6:
        return np.column_stack((x, y, z))
    k = bend / length
    h = z - foot
    distance = np.clip(h, 0.0, length)
    a = k * distance
    up, over = np.cos(a), np.sin(a)
    extension = h - distance
    return np.column_stack(
        ((1.0 - up) / k + x * up + extension * over, y, foot + over / k - x * over + extension * up)
    )


def bow(
    take,
    mesh,
    parent,
    name,
    loc,
    angles,
    size,
    response,
    length=86,
    foot=-115,
    span=(-1.56, 0.36),
    steps=12,
):
    """Bake a family of arc-length poses and key two adjacent ones at a time."""
    data = mesh.copy()
    ob = link(name, data, parent, loc, angles, (size,) * 3)
    original = np.empty(3 * len(data.vertices), dtype=np.float32)
    data.vertices.foreach_get('co', original)
    points = original.reshape(-1, 3)
    ob.shape_key_add(name="Straight")
    samples = np.linspace(span[0], span[1], steps + 1)
    keys = []
    for a in samples:
        sk = ob.shape_key_add(name=f"Bend {a:+.3f}", from_mix=False)
        sk.data.foreach_set("co", bent(points, length, a, foot).astype(np.float32).ravel())
        keys.append(sk)
    frames = take.frames(0.5)
    values = np.array(
        [clamp((response(seconds(f)) - span[0]) / (span[1] - span[0])) * steps for f in frames]
    )
    take.write(
        data.shape_keys,
        frames,
        {sk.path_from_id("value"): np.maximum(0.0, 1.0 - np.abs(values - i)) for i, sk in enumerate(keys)},
    )
    ob.cycles.use_deform_motion = True
    mat3 = Euler(angles).to_matrix()

    def world(t, xyz):
        a = clamp(response(t), *span)
        return V(loc) + mat3 @ (V(bent([xyz], length, a, foot)[0]) * size)

    return ob, world


def whip(when, power, duration=0.343, hold=0.27, phase=0.0):
    """A moving pressure front, a whiplash and a damped return to wind."""

    def force(t):
        u = (t - when) / duration
        spring = max(0.0, u - 0.46)
        tremble = 0.049 * wind(t + phase) + 0.0085 * thrum(t - 0.063)
        attack = smooth(-0.46, 0.575, u)
        recover = hold + (1.0 - hold) * cos(1.58 * spring) * exp(-0.88 * spring)
        return tremble - power * attack * recover

    return force


def burst(
    take,
    when,
    position,
    velocity=(-22, -5, 7),
    count=139,
    scatter=15.6,
    size=1.0,
    seed=5367,
    gravity=46.0,
    spread=(3.0, 3.0, 4.0),
    life=1.83,
    material=None,
    parent=None,
    name="Released dew",
):
    """Ballistic spray inherits the velocity of the surface at release."""
    rng = Random(seed)
    geo = Surface()
    pos, vel, birth, lengths = [], [], [], []
    for _ in range(count):
        direction = unit_vector(rng)
        pos.append(V(position) + V([a * b for a, b in zip(direction, spread)]) * rng.random())
        speed = rng.uniform(0.21, 1.18) * scatter
        v = V(velocity) * rng.uniform(0.25, 1.19) + unit_vector(rng) * speed
        vel.append(v)
        birth.append(rng.uniform(-0.047, 0.088))
        r = (0.023 + 0.29 * rng.random() ** 3.75) * size
        start = len(geo.v)
        geo.ellipsoid(
            ORIGIN,
            (r, r, r * (1.0 + 0.58 * rng.random())),
            steps=8,
            rings=5,
            rotation=Z.rotation_difference(v.normalized()),
        )
        lengths.append(len(geo.v) - start)
    base = np.asarray(geo.v, dtype=np.float32)

    def ballistic(age):
        elapsed = np.maximum(0.0, age - np.asarray(birth))
        offset = np.asarray(pos) + np.asarray(vel) * elapsed[:, None]
        offset[:, 0] -= 2.43 * elapsed**2
        offset[:, 2] -= 0.5 * gravity * elapsed**2
        grow = np.clip(elapsed * 18, 0, 1) * np.clip((life - age) * 2.86, 0, 1)
        return np.repeat(offset, lengths, axis=0) + base * np.repeat(grow, lengths)[:, None]

    ages = np.linspace(-0.06, life, 26)
    states = [ballistic(a) for a in ages]
    geo.v = states[0].tolist()
    ob = geo.finish(name, material or mat.spindrift(), parent)
    shape_sequence(take, ob, when + ages, states)
    ob.cycles.use_deform_motion = True
    return ob


def vortices(take, fly, seed, count=800, size=1.0, from_time=None, to_time=None, wind_speed=17.0):
    """Shed water from the moving wingtips and advect it in paired trailing vortices."""
    import bee
    from stage import sphere_mesh

    rng = np.random.default_rng(seed)
    start = from_time if from_time is not None else seconds(take.start) - 0.549
    end = to_time if to_time is not None else seconds(take.end)
    times = np.linspace(start - 0.058, end + 1.46, int(15 * (end - start + 1.518)))
    births = rng.uniform(start, end, count)
    signs = rng.choice([-1, 1], size=count)
    pos, velocity, downstream, lateral, lift = [], [], [], [], []
    for t, s in zip(births, signs):
        p = fly(t)
        entry = bee.tip(t, s, p)
        exit = bee.tip(t + 0.005, s, fly(t + 0.005))
        pos.append(entry)
        velocity.append((exit - entry) * 26.0)
        downstream.append(p.attitude @ -X)
        lateral.append(p.attitude @ (Y * s))
        lift.append(p.attitude @ Z)
    positions = np.asarray(pos)
    velocities = np.asarray(velocity)
    downstream, lateral, lift = map(np.asarray, (downstream, lateral, lift))
    geo = Surface()
    jitter = rng.normal(size=(count, 3))
    strength = rng.uniform(0.55, 1.14, (count, 1))
    sizes = (0.014 + rng.uniform(size=count) ** 3 * 0.109) * size
    verts, faces = sphere_mesh(3, 6)
    for r in sizes:
        geo.add(np.asarray(verts) * r, faces, int(r > 0.11))
    base = np.asarray(geo.v).reshape(count, -1, 3)

    def release(t):
        dt = np.maximum(0.0, t - births)[:, None]
        angle = 11.5 * dt * strength
        radius = (1.0 - np.exp(-7.0 * dt)) * strength * 2.24
        vortex = radius * (lateral * (1.0 - np.cos(angle)) - lift * np.sin(angle))
        thrust = velocities * (1.0 - np.exp(-7.3 * dt)) * 0.135
        trail = (wind_speed * downstream - 7.0 * lift) * dt + dt * jitter * 3.13
        center = positions + thrust + vortex + trail
        fade = np.clip(dt * 26.0, 0, 1) * np.clip((1.26 - dt) * 1.496, 0, 1)
        return (center[:, None, :] + base * fade[:, :, None]).reshape(-1, 3).astype('f')

    states = [release(t) for t in times]
    geo.v = states[0].tolist()
    ob = geo.finish("Wingtip vortices", [mat.spindrift(), mat.water()])
    shape_sequence(take, ob, times, states)
    ob.cycles.use_deform_motion = True
    return ob
