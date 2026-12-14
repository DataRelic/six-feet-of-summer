"""The garden, composed in stereo at 48 kHz around the unretimed performance."""

import sys
from pathlib import Path

import numpy as np
from scipy import signal
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'film'))
from music import ROOT, RECORDING, END, MUSIC_IN, TEA, bar, verify_audio

SR = 48000
N = END * SR
RNG = np.random.default_rng(1792)


def level(db):
    return 10.0 ** (db / 20)


def timebase(duration):
    return np.arange(round(duration * SR)) / SR


def env(t, points):
    xp, yp = zip(*points)
    return np.interp(t, xp, yp)


def noise(length, lo, hi, order=2):
    sos = signal.butter(order, (lo, hi), btype='bandpass', output='sos', fs=SR)
    a = signal.sosfilt(sos, RNG.standard_normal(length))
    return a / max(0.001, np.std(a))


def place(track, when, samples, db, pan=0.0, room=0.0):
    # Constant-power panning, a short interaural delay and a few soft outdoor returns.
    theta = (pan + 1) * np.pi / 4
    start = int(when * SR)
    g = level(db)
    for c, ratio in enumerate((np.cos(theta), np.sin(theta))):
        offset = start + round(max(0, (1 - 2 * c) * pan) * SR * 0.00052)
        lo, hi = max(0, -offset), min(N - offset, len(samples))
        if lo < hi:
            track[offset + lo : offset + hi, c] += samples[lo:hi] * (g * ratio)
    if room:
        for dt, loss, p in ((0.027, 8, -0.56), (0.049, 10, 0.37), (0.084, 14, 0.8), (0.142, 17, -0.26)):
            place(track, when + dt, samples, db - loss + 20 * np.log10(room), p)


def drop(low, length):
    t = timebase(length)
    # Air trapped below the point of contact. The bubble shrinks, so its pitch rises.
    v = low * (t + 0.42 * t * t / length)
    tick = np.sin(2 * np.pi * v) * np.exp(-t * 6.7 / length)
    tap = RNG.standard_normal(len(t)) * np.exp(-t * 480)
    return (tick + 0.291 * tap) * (1.0 - np.exp(-t * 1900))


def splash(track, t0, db, pan, size=1.0):
    t = timebase(1.38 * size)
    u = t / size
    peak = (1 - np.exp(-u * 96)) * np.exp(-u * 5.1)
    body = np.sin(2 * np.pi * (137 * u - 92 * u * u + 31 * u**3)) * np.exp(-u * 8.6)
    impulse = (noise(len(t), 37, 202, 3) * 0.633 + body) * peak
    place(track, t0 - 0.008, impulse, db, pan, 0.75)
    for side in (-1, 1):
        sheet = noise(len(t), 346, 5090, 2) * peak * (0.17 + 0.22 * np.exp(-8 * u))
        sheet += noise(len(t), 130, 1380) * np.exp(-u * 4.7) * (1 - np.exp(-u * 21)) * 0.37
        place(track, t0 + side * 0.004, sheet, db - 6, pan * 0.6 + side * 0.4, 0.58)
    for _ in range(74):
        dt = RNG.exponential(0.205) * size
        tone = RNG.uniform(412, 3300) / size
        place(
            track,
            t0 + dt,
            drop(tone, RNG.uniform(0.023, 0.11) * size),
            db - RNG.uniform(15.0, 29.0) - dt * 5,
            RNG.uniform(-0.75, 0.75),
        )


def passby(track, at, gain, span=0.53, side=1, frequency=550):
    # Velocity changes the spectrum as well as the stereo position.
    t = timebase(span) - span * 0.48
    u = t / span
    whoosh = noise(len(t), 91, frequency) * 0.78 + noise(len(t), frequency, frequency * 5) * 0.18
    whoosh *= np.exp(-(np.abs(8 * u) ** 1.28)) * level(gain)
    pan = 0.91 * side * np.tanh(u * 8)
    first = round((at - span * 0.48) * SR)
    for c in (0, 1):
        track[first : first + len(t), c] += whoosh * np.sqrt(0.5 * (1 + (2 * c - 1) * pan))


