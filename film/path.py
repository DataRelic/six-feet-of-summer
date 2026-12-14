"""Non-uniform Hermite choreography. Keys can fall anywhere in the performance."""

from bisect import bisect_right

from music import bar


def slope(a, b, left, right):
    # Weighted harmonic mean of the secants stops smoothly at a change of direction.
    if a * b <= 0.0:
        return 0.0
    return 3.0 * (left + right) / ((left + 2.0 * right) / a + (2.0 * left + right) / b)


class Path:
    """Shape-preserving cubic interpolation in each channel, measured in seconds."""

    def __init__(self, points):
        self.t = [p[0] for p in points]
        self.values = [p[1:] for p in points]
        self.d = []
        assert all(len(v) == len(self.values[0]) for v in self.values)
        h = [b - a for a, b in zip(self.t, self.t[1:])]
        assert h and min(h) > 0
        slopes = [[(y - x) / dt for x, y in zip(a, b)] for a, b, dt in zip(self.values, self.values[1:], h)]
        self.d.append(slopes[0])
        for i in range(1, len(slopes)):
            self.d.append([slope(a, b, h[i - 1], h[i]) for a, b in zip(slopes[i - 1], slopes[i])])
        self.d.append(slopes[-1])

    def __call__(self, t):
        i = min(len(self.t) - 2, max(0, bisect_right(self.t, t) - 1))
        span = self.t[i + 1] - self.t[i]
        u = (t - self.t[i]) / span
        if u < 0 or u > 1:
            idx = i + int(u > 1)
            return tuple(v + (t - self.t[idx]) * s for v, s in zip(self.values[idx], self.d[idx]))
        c = u * u * (3 - 2 * u)
        p, q = span * u * (1.0 - u) ** 2, span * u * u * (u - 1.0)
        return tuple(
            x + (y - x) * c + a * p + b * q
            for x, y, a, b in zip(self.values[i], self.values[i + 1], self.d[i], self.d[i + 1])
        )


def phrase(*rows):
    return Path([(bar(at), *value) for at, *value in rows])
