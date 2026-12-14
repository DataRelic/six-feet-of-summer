"""The edit decision list. End times are exclusive, frame numbers one-based."""

from dataclasses import dataclass
from music import frame, bar


@dataclass(frozen=True)
class Shot:
    slug: str
    name: str
    start: float
    stop: float
    module: str

    @property
    def first(self):
        return frame(self.start)

    @property
    def last(self):
        return frame(self.stop) - 1

    def frames(self):
        return range(self.first, self.last + 1)


CUT = (
    Shot("jewel", "The world inside", 0.0, bar(1), "warning"),
    Shot("towers", "G, F, E flat, D", bar(1), bar(6), "warning"),
    Shot("slalom", "The four gates", bar(6), bar(10), "tempest"),
    Shot("stairs", "Down the scales", bar(10), bar(16), "tempest"),
    Shot("headwind", "The other side of the sky", bar(16), bar(21), "tempest"),
    Shot("spiral", "Fugitive gold", bar(21), bar(25), "tempest"),
    Shot("gossamer", "Gossamer", bar(25), bar(29), "loom"),
    Shot("under", "Three falling arpeggios", bar(29), bar(32), "loom"),
    Shot("vault", "Green vault", bar(32), bar(38), "loom"),
    Shot("passenger", "The wrong traveller", bar(38), bar(51), "pollen"),
    Shot("lee", "One claw", bar(51), bar(55), "fall"),
    Shot("barrel", "Over she goes", bar(55), bar(57), "fall"),
    Shot("ravine", "Into the ravine", bar(57), bar(60), "undertow"),
    Shot("below", "Through the underside", bar(60), bar(64), "undertow"),
    Shot("twins", "Two travellers", bar(64), bar(67), "undertow"),
    Shot("ocelli", "Between her eyes", bar(67), bar(70), "gauntlet"),
    Shot("collapse", "C, B flat, A flat, G", bar(70), bar(74), "gauntlet"),
    Shot("lanterns", "A dandelion clock", bar(74), bar(79), "clockface"),
    Shot("torn", "The weight of water", bar(79), bar(82.5), "clockface"),
    Shot("coronet", "The coronet", bar(82.5), bar(89), "crossing"),
    Shot("brink", "The brink", bar(89), bar(93), "spillway"),
    Shot("barrage", "Glass eyelids", bar(93), bar(97), "spillway"),
    Shot("ladder", "Twelve steps", bar(97), bar(101), "spillway"),
    Shot("keyhole", "The gap", bar(101), bar(103), "spillway"),
    Shot("arch", "Under the arch", bar(103), bar(105), "spillway"),
    Shot("squall", "Out of reach", bar(105), bar(109), "coaming"),
    Shot("sidewind", "Holding her ground", bar(109), bar(113), "pyre"),
    Shot("detonation", "A sun goes to pieces", bar(113), bar(116), "pyre"),
    Shot("embers", "The first ascent", bar(116), bar(118), "pyre"),
    Shot("eclipse", "The last eight notes", bar(118), bar(120), "eclipse"),
    Shot("haven", "Six feet", bar(120), 180.0, "home"),
)


def select(slug):
    return next(shot for shot in CUT if shot.slug == slug)