def insect(track):
    # The audible wing frequency stays in the bee's world through the slow motion.
    # Use double precision for phase so a three-minute take cannot lose fine pitch.
    curve = [
        (0, -85),
        (3, -61),
        (5.4, -47),
        (7.2, -39),
        (8.74, -36),
        (9.85, -29),
        (10.24, -40),
        (14.54, -39),
        (15.76, -32),
        (16.3, -51),
        (bar(21), -47),
        (bar(29), -46),
        (bar(39.7), -37),
        (bar(41.122), -32),
        (bar(41.77), -55),
        (bar(43.04), -72),
        (bar(47.91), -66),
        (bar(48.37), -31),
        (bar(49.6), -44),
        (bar(51), -39),
        (bar(53), -34),
        (bar(53.81), -43),
        (bar(54.643), -31),
        (bar(55), -54),
        (bar(74), -43),
        (bar(79), -50),
        (bar(80.313) - 0.036, -33),
        (bar(80.313) + 0.083, -64),
        (bar(80.313) + 0.29, -53),
        (bar(80.313) + 0.626, -31),
        (bar(82), -43),
        (bar(85), -52),
        (bar(86), -38),
        (bar(87), -45),
        (bar(96), -47),
        (bar(101), -43),
        (bar(116), -44),
        (bar(120), -53),
        (bar(127), -46),
        (bar(130), -35),
        (162.12, -42),
        (162.49, -63),
        (163.16, -76),
    ]
    phase = 0.0
    knots = np.arange(-1.0, END + 1.0, 0.061)
    ways = RNG.normal(0.0, 2.8, len(knots))
    for start in range(0, 164, 4):
        t = timebase(4.0) + start
        frequency = (
            177.0
            + 5.8 * np.sin(11 * t)
            + 0.9 * np.sin(67 * t)
            + 4 * np.cos(2.28 * t)
            + np.interp(t, knots, ways)
        )
        frequency += env(
            t,
            [
                (0, -57),
                (6.1, -38),
                (7.1, -12),
                (9.96, 19),
                (10.56, 0),
                (bar(80.313) - 0.24, 0),
                (bar(80.313), 13),
                (bar(80.313) + 0.127, -84),
                (bar(80.313) + 0.213, -73),
                (bar(80.313) + 0.541, 21),
                (bar(80.313) + 0.933, 0),
                (160.6, 0),
                (161.8, 12),
                (162.33, -40),
                (162.8, -87),
            ],
        )
        phi = phase + np.cumsum(frequency) * (2 * np.pi / SR)
        phase = phi[-1]
        tone = sum(
            np.sin(k * phi + 0.4 * k * np.sin(2.6 * t) + k**2 * 0.17) * weight
            for k, weight in enumerate((1.0, 0.488, 0.31, 0.165, 0.126, 0.079, 0.029), 1)
        )
        tone *= 0.85 + 0.12 * np.cos(29 * t) + 0.123 * np.sin(t * 8.7) + 0.065 * np.sin(t * 62.3)
        tone += 0.067 * noise(len(t), 536, 1606)
        pan = 0.212 * np.sin(t * 2.05) + 0.135 * np.sin(t * 5.0)
        tone *= level(env(t, curve))
        track[start * SR : (start + 4) * SR, 0] += tone * np.sqrt(1.0 - pan)
        track[start * SR : (start + 4) * SR, 1] += tone * np.sqrt(1.0 + pan)


def sky(track):
    # A storm has a noise floor as well as a foreground.
    knots = np.arange(-1.0, END + 1.0, 0.314)
    for c in (0, 1):
        t = np.arange(N, dtype=np.float32) / SR
        density = env(
            t,
            [
                (0, -63),
                (2.0, -46),
                (8.0, -42),
                (10.0, -39),
                (12.0, -42),
                (26.0, -38),
                (55.0, -44),
                (64.0, -47),
                (73.0, -39),
                (102.0, -43),
                (108.0, -40),
                (113.0, -38),
                (136.0, -44),
                (149.0, -39),
                (162.0, -42),
                (165.0, -43),
                (170.0, -36),
                (175.0, -39),
                (180.0, -48),
            ],
        )
        beds = noise(N, 285, 7315, 1) * 0.45
        beds += noise(N, 83, 1021) * 0.42
        beds += noise(N, 41, 245) * np.interp(t, knots, RNG.uniform(0.23, 0.73, len(knots)))
        beds *= level(density + np.interp(t, knots, RNG.uniform(-1.5, 1.5, len(knots))))
        track[:, c] += beds
    for when, gain, span in [
        (1.04, -30, 7.3),
        (9.84, -29, 4.8),
        (bar(22), -33, 4.4),
        (bar(55), -28, 6.7),
        (bar(70), -30, 5.5),
        (bar(85), -27, 5.3),
        (bar(101), -34, 5.3),
        (bar(120), -30, 8.1),
        (166.4, -35, 8.6),
    ]:
        t = timebase(span)
        boom = noise(len(t), 32, 95, 4) + noise(len(t), 87, 205) * 0.16
        boom *= np.interp(t, np.linspace(0, span, 48), RNG.uniform(0.31, 1.0, 48))
        boom *= env(t, [(0, 0), (0.12, 0.66), (0.41, 1.0), (0.96, 0.55), (span * 0.56, 0.54), (span, 0)])
        place(track, when, boom, gain, RNG.uniform(-0.24, 0.24), 0.89)
    for _ in range(4260):
        t0 = RNG.uniform(0.21, END)
        quiet = 5 if 10 < t0 < 164 else 0
        place(
            track,
            t0,
            drop(RNG.uniform(966, 5652), RNG.uniform(0.009, 0.048)),
            RNG.uniform(-59, -37) - quiet,
            RNG.uniform(-1, 1),
        )


