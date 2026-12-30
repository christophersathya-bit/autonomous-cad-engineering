"""A pipe flange with 4, 6 or 8 bolt holes: one hole is described, the pattern repeats it (build123d).
All sizes are in millimeters. This is a study part, not a standard flange.   Run:  python pipe_flange.py"""
import math

from build123d import *

OUTSIDE, BORE, THICK = 120, 60, 12
BOLT_CIRCLE, BOLT_HOLE = 95, 11


def make_flange(bolts=4):
    flange = Cylinder(OUTSIDE / 2, THICK) - Cylinder(BORE / 2, THICK)
    return flange - PolarLocations(BOLT_CIRCLE / 2, bolts) * Cylinder(BOLT_HOLE / 2, THICK)


def volume_by_hand(bolts):
    return math.pi / 4 * (OUTSIDE**2 - BORE**2 - bolts * BOLT_HOLE**2) * THICK


def space_between_holes(bolts):
    """metal between two neighbouring holes"""
    return BOLT_CIRCLE * math.sin(math.pi / bolts) - BOLT_HOLE


if __name__ == "__main__":
    for bolts in (4, 6, 8):
        flange = make_flange(bolts); export_step(flange, f"pipe_flange_{bolts}.step")
        print(f"{bolts} holes: volume {flange.volume:.2f}, by hand {volume_by_hand(bolts):.2f}, metal between holes {space_between_holes(bolts):.2f}")
