"""Performance clock. Times are seconds in the film. Frame 1 opens at zero."""

from bisect import bisect_right
from csv import DictReader
from hashlib import sha256
from math import exp, floor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FPS = 24
END = 180
FRAMES = FPS * END
MUSIC_IN = 212 / FPS
RECORDING = ROOT / "local-media/harrison.ogg"
AUDIO_HASH = "93017216c1967d288f4840861d300e3ff3047ff5df67d97e56ca82c1f24aadc8"
AUDIO_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/f/fa/"
    "Vivaldi_-_Four_Seasons_2_Summer_mvt_3_Presto_-_John_Harrison_violin.oga"
)
TIMES, VIOLIN, BASS = [], [], []
with (ROOT / "score/harrison.csv").open() as file:
    for row in DictReader(file):
        assert int(row["bar"]) * 12 == len(TIMES) + 12
        TIMES.extend(int(x) / 100 + MUSIC_IN for x in row["centiseconds"].split())
        VIOLIN.extend(map(int, row["violin"].split()))
        BASS.extend(x == "x" for x in row["bass_attacks"])
assert len(TIMES) == len(VIOLIN) == len(BASS) == 130 * 12
assert all(a < b for a, b in zip(TIMES, TIMES[1:]))


def verify_audio():
    if sha256(RECORDING.read_bytes()).hexdigest() != AUDIO_HASH:
        raise ValueError("The audio does not match the Harrison performance map")


def frame(seconds):
    return 1 + round(seconds * FPS)


def seconds(frame_number):
    return (frame_number - 1) / FPS


def bar(number):
    """One-based. Fractions move through the actual sixteenths of this take."""
    position = (number - 1) * 12
    i = floor(position)
    if not 0 <= i < len(TIMES):
        raise IndexError(number)
    a = TIMES[i]
    b = TIMES[i + 1] if i + 1 < len(TIMES) else MUSIC_IN + 154.58
    return a + (b - a) * (position - i)


def meter(t):
    i = bisect_right(TIMES, t) - 1
    if i < 0:
        return 1 + (t - TIMES[0]) / 1.1
    if i >= len(TIMES) - 1:
        return 130 + (t - TIMES[-12]) / 1.88
    return 1 + (i + (t - TIMES[i]) / (TIMES[i + 1] - TIMES[i])) / 12


def contour(t, width=0.145):
    """Smoothed solo pitch. Normalize relative to the violin's G string."""
    start = bisect_right(TIMES, t - 3 * width)
    end = bisect_right(TIMES, t + 3 * width)
    total = pitch = 0.0
    for i in range(start, end):
        if VIOLIN[i]:
            weight = exp(-0.5 * ((TIMES[i] - t) / width) ** 2)
            total += weight
            pitch += weight * (VIOLIN[i] - 69)
    return pitch / (14 * max(0.35, total))


def thrum(t):
    """Short, damped vibration after low-string attacks."""
    start = bisect_right(TIMES, t - 0.19)
    end = bisect_right(TIMES, t)
    return sum(
        exp(-29 * (t - TIMES[i])) * (1 if i % 4 == 0 else 0.55) for i in range(start, end) if BASS[i]
    )


# Three impacts during the reveal, then a fourth as the image dissolves.
# The china stays in place. The bubbles repeat the first four violin notes.
TEA = tuple((172.718 + bar(k) - bar(3), VIOLIN[(k - 1) * 12]) for k in range(1, 5))