def close_sound(track):
    """Within the shelter we hear transmitted impacts, then grains hitting the cuticle."""
    for i in range(6):
        t = timebase(0.443)
        wet = noise(len(t), 331, 1237, 3) * np.exp(-t * 22)
        wet += (
            np.sin(2 * np.pi * ((210 - 11 * i) * t + 27 * t * t)) + 0.72 * noise(len(t), 67, 271)
        ) * np.exp(-t * 13)
        wet *= 1.0 - np.exp(-490 * t)
        place(track, bar(32 + i), wet, -32.5, (-0.38 if i % 2 else 0.43), 0.61)
    passby(track, bar(38.631), -28.0, 0.449, -1, 1241.0)
    t = timebase(0.512)
    # A viscous thread drawing out and breaking. Its release is the violin's low D.
    whistle = np.sin(2 * np.pi * (881 * t + 902 * t * t)) * noise(len(t), 15, 118) * 0.399
    whistle *= np.exp(-(((t - 0.154) / 0.081) ** 2))
    place(track, bar(41.168), whistle, -36.0, 0.147, 0.271)
    place(track, bar(41.168) + 0.165, drop(1973.0, 0.092), -31.0, 0.29, 0.177)
    for _ in range(163):
        offset = RNG.exponential(0.253)
        flutter = RNG.uniform(0.008, 0.027)
        t = timebase(flutter)
        note = noise(len(t), 1489, 8241, 3) * np.sin(np.pi * t / flutter) ** 4
        place(
            track,
            bar(41.207) + offset,
            note,
            RNG.uniform(-62, -45) - 6 * offset,
            RNG.uniform(-0.646, 0.767),
        )
    passby(track, bar(48.233), -25.8, 0.688, 1, 753.0)
    for i in range(3):
        t = timebase(0.1)
        scuff = noise(len(t), 736, 3211) * np.exp(-t * 68.0) * (1.0 - np.exp(-t * 2216))
        place(track, bar(53.171) + (0.0, 0.054, 0.211)[i], scuff, -36.0 - i * 1.5, -0.185, 0.311)
    splash(track, bar(54.341), -24.5, 0.56, 0.576)
    passby(track, bar(54.86), -27.6, 0.747, -1, 340.0)


