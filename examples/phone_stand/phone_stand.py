"""A phone stand, estimated from one picture with a coin next to it, and the true sizes (build123d).
A 23.25 mm coin was 155 pixels wide: 6.7 pixels for one millimeter. All sizes are in millimeters.   Run:  python phone_stand.py"""
from math import cos, radians, sin

from build123d import *

FRONT = (Align.CENTER, Align.MIN, Align.MIN)
ESTIMATE = dict(width=75, depth=75, base=5.7, slot=16, slot_depth=12.5, lip_at=8, lip=4.5, lip_height=14.3, plate=120, plate_thick=4.6, tilt=16, plate_at=30)
TRUTH = dict(width=76, depth=84, height=101.5, slot=16, tilt=20)      # known, because the picture was made from a model


def make_stand(s=ESTIMATE):
    stand = Box(s["width"], s["depth"], s["base"], align=FRONT)
    stand += Pos(0, s["lip_at"], s["base"]) * Box(s["width"], s["lip"], s["lip_height"], align=FRONT)
    stand += Pos(0, s["plate_at"], s["base"]) * Rot(-s["tilt"], 0, 0) * Box(s["width"], s["plate_thick"], s["plate"], align=FRONT)
    return stand - Pos(0, -1, -1) * Box(s["slot"], s["slot_depth"] + 1, s["base"] + s["lip_height"] + 2, align=FRONT)


def compare(stand, s=ESTIMATE):
    """(what, estimate, truth, error in percent)"""
    size = stand.bounding_box().size
    got = dict(width=size.X, depth=size.Y, height=size.Z, slot=s["slot"], tilt=s["tilt"])
    return [(k, round(got[k], 1), v, round(100 * (got[k] - v) / v)) for k, v in TRUTH.items()]


if __name__ == "__main__":
    stand = make_stand(); export_step(stand, "phone_stand.step")
    for what, guess, true, error in compare(stand):
        print(f"{what:7} estimate {guess:6}   truth {true:6}   {error:+d} %")
