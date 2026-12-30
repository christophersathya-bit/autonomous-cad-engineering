"""Three fits for a 10 mm shaft in a 10 mm hole, and the sliding fit as a model (build123d).
Limits from ISO 286-2 for sizes over 6 up to 10 mm, in micrometers.   Run:  python shaft_fits.py"""
from build123d import *

NOMINAL, HOLE = 10, (0, 15)                              # hole H7
SHAFTS = {"turns freely, f7": (-28, -13), "slides by hand, h6": (-9, 0), "pressed in, s6": (23, 32)}


def clearance(shaft, hole=HOLE):
    """smallest and largest clearance in micrometers; negative means that the shaft is bigger"""
    return hole[0] - shaft[1], hole[1] - shaft[0]


def middle(limits):
    return NOMINAL + sum(limits) / 2000


def make_pair(shaft=SHAFTS["slides by hand, h6"]):
    bushing = Cylinder(7, 20) - Cylinder(middle(HOLE) / 2, 20)
    return bushing, Cylinder(middle(shaft) / 2, 40)


if __name__ == "__main__":
    for name, shaft in SHAFTS.items():
        print(f"{name:20} clearance {clearance(shaft)[0]:4d} to {clearance(shaft)[1]:3d} micrometers")
    bushing, shaft = make_pair()
    export_step(Compound(children=[bushing, shaft]), "sliding_fit.step")
    print(f"sliding fit, middle values: gap on each side {1000 * bushing.distance_to(shaft):.1f} micrometers")