def underwater(track):
    """The lens submerges. Only the garden crosses the air/water interface."""
    first = round((bar(60) - 0.54) * SR)
    last = round((bar(64) + 0.52) * SR)
    t = np.arange(first, last) / SR
    immersion = env(
        t, [(bar(60) - 0.086, 0.0), (bar(60) + 0.046, 1.0), (bar(64) - 0.08, 1.0), (bar(64) + 0.051, 0.0)]
    )
    s = signal.butter(5, 307.0, btype='lowpass', output='sos', fs=SR)
    submerged = signal.sosfilt(s, track[first:last], axis=0)
    track[first:last] += (submerged * 0.83 - track[first:last]) * immersion[:, None]
    for c in range(2):
        bed = noise(len(t), 53.0, 132.0, 4) * 0.66 + noise(len(t), 181.0, 664.0, 4) * 0.163
        tide = 0.609 + 0.197 * np.sin(4.644 * t + 0.352 * c) + 0.107 * np.sin(10.67 * t + c)
        track[first:last, c] += bed * tide * immersion * level(-33.0)
    for b, pan, level_db in [
        (60.14, 0.71, -27.0),
        (60.736, -0.19, -33.0),
        (61.253, 0.267, -31.0),
        (62.181, 0.61, -30.0),
        (62.758, -0.6, -32.0),
        (63.236, 0.226, -27.0),
    ]:
        u = timebase(0.821)
        plunk = noise(len(u), 41, 416.0, 3) * np.exp(-u * 9.317) * (1.0 - np.exp(-122.0 * u))
        place(track, bar(b), plunk, level_db, pan, 0.83)
        # A slow pressure transient and a flotilla of progressively smaller air bells.
        for i in range(42):
            dt = RNG.exponential(0.124) + 0.123
            base = RNG.uniform(137, 553) * (1.0 + 2.0 * dt)
            place(
                track,
                bar(b) + dt,
                drop(base, RNG.uniform(0.09, 0.253)),
                level_db - 8.4 - RNG.uniform(0.0, 14.0) - dt * 6.0,
                0.62 * pan + RNG.uniform(-0.34, 0.34),
                0.48,
            )
    for b, pan in (
        (58.136, -0.57),
        (58.619, 0.19),
        (59.638, -0.36),
        (64.186, -0.71),
        (65.256, 0.29),
        (66.074, 0.43),
    ):
        splash(track, bar(b), -29.0, pan, 0.651)


def lightning(track):
    for b, pan in [(69.604, 0.27), (70.29, -0.47), (72.21, 0.07)]:
        t = timebase(1.429)
        attack = noise(len(t), 43.0, 509.0, 3) * 0.93 + noise(len(t), 691.0, 5384.0, 3) * 0.31
        attack *= env(
            t,
            [
                (0, 0),
                (0.011, 0.913),
                (0.083, 0.19),
                (0.102, 0.57),
                (0.184, 0.21),
                (0.576, 0.081),
                (1.429, 0.0),
            ],
        )
        place(track, bar(b) + 0.162, attack, -26.0, pan, 0.86)
    for i in range(4):
        passby(track, bar(70 + i) + 0.191, -26.0 - (3 - i), 0.691, 1 if i % 2 else -1, 310.0)
    # Wind in the broken dandelion. The dry high tail is heard as the rain thins out.
    for j, b in enumerate([74.431, 75.046, 76.08, 77.019, 78.0]):
        t = timebase(0.88)
        silk = noise(len(t), 2656.0, 6741.0, 3) * np.sin(np.pi * t / 0.88) ** 1.717
        silk *= 1.0 + 0.263 * np.cos(t * 42.17)
        place(track, bar(b) - 0.147, silk, -48.0, 0.664 * np.sin(2.5 * j), 0.55)
    splash(track, bar(80.313), -27.0, -0.42, 0.419)
    passby(track, bar(80.616), -29.0, 0.571, -1, 661.0)


def runoff(track):
    """A falling mass of water. Two close ribbons can be heard separately in the gap."""
    from music import VIOLIN

    at = bar(89.0) - 0.46
    span = bar(108.0) - at
    t = timebase(span)
    now = t + at
    distance = env(
        now,
        [
            (at, -92.0),
            (bar(89.7), -49.0),
            (bar(91.0), -33.0),
            (bar(94.0), -31.0),
            (bar(96.9), -36.0),
            (bar(97.7), -44.0),
            (bar(99.7), -44.0),
            (bar(100.96), -34.0),
            (bar(101.517), -26.0),
            (bar(102.3), -36.0),
            (bar(103.3), -43.0),
            (bar(108.0), -91.0),
        ],
    )
    for side in [-1, 1]:
        beading = noise(len(t), 1366, 4888, 3) * 0.141
        beading += noise(len(t), 331, 1974, 3) * 0.214 + noise(len(t), 73, 416, 3) * 0.42
        power = 0.81 + 0.153 * np.cos(4.69 * t + side * 3.87) + 0.068 * np.cos(16.34 * t + side * 5.136)
        power += 0.24 * np.exp(-(((now - bar(101.49) - side * 0.114) / 0.147) ** 2))
        place(track, at, beading * level(distance) * power, 0.0, side * 0.79)
    for b in (90, 92, 94, 96):
        for j in range(3):
            at = bar(b + j / 3.0)
            gain = -27.7 if b == 94 else -32.9
            passby(track, at, gain, 0.281, -1, 374.0 + 0.77 * b + 161.0 * j)
    # A few drips off the edge, pitched quietly into the upper partials of the violin.
    for j in range(12):
        key = VIOLIN[(97 - 1) * 12 + j * 4]
        frequency = 440.0 * 2 ** ((key - 69) / 12.0)
        when = bar(97 + j / 3.0) + 0.032
        place(track, when, drop(frequency * 3.0, 0.087), -43.0 - 1.3 * (j % 3), 0.41 * (-1) ** j, 0.51)
    for j in range(3):
        s = (-0.72, 0.73, 0.41)[j]
        splash(track, bar(101.0) + 0.17 + 0.26 * j, -32.0 - j * 1.6, s, 0.453)
    # A short, non-harmonic ring from the casting, immediately choked by the water.
    t = timebase(0.912)
    rattle = sum(
        g * np.sin(2 * np.pi * f * t) * np.exp(-t * decay)
        for g, f, decay in (
            (1.0, 351.0, 8.6),
            (0.46, 799.0, 16.3),
            (0.2, 1629.0, 23.0),
            (0.12, 2531.0, 32.0),
        )
    )
    rattle *= 1.0 - np.exp(-t * 421.0)
    place(track, bar(106.951), rattle, -33.1, 0.24, 0.563)
    splash(track, bar(106.951), -25.0, 0.53, 0.977)
    passby(track, bar(108.21), -24.6, 0.657, -1, 499.0)


