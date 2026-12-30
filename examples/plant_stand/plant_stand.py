"""A round stand for a plant pot, and a quick check of its legs (build123d).
All sizes are in millimeters.   Run:  python plant_stand.py"""
import math

from build123d import *

OUTSIDE, INSIDE, RING = 160, 120, 8
LEG, LEG_HEIGHT, LEGS = 14, 60, 4


def make_stand(leg=LEG):
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    ring = Pos(0, 0, LEG_HEIGHT) * (Cylinder(OUTSIDE / 2, RING, align=up) - Cylinder(INSIDE / 2, RING, align=up))
    return ring + PolarLocations((OUTSIDE + INSIDE) / 4, LEGS) * Cylinder(leg / 2, LEG_HEIGHT, align=up)


def leg_widths(stand):
    """measured leg diameters"""
    return sorted({round(2 * f.radius, 3) for f in stand.faces().filter_by(GeomType.CYLINDER)} - {OUTSIDE, INSIDE})


def bending_stiffness(leg, compared_with=LEG):
    """a round leg gets stiffer with the fourth power of its width"""
    return (leg / compared_with) ** 4


if __name__ == "__main__":
    for leg in (14, 3):
        stand = make_stand(leg); export_step(stand, f"plant_stand_{leg}.step")
        print(f"legs {leg}: solids {len(stand.solids())}, measured {leg_widths(stand)}, volume {stand.volume:.2f}, stiffness 1/{1 / bending_stiffness(leg):.0f}")
