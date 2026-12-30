"""A wall holder for four screwdrivers; the third hole is wider for a thick handle (build123d).
The same part was also built step by step in FreeCAD by an agent over MCP.
All sizes are in millimeters.   Run:  python tool_holder.py"""
import math

from build123d import *

LENGTH, SHELF_DEPTH, BACK_HEIGHT, THICK = 120, 40, 50, 6
HOLES = [(18, 12), (46, 12), (74, 18), (102, 12)]      # place, diameter
HOLE_Y = 18
SCREW_HOLE, SCREWS, SCREW_Z = 4.5, (20, 100), 34


def make_holder(holes=HOLES):
    corner = (Align.MIN, Align.MIN, Align.MIN)
    part = Box(LENGTH, SHELF_DEPTH, THICK, align=corner) + Pos(0, SHELF_DEPTH, 0) * Box(LENGTH, THICK, BACK_HEIGHT, align=corner)
    for x, diameter in holes:
        part -= Pos(x, HOLE_Y, THICK / 2) * Cylinder(diameter / 2, 3 * THICK)
    for x in SCREWS:
        part -= Pos(x, SHELF_DEPTH + THICK / 2, SCREW_Z) * Rot(90, 0, 0) * Cylinder(SCREW_HOLE / 2, 3 * THICK)
    return part


def volume_by_hand(holes=HOLES):
    plates = LENGTH * THICK * (SHELF_DEPTH + BACK_HEIGHT)
    return plates - math.pi / 4 * THICK * (sum(d * d for _, d in holes) + len(SCREWS) * SCREW_HOLE**2)


if __name__ == "__main__":
    holder = make_holder(); export_step(holder, "tool_holder.step")
    print(f"solids: {len(holder.solids())}, volume: {holder.volume:.2f}, by hand: {volume_by_hand():.2f}")