def paper(track):
    for j in range(12):
        when = bar(109.0 + j / 3.0)
        t = timebase(0.352)
        breath = noise(len(t), 91, 372) * 0.681 + noise(len(t), 613, 3127) * 0.135
        breath *= np.sin(np.pi * t / 0.352) ** 4
        place(track, when - 0.08, breath, -34.8 - 0.311 * j, 0.61 - j * 0.118)
    for j in range(38):
        when = bar(113.0) + RNG.exponential(1.126)
        duration = RNG.uniform(0.281, 0.829)
        t = timebase(duration)
        blade = 0.433 * noise(len(t), 741.0, 3164.0, 3) + 0.301 * noise(len(t), 261.0, 849.0, 3)
        flutter = (0.543 + 0.413 * np.sin(RNG.uniform(32.0, 84.0) * t)) ** 1.4
        flutter *= np.sin(np.pi * t / duration) ** 2
        place(track, when, blade * flutter, RNG.uniform(-47.0, -34.0), RNG.uniform(-0.84, 0.88), 0.369)
    # The weather falls out of earshot for the little space the players leave open.
    first = round(bar(116.0) * SR)
    last = round(bar(120.347) * SR)
    t = np.arange(first, last) / SR
    trim = env(
        t,
        [
            (bar(116.0), 0.0),
            (bar(117.86), -4.0),
            (bar(118.6), -9.0),
            (bar(119.5), -22.0),
            (bar(119.97), -37.0),
            (bar(120.0) + 0.021, 0.0),
        ],
    )
    track[first:last] *= level(trim)[:, None]


