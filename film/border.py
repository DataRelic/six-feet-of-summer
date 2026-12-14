"""Scenery and wind. Long stems pivot below frame, never about their heads."""

from math import sin, cos, pi, tau, exp
from random import Random

from mathutils import Vector as V, Euler

from music import thrum
from stage import link, group, Z, ORIGIN, smooth, Surface
import botany


def shock(t, onset, rate=4.6):
    dt = max(0, t - onset)
    return sin(dt * rate) * exp(-1.08 * dt)


def wind(t, x=0.0, y=0.0):
    w = t - 0.00264 * x + 0.00147 * y
    # Three travelling disturbances along the border, plus the low bow attacks.
    return (
        0.61 * sin(1.616 * w + 0.3)
        + 0.25 * sin(3.27 * w + 1.4)
        + 0.125 * sin(5.24 * w)
        + 0.044 * sin(10.54 * w + 2)
        + 0.028 * thrum(w)
    )


class Border:
    def __init__(self, take, seed, strength=1.0, center=ORIGIN):
        self.take = take
        self.rng = Random(seed)
        self.center = V(center)
        self.strength = strength
        self.root = group("03 | The border")

    def sway(self, ob, height, amplitude, hit=None, fall=0, delay=0.0, step=2):
        theta = ob.rotation_euler.copy()
        start = ob.location.copy()
        t0 = self.rng.uniform(-0.38, 0.38) + delay
        foot = start - theta.to_matrix() @ (Z * height)

        def pose(t):
            w = wind(t + t0, start.x, start.y)
            dx = amplitude * self.strength * w
            dy = amplitude * 0.28 * sin(t * 2.31 + start.x * 0.06 + t0)
            if hit is not None:
                off = t - hit
                dx -= fall * (
                    smooth(-0.21, 0.133, off) * (0.34 + 0.54 * exp(-0.94 * max(0, off)))
                    + 0.22 * shock(t, hit, 8.7)
                )
                dy += fall * 0.25 * shock(t, hit - 0.04)
            e = Euler((theta.x + dy, theta.y + dx, theta.z - 0.091 * w))
            pose = {'rotation_euler': e}
            if height:
                pose['location'] = foot + e.to_matrix() @ (Z * height)
            return pose

        self.take.animate(ob, pose, step=step)
        return ob

    def spike(
        self,
        p,
        tilt=0.11,
        depth=0.0,
        spin=0.0,
        scale=1,
        lod=1,
        bend=0.048,
        hit=None,
        fall=0.49,
        variant=None,
    ):
        var = variant if variant is not None else self.rng.randrange([6, 5, 3][lod])
        da = botany.lavender(var, lod)
        ob = link("Lavender", da, self.root, p, (depth, tilt, spin), (scale,) * 3)
        return self.sway(ob, 83 * scale, bend, hit, fall, step=1 if hit else 3)

    def sun(self, p, tilt=0.2, depth=0.88, spin=0.03, scale=1.0, lod=1, bend=0.044, hit=None, fall=0.24):
        da = botany.calendula(self.rng.randrange(2), lod)
        ob = link("Home | Marigold", da, self.root, p, (depth, tilt, spin), (scale,) * 3)
        return self.sway(ob, 47 * scale, bend, hit, fall)

    def blade(self, p, tilt=0.24, depth=0.0, spin=0.0, scale=1, lod=1, bend=0.075, hit=None, fall=0.62):
        da = botany.grass(self.rng.randrange(12), lod)
        ob = link("Sedge", da, self.root, p, (depth, tilt, spin), (scale,) * 3)
        return self.sway(ob, 0, bend, hit, fall, step=1 if hit else 3)

    def leaf(self, p, rot, length=94, width=33, curve=1, lod=1, seed=0, wet=True, bend=0.026):
        da = botany.dock(seed, length, width, curve, wet, lod)
        ob = link("Dock", da, self.root, p, rot)
        return self.sway(ob, 0, bend, step=3) if bend else ob

    def thicket(
        self,
        extent=160.0,
        flowers=1.0,
        grass=1.0,
        floor=-49,
        depth=1.0,
        direction=0.0,
        clear=0.0,
        sunny=0.0,
        opening=None,
    ):
        """Set dressing beyond the flight lane. Hero contacts are staged separately."""
        rng = self.rng
        rand = rng.uniform
        o = self.center
        right, back = V((cos(direction), sin(direction), 0)), V((-sin(direction), cos(direction), 0))

        def position(x, y, z):
            return o + right * x + back * y + Z * z

        # The darkest silhouettes are at the back. Break their tops to let the sky in.
        for y0, spread, n in [(156, 152, 91), (72, 76, 47), (32, 37, 27)]:
            for _ in range(int(n * grass * (extent + 190) / 350)):
                x = rand(-0.5 * extent - 0.63 * y0, 0.5 * extent + 0.63 * y0)
                y = clear + rand(y0, y0 + spread) * depth
                q = rand(0.0, 1.0)
                scale = rand(0.67, 1.45) * (0.79 + 0.24 * y0 / 100)
                if q < 0.12:
                    scale *= 1.42
                p = position(x, y, floor - rand(24, 85))
                tilt, lean, swivel = rand(-0.67, 0.71), rand(-0.29, 0.27), rand(-1.39, 1.39)
                if y0 <= 72:
                    swivel *= 0.66
                    # Keep the stalk beyond the flight path even at full extension.
                    lean = min(lean, 0.035 + sin(swivel) * sin(tilt) - 0.105)
                self.blade(p, tilt, lean, direction + swivel, scale, int(y0 < 40))
        for y0, spread, n in [(95, 114, 27), (46, 48, 9), (23, 27, 4)]:
            for _ in range(int(n * flowers * (extent + 125) / 285)):
                x = rand(-0.5 * extent - 0.54 * y0, 0.5 * extent + 0.54 * y0)
                y = clear + rand(y0, y0 + spread) * depth
                z = rand(floor - 12, 51 if y0 > 47 else 27)
                p = position(x, y, z)
                if rng.random() < sunny:
                    self.sun(
                        p,
                        rand(-0.48, 0.47),
                        rand(0.33, 1.04),
                        direction + rand(-0.5, 0.5),
                        rand(0.56, 1.08),
                        int(y0 < 35),
                    )
                else:
                    self.spike(
                        p,
                        rand(-0.5, 0.53),
                        rand(-0.23, 0.24),
                        direction + rand(-0.22, 0.23),
                        rand(0.76, 1.27),
                        int(y0 < 47),
                    )
        for _ in range(int((extent + 140) * 0.078)):
            x = rand(-0.62 * extent - 32, 0.62 * extent + 32)
            p = position(x, rand(29, 225) * depth + clear, floor + rand(-33, 34))
            self.leaf(
                p,
                (rand(-0.93, 0.91), rand(-0.72, 0.72), direction + rand(-1.34, 1.32)),
                142,
                48,
                seed=rng.randrange(5),
                lod=0,
            )
        if opening:
            yaw, aperture, height = opening
            for ob in self.root.children:
                delta = ob.location - o
                along = delta.dot(back)
                if along <= 46:
                    continue
                dx = delta.dot(right) - along * yaw
                half = (along + 30) * aperture
                if abs(dx) < half:
                    # Leave a lane between the taller plants for the setting sun.
                    ob.delta_location = right * ((half - abs(dx)) * (1 if dx > 0 else -1))
        self.hedge(extent, direction, depth, clear, floor, opening)

    def hedge(self, extent, angle, depth, clear, floor, opening):
        """Curled leaves beyond the lavender give the water a mottled green reflection."""
        rng = self.rng
        mesh = Surface()
        for _ in range(int(490 + extent * 0.65)):
            x = rng.uniform(-extent * 0.5 - 370, extent * 0.5 + 370)
            y = rng.uniform(240, 665) * depth + clear
            z = rng.uniform(floor - 159, 138)
            o = self.center + V((x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle), z))
            if opening and abs(x - y * opening[0]) < (y + 30) * opening[1] + 65 and z > opening[2] - 65:
                o.z -= 315
            r = rng.uniform(17, 68)
            q = Euler((rng.uniform(-1.75, 1.7), rng.uniform(-1, 1), rng.uniform(0, tau)))
            rows = []
            for i in range(9):
                u = i / 8
                rows.append(
                    [
                        o
                        + q.to_matrix()
                        @ V(
                            (
                                r * (2 * u - 1),
                                r * 0.43 * sin(u * pi) ** 0.85 * v,
                                r * (0.13 * v * v + 0.23 * sin(u * 3.8)),
                            )
                        )
                        for v in (-1, 0, 1)
                    ]
                )
            mesh.grid(rows, rng.choice((0, 0, 3, 1, 4)), flip=True)
        mesh.finish("Hawthorn | Beyond the fence", botany.leaves(), self.root)