def doorstep(track):
    for j, b in enumerate(
        [121.0, 121 + 1 / 3.0, 121 + 2 / 3.0, 122.412, 123.13, 124.0, 124 + 2 / 3.0, 125.149, 126.871]
    ):
        pan = (0.52, -0.61, 0.61, 0.28, -0.447, -0.72, 0.43, 0.637, -0.47)[j]
        splash(track, bar(b), -30.0 + 3.4 * (j % 2), pan, 0.618)
        for _ in range(12):
            u = RNG.exponential(0.116)
            t = timebase(0.12)
            grit = (noise(len(t), 934.0, 5186.0, 3) + 0.67 * noise(len(t), 124.0, 617.0)) * np.exp(
                -81.0 * t
            )
            place(track, bar(b) + u, grit, -46.0 - 12.0 * u, pan * 0.74, 0.18)
    # Tarsi, abdomen and a short rasp as the wings meet. The close sound recedes
    # with the animal, finally leaving the transient sounds of an ordinary patio.
    at = bar(130.0)
    for j in range(31):
        start = 0.001 if j == 0 else 0.775 + 0.125 * (j - 1)
        gain = -35.4 if j == 0 else -42.0 - max(0.0, start - 1.0) * 6.3
        for k in range(3 if j else 6):
            t = timebase(0.08)
            touch = noise(len(t), 716.0, 3081.0) * 0.844 + noise(len(t), 102.0, 862.0) * 0.611
            touch *= np.exp(-t * RNG.uniform(67.0, 133.0)) * (1.0 - np.exp(-t * 965.0))
            place(track, at + start + k * 0.004, touch, gain, (-1) ** (j + k) * 0.151, 0.313)
    for j in [0, 1]:
        t = timebase(0.321)
        wet = noise(len(t), 319.0, 1361.0) * 0.327 + noise(len(t), 2338.0, 7780.0) * 0.33
        wet *= np.sin(np.pi * t / 0.321) ** 3 * (0.74 + np.sin(t * 72.0) * 0.32)
        place(track, at + 0.244 + j * 0.121, wet, -39.0, -0.19 + j * 0.29)
    # A quieter sound just inside the tunnel. Two short breaths of thoracic
    # vibration beneath the pair of feelers meeting. Air in the burrow absorbs
    # the sharp upper partials of the colony farther in.
    t = timebase(4.89)
    gate = env(t, [(0.0, -84.0), (0.79, -57.0), (1.53, -43.0), (2.32, -40.0), (3.44, -49.0), (4.89, -92.0)])
    hive = np.zeros_like(t)
    for j in range(13):
        drift = np.interp(t, np.linspace(0.0, t[-1], 69), RNG.uniform(-7.0, 7.0, 69))
        carrier = RNG.uniform(163.0, 244.0) + drift + 3.01 * np.sin(17.0 * t + j * 11.0)
        phase = np.cumsum(carrier) * (2.0 * np.pi / SR)
        hive += np.sin(phase) * (0.273 + 0.134 * np.sin(t * (4.0 + j * 0.42) + j))
        hive += np.sin(2.0 * phase + 0.84) * 0.094
    place(track, at + 0.196, hive * level(gate), 0.0, -0.241, 0.136)
    for j, s in enumerate((1.917, 2.264)):
        t = timebase(0.312)
        glide = np.sin(np.pi * t / 0.312)
        phase = 2 * np.pi * np.cumsum(211.0 + 37.0 * glide + 13.0 * j) / SR
        murmur = np.sin(phase) + 0.36 * np.sin(phase * 2.0) + 0.158 * noise(len(t), 539.0, 1414.0)
        place(track, at + s, murmur * glide**3, -36.8 - j * 2.4, -0.276, 0.294)


def coda(track):
    """Rain on tea, china and oak. Four drops remember the violin's first entry."""
    # The vessel has the same inharmonic modes for all four impacts. Only the
    # size of the entrained bubble changes. A short attack masks the start of its tone.
    for j, (when, midi) in enumerate(TEA):
        t = timebase(0.917)
        rim = sum(
            g * np.sin(2 * np.pi * f * t) * np.exp(-d * t)
            for f, g, d in [
                (853.0, 0.411, 23.0),
                (2158.0, 0.642, 13.31),
                (3137.0, 0.413, 20.6),
                (5048.0, 0.297, 42.7),
                (8183.0, 0.178, 46.0),
            ]
        )
        f = 440.0 * 2.0 ** ((midi + 24 - 69.0) / 12.0)
        angle = 2 * np.pi * f * (t + 0.071 * t * t - 0.00017 * (1.0 - np.exp(-122.0 * t)))
        air = np.sin(angle) + 0.151 * np.sin(2 * angle + 0.32) + 0.07 * np.sin(3 * angle)
        air *= np.exp(-(13.36 + 0.88 * j) * t) * (1.0 - np.exp(-t * 308.0))
        first = noise(len(t), 241.0, 1607.0, 3) * 0.864 + noise(len(t), 1246.0, 7861.0, 3) * 0.507
        first *= (1.0 - np.exp(-t * 4631.0)) * np.exp(-t * 118.0)
        gain = (-30.91, -33.87, -28.1, -32.08)[j]
        place(track, when, first, gain + 0.7, 0.307, 0.232)
        place(track, when + 0.003, rim * (1.0 - np.exp(-t * 911.0)), gain - 4.69, 0.309, 0.371)
        place(track, when + 0.008, air, gain - 0.97, 0.302, 0.454)
        for _ in range(14):
            u = RNG.exponential(0.027)
            sound = drop(RNG.uniform(1416.0, 4420.0), RNG.uniform(0.012, 0.041))
            place(track, when + u + 0.007, sound, gain - RNG.uniform(8.0, 19.0) - 35.0 * u, 0.305)
    # The final floret changes the sound of the surface just before the third note.
    t = timebase(0.19)
    slip = noise(len(t), 381.0, 1687.0, 3) * (1.0 - np.exp(-t * 149.0)) * np.exp(-23.0 * t)
    place(track, 172.123, slip, -44.3, 0.286, 0.341)
    for onset, span, count, trim in [(0.0, 9.06, 53, -4.0), (166.49, 13.51, 111, 0.0)]:
        for _ in range(count):
            x = RNG.uniform(-0.75, 0.83)
            t = timebase(0.178)
            sustain = RNG.uniform(37.0, 106.0)
            low = RNG.uniform(224.0, 612.0)
            attack = noise(len(t), 632.0, 5182.0, 3) * np.exp(-t * 187.0)
            knock = noise(len(t), low * 0.73, low * 1.1, 4) + 0.22 * np.sin(2 * np.pi * low * t)
            knock *= np.exp(-t * sustain)
            grain = (attack * 0.612 + knock * 0.86) * (1.0 - np.exp(-t * 1652.0))
            place(track, onset + RNG.uniform(0.0, span), grain, RNG.uniform(-56.0, -36.0) + trim, x, 0.31)
    # One more hit in the galvanised can, lower and further away.
    t = timebase(0.916)
    voice = sum(
        g * np.sin(2 * np.pi * f * t) * np.exp(-t * rate)
        for g, f, rate in [
            (1.0, 391.96, 14.0),
            (0.39, 623.0, 29.0),
            (0.141, 1469.0, 21.0),
            (0.13, 2718.0, 27.0),
            (0.07, 3088.0, 39.0),
        ]
    )
    voice += noise(len(t), 131.0, 3813.0) * np.exp(-t * 99.0) * 0.681
    place(track, 176.314, voice * (1.0 - np.exp(-t * 2033.0)), -36.8, -0.442, 0.414)


def strain(track):
    """Low creaks travel down wet stalks as the tips fold past the camera."""
    for i, pitch in enumerate((65.41, 58.27, 51.91, 49.0)):
        # The upper fibres pull apart in short, uneven little slips. A longer
        # blade stores the pressure longer. The last one passes across the lens.
        at = bar(70 + i)
        start = at - 0.151
        t = timebase(0.831 + i * 0.061)
        load = np.clip(((t - 0.151) / 0.487 + 0.46) / 1.035, 0.0, 1.0)
        pull = 4 * load * (1 - load)
        driver = pull * (0.7 + 0.23 * noise(len(t), 7, 38))
        excitation = np.zeros(len(t))
        for dt in RNG.uniform(0.0, 0.417, 113):
            j = round(dt * SR)
            excitation[j] = RNG.uniform(0.3, 1) ** 2 * driver[j]
        bend = np.zeros(len(t))
        for k, q, amplitude in [(1, 4.3, 0.84), (2.28, 7.0, 0.67), (5.45, 10.3, 0.33), (12.4, 17.7, 0.16)]:
            f = pitch * k
            # Flexion drops the pitch. The response rings briefly at maximum bend.
            omega = 2 * np.pi * f * np.cumsum(1.121 - 0.229 * load + 0.023 * driver) / SR
            radius = np.exp(-np.pi * f / (q * SR))
            phasor = np.exp(1j * omega)
            wave = signal.lfilter([1.0], [1.0, -radius], excitation * phasor.conjugate())
            bend += (wave * phasor).imag * amplitude
        bend = bend / np.max(np.abs(bend))
        pane = (0.53, 0.21, -0.21, -0.54)[i]
        place(track, start, bend, -27.1 + 2.73 * i, pane, 0.39)
        for k in range(3):
            # The three releases on each blade follow the actual spray emitters.
            now = at + 0.127 + k * 0.119
            g = timebase(0.079)
            sheet = noise(len(g), 756.0, 5393.0, 3)
            sheet *= (1 - np.exp(-g * 816.7)) * np.exp(-g * 59.0)
            place(track, now, sheet, -41.0 + i * 2.0 - k * 0.9, pane * (1.0 - k * 0.73), 0.27)
    # The falling bead flattens the near wing. Let the slap of the water
    # and the response of the membrane precede the unsteady restart.
    at = bar(80.313)
    for d, hz, gain, pan in [(-0.002, 449, -25.7, -0.483), (0.008, 297, -27.4, -0.192)]:
        t = timebase(0.139)
        body = np.sin(2 * np.pi * hz * (0.46 * t + 0.007 * (1 - np.exp(-115 * t))))
        slap = (0.598 * noise(len(t), 313, 5122) + body) * (1 - np.exp(-1509 * t)) * np.exp(-48.0 * t)
        place(track, at + d, slap, gain, pan, 0.412)
    t = timebase(0.886)
    recovery = np.sin(np.pi * t / t[-1]) ** 3
    wing = noise(len(t), 149, 1942) * (0.59 + 0.35 * np.cos(2 * np.pi * (7.68 + 11.23 * t) * t))
    place(track, at + 0.081, wing * recovery, -36.0, 0.26, 0.35)
    # The capillary thread on the hanging lens snaps just before the roll.
    place(track, bar(85) + 1.006, drop(1631, 0.121), -29.6, 0.55, 0.53)


def stem(path, samples):
    """Round each stem once. The 24-bit edit then sums to the exact print samples."""
    if not np.isfinite(samples).all() or abs(samples).max() >= 1.0:
        raise ValueError(f'Invalid samples in {path.name}')
    np.rint(samples * (2**23), out=samples)
    samples *= 2.0**-23
    sf.write(path, samples, SR, subtype='PCM_24')


def mix():
    verify_audio()
    garden = np.zeros((N, 2), dtype=np.float32)
    sky(garden)
    insect(garden)
    for b in (
        1,
        2,
        3,
        4,
        6,
        7,
        8,
        9,
        21,
        23,
        25,
        27,
        32,
        35,
        38,
        55,
        57,
        60,
        64,
        70,
        71,
        72,
        73,
        80,
        82,
        84,
        86.38,
        89,
        92,
        95,
        101,
        103,
        105,
        107,
        113,
        115,
        120,
        122,
        124,
        126,
        127,
        128,
        129,
    ):
        passby(
            garden,
            bar(b),
            RNG.uniform(-35, -27),
            RNG.uniform(0.278, 0.69),
            RNG.choice((-1, 1)),
            RNG.uniform(326, 885),
        )
    for t, db, pan, size in [
        (2.72, -38, -0.51, 0.29),
        (7.37, -33, 0.13, 0.35),
        (bar(6), -26, 0.46, 0.71),
        (bar(11), -27, -0.37, 0.91),
        (bar(15), -27, 0.47, 0.7),
        (bar(29), -26, -0.45, 1.29),
        (bar(55), -23, 0.24, 1.41),
        (bar(64), -26, -0.4, 0.88),
        (bar(85), -21, 0.32, 1.58),
        (bar(85) + 1.89, -25, 0.51, 1.1),
        (bar(101), -24, -0.35, 0.94),
        (bar(113), -24, 0.26, 1.14),
        (bar(120), -24, -0.31, 1.34),
        (165.12, -33, -0.24, 0.31),
        (173.35, -34, 0.28, 0.55),
    ]:
        splash(garden, t, db, pan, size)
    for t, db, freq, pos in [
        (1.17, -27, 1840, 0.4),
        (4.68, -29, 2048, -0.51),
        (6.1, -21, 987, -0.24),
        (15.41, -25, 1326, 0.3),
        (bar(130) + 2.167, -39.0, 1831, -0.099),
    ]:
        place(garden, t, drop(freq, 0.225), db, pos, 0.87)
    close_sound(garden)
    underwater(garden)
    lightning(garden)
    runoff(garden)
    paper(garden)
    doorstep(garden)
    coda(garden)
    strain(garden)
    garden[:SR] *= np.linspace(0, 1, SR)[:, None]
    garden[-2 * SR :] *= np.linspace(1, 0, 2 * SR)[:, None]
    folder = ROOT / 'local-media'
    stem(folder / 'garden.wav', garden)
    audio, rate = sf.read(RECORDING, dtype='float32')
    assert rate == 44100 and audio.shape == (7010136, 2)
    music = signal.resample_poly(audio, 160, 147, axis=0)
    # Only the audience noise after the final resonance fades.
    music[-2 * SR :] *= np.linspace(1, 0, 2 * SR)[:, None] ** 2
    first = round(MUSIC_IN * SR)
    music *= level(-0.48)
    stem(folder / 'presto.wav', music)
    garden[first : first + len(music)] += music
    print('Peak dBFS', round(20 * np.log10(abs(garden).max()), 3))
    assert abs(garden).max() < 0.99
    sf.write(folder / 'summer.wav', garden, SR, subtype='PCM_24')


if __name__ == '__main__':
    mix()
